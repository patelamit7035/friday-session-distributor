#!/usr/bin/env python3
"""Smart crop of a Zoom active-speaker frame.

The separate speaker file is the face source at its native size. On this
account that file is 640x360 (measured on the 4 Dec and 11 Dec Mastermind
recordings), twice the old 320x180 tile and not a 1080p camera. The crop
keeps the full frame height so the forehead and the chin stay in frame, and
only slides a horizontal window onto the face. It does not upscale. The
player scales once into the layout.

A detected face box is (x, y, w, h) in source pixels. When detection fails,
a centered head-and-shoulders prior is used, still with the full height kept.
"""
import math
import sys

import numpy as np

# Wider reel face box is the split layout (1080x860). The tall panel
# (1080x1130) is narrower, so it crops the sides of this window and does not
# crop the forehead or the chin. Long videos use the full speaker frame.
REEL_FACE_ASPECT = 1080 / 860
LONG_BOXES = ((1920, 1080), (350, 350), (540, 540))
REEL_BOXES = ((1080, 1130), (1080, 860))


def even_floor(n):
    return max(2, int(n) // 2 * 2)


def clamp_rect(x, y, w, h, frame_w, frame_h):
    x = max(0.0, min(float(frame_w - 1), x))
    y = max(0.0, min(float(frame_h - 1), y))
    w = max(1.0, min(float(frame_w) - x, w))
    h = max(1.0, min(float(frame_h) - y, h))
    return (x, y, w, h)


def forehead_chin(box, frame_w, frame_h):
    """The box that must stay on screen: hairline / forehead through the chin.

    The detector box is the skin region, which often starts at the brows, so
    this adds room above the box and a little below it.
    """
    x, y, w, h = box
    return clamp_rect(x - 0.12 * w, y - 0.28 * h, w * 1.24, h * 1.45, frame_w, frame_h)


def side_room(box, frame_w, frame_h):
    """Face plus side room. The horizontal window has to cover this."""
    x, y, w, h = box
    return clamp_rect(x - 0.35 * w, y, w * 1.70, h, frame_w, frame_h)


def default_face_box(frame_w, frame_h):
    """Head-and-shoulders prior for a Zoom active-speaker frame (person near center, slightly high)."""
    w = 0.42 * frame_w
    h = 0.55 * frame_h
    x = (frame_w - w) / 2
    y = 0.06 * frame_h
    return (x, y, w, h)


def _contain_window(origin, size, must0, must1, limit):
    """Place a window of `size` inside [0, limit] so it covers [must0, must1]."""
    size = min(size, limit)
    start = origin
    start = max(0, min(limit - size, start))
    if must0 < start:
        start = max(0, must0)
    if must1 > start + size:
        start = min(limit - size, must1 - size)
    return int(start)


def smart_face_crop(frame_w, frame_h, face_box=None, kind="reel"):
    """Return crop, safe rect, center, and a zoom cap that keeps the safe rect on screen.

    crop and safe_px are (x, y, w, h) in source pixels. safe and center are
    normalized inside the crop. kind is "reel" or "long".
    """
    fw = even_floor(frame_w)
    fh = even_floor(frame_h)
    if face_box is None:
        face_box = default_face_box(fw, fh)
    face_box = clamp_rect(*face_box, fw, fh)
    safe = forehead_chin(face_box, fw, fh)
    wide = side_room(face_box, fw, fh)
    if kind == "long":
        crop = (0, 0, fw, fh)
        hard_cap = 1.45 if fh >= 720 else 1.22
        boxes = LONG_BOXES
    else:
        ch = fh
        cw = min(fw, even_floor(round(ch * REEL_FACE_ASPECT)))
        # Never slice through the face to hit the aspect. Widen up to the full frame.
        need_w = even_floor(math.ceil(wide[2]))
        cw = max(cw, min(fw, need_w))
        cx = wide[0] + wide[2] / 2
        x = _contain_window(int(round(cx - cw / 2)), cw, int(math.floor(wide[0])), int(math.ceil(wide[0] + wide[2])), fw)
        x = x // 2 * 2
        if x + cw > fw:
            x = max(0, fw - cw)
        crop = (x, 0, cw, ch)
        hard_cap = 1.45 if fh >= 720 else 1.22
        boxes = REEL_BOXES
    sx, sy, sw, sh = safe
    cx0, cy0, cw, ch = crop
    # Safe rect in crop-normalized coordinates. Full-height crops always contain it vertically.
    nx = (sx - cx0) / cw
    ny = (sy - cy0) / ch
    nw = sw / cw
    nh = sh / ch
    nx = min(max(0.0, nx), 1.0)
    ny = min(max(0.0, ny), 1.0)
    nw = min(nw, 1.0 - nx)
    nh = min(nh, 1.0 - ny)
    safe_n = (nx, ny, max(0.05, nw), max(0.05, nh))
    center = (safe_n[0] + safe_n[2] / 2, safe_n[1] + safe_n[3] / 2)
    cap = _zoom_cap(cw, ch, safe_n, boxes, hard_cap)
    return {
        "crop": crop,
        "safe": [round(v, 4) for v in safe_n],
        "center": [round(center[0], 4), round(center[1], 4)],
        "zoomCap": round(cap, 3),
        "native": [fw, fh],
    }


def _zoom_cap(crop_w, crop_h, safe_n, boxes, hard_cap):
    """Largest zoom whose cover-fit still contains the forehead-to-chin box."""
    cap = hard_cap
    sw = safe_n[2] * crop_w
    sh = safe_n[3] * crop_h
    if sw < 1 or sh < 1:
        return 1.0
    for bw, bh in boxes:
        cover = max(bw / crop_w, bh / crop_h)
        cap = min(cap, bw / (sw * cover), bh / (sh * cover))
    return max(1.0, cap)


def detect_face_box(rgb):
    """Estimate a face box from one RGB frame. Returns (x, y, w, h) or None.

    Uses a skin-tone mask (no model download). Weak or huge masks return None
    so the caller keeps the full-height prior instead of a bad tight crop.
    """
    if rgb is None or rgb.ndim != 3 or rgb.shape[2] != 3:
        return None
    r = rgb[:, :, 0].astype(np.int16)
    g = rgb[:, :, 1].astype(np.int16)
    b = rgb[:, :, 2].astype(np.int16)
    skin = (r > 95) & (g > 40) & (b > 20) & (r > g) & (r > b) & ((r - g) > 15) & ((r - b) > 15)
    height, width = skin.shape
    skin[int(height * 0.88):, :] = False
    frac = float(skin.mean())
    if frac < 0.008 or frac > 0.50:
        return None
    cols = skin.sum(axis=0)
    peak = int(cols.max())
    if peak < 2:
        return None
    c = int(np.argmax(cols))
    thr_c = max(peak * 0.35, 1)
    x0 = c
    while x0 > 0 and cols[x0 - 1] >= thr_c:
        x0 -= 1
    x1 = c
    while x1 < width - 1 and cols[x1 + 1] >= thr_c:
        x1 += 1
    rows = skin[:, x0:x1 + 1].sum(axis=1)
    if int(rows.max()) < 2:
        return None
    rr = int(np.argmax(rows))
    thr_r = max(float(rows.max()) * 0.35, 1)
    y0 = rr
    while y0 > 0 and rows[y0 - 1] >= thr_r:
        y0 -= 1
    y1 = rr
    while y1 < height - 1 and rows[y1 + 1] >= thr_r:
        y1 += 1
    bw = x1 - x0 + 1
    bh = y1 - y0 + 1
    if bw * bh < 0.008 * width * height or bh < 0.08 * height:
        return None
    return (float(x0), float(y0), float(bw), float(bh))


def median_face_box(boxes, sample_wh, frame_wh):
    """Median of detect_face_box results, mapped from the sample grid to the full frame."""
    good = [b for b in boxes if b]
    if len(good) < 2:
        return None
    sw, sh = sample_wh
    fw, fh = frame_wh
    arr = np.array([[b[0] * fw / sw, b[1] * fh / sh, b[2] * fw / sw, b[3] * fh / sh] for b in good], dtype=np.float64)
    x, y, w, h = np.median(arr, axis=0)
    return (float(x), float(y), float(w), float(h))


def _self_test():
    # 640x360 speaker, face in the middle. Crop keeps full height and contains the forehead.
    box = (220, 40, 180, 160)
    reel = smart_face_crop(640, 360, box, kind="reel")
    x, y, w, h = reel["crop"]
    assert y == 0 and h == 360, reel
    assert w % 2 == 0 and x % 2 == 0
    assert x >= 0 and x + w <= 640
    safe = forehead_chin(box, 640, 360)
    # forehead (top of the safe box) and chin (bottom) are inside the full-height crop
    assert y <= safe[1] and y + h >= safe[1] + safe[3] - 1
    assert x <= safe[0] + 1 and x + w >= safe[0] + safe[2] - 1
    assert reel["safe"][1] >= 0 and reel["safe"][1] + reel["safe"][3] <= 1.001
    # punch-in still has a little room, and it cannot zoom past the safe box
    assert 1.05 <= reel["zoomCap"] <= 1.22, reel["zoomCap"]
    # off-center face still fully inside the window
    left = smart_face_crop(640, 360, (20, 30, 140, 150), kind="reel")
    lx, _, lw, lh = left["crop"]
    assert lh == 360 and lx <= 20 and lx + lw >= 20 + 140
    # long uses the whole frame
    long = smart_face_crop(640, 360, box, kind="long")
    assert long["crop"] == (0, 0, 640, 360)
    # a tall HD frame can still contain the face
    hd = smart_face_crop(1920, 1080, (760, 180, 400, 420), kind="reel")
    assert hd["crop"][1] == 0 and hd["crop"][3] == 1080
    assert hd["zoomCap"] <= 1.45
    # skin detector finds a drawn face and ignores a blank frame
    img = np.zeros((90, 160, 3), dtype=np.uint8)
    img[:, :] = (30, 30, 34)
    img[18:58, 60:108] = (190, 140, 110)
    found = detect_face_box(img)
    assert found is not None and 50 < found[0] < 80, found
    assert detect_face_box(np.zeros((90, 160, 3), dtype=np.uint8)) is None
    mapped = median_face_box([found, found], (160, 90), (640, 360))
    assert mapped is not None and mapped[2] > 50
    print("face_crop self-test ok", reel["crop"], "zoom", reel["zoomCap"])


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _self_test()
    else:
        print("usage: python3 face_crop.py --self-test", file=sys.stderr)
        sys.exit(2)
