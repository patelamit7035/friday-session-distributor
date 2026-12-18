#!/usr/bin/env python3
"""Pick Zoom's separate speaker and screen files for one meeting.

Reads a recordings_list meeting object (or a list response) and writes a
manifest with local paths and recording_start offsets. Download URLs are
printed only with --plan. The manifest has no URLs, so it is safe to keep
next to the downloads. Do not commit the plan or the meeting JSON.

Verified against Amit's cloud recordings on 4 Dec 2026 and 11 Dec 2026:

  recording_type                      role        pixels (4 Dec file)
  active_speaker                      face        640x360
  shared_screen                       screen      1470x956
  shared_screen_with_speaker_view     combined    1790x956

Each recording_files entry has its own download_url. curl -L on that URL
follows to ssrweb.zoom.us and returns an mp4 (ftyp). The list play_url is an
HTML player page, not the file. get_recording_resource types=playUrl returns
one signed URL for the combined view. Do not use that single URL for the
speaker or the screen.

A meeting can contain a short extra clip plus the real session (11 Dec has a
34 second clip at 14:00 and the session at 14:05). The longest combined file
is the session. Speaker and screen files are the ones that overlap that
window. Gallery view is never the face.

Offset: file_time = reference_time - offset_sec, with
offset_sec = file recording_start - combined recording_start.
The combined file is the reference clock because the WAV and the word
timings are made from it.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

SPEAKER_TYPES = ("active_speaker", "speaker_view", "host_video")
SCREEN_TYPES = ("shared_screen",)
COMBINED_TYPES = (
    "shared_screen_with_speaker_view",
    "shared_screen_with_speaker_view(cc)",
    "shared_screen_with_gallery_view",
)

WARNING = (
    "WARNING: separate Zoom files are missing for this session "
    "(need an active_speaker video and a shared_screen video). "
    "Falling back to the combined recording. The face is cropped from the small "
    "webcam tile and upscaled, so it will look soft. Put this warning in the job report."
)


def g(obj, *names, default=None):
    if not isinstance(obj, dict):
        return default
    for name in names:
        if name in obj and obj[name] not in (None, ""):
            return obj[name]
    return default


def parse_time(value):
    if not value:
        return None
    text = str(value).replace("Z", "+00:00")
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def recording_files(payload):
    """Accept a meeting, a list-recordings body, or a bare file list."""
    if isinstance(payload, list):
        if payload and isinstance(payload[0], dict) and (
            g(payload[0], "recording_type", "recordingType") or g(payload[0], "download_url", "downloadUrl")
        ):
            return payload
        return []
    files = g(payload, "recording_files", "recordingFiles")
    if isinstance(files, list):
        return files
    meetings = g(payload, "meetings")
    if isinstance(meetings, list):
        return meetings
    data = g(payload, "data")
    if isinstance(data, dict):
        return recording_files(data)
    return []


def select_meeting(payload, meeting_id=None):
    meetings = None
    if isinstance(payload, dict):
        meetings = g(payload, "meetings")
        if meetings is None and isinstance(g(payload, "data"), dict):
            meetings = g(payload["data"], "meetings")
    if not meetings:
        return payload if isinstance(payload, dict) else None
    if meeting_id is not None:
        want = str(meeting_id).replace(" ", "").replace("-", "")
        for meeting in meetings:
            mid = str(g(meeting, "id", "meeting_id", "meetingId", default="")).replace(" ", "").replace("-", "")
            uuid = str(g(meeting, "uuid", default=""))
            if mid == want or uuid == str(meeting_id):
                return meeting
        return None
    if len(meetings) == 1:
        return meetings[0]
    return None


def _type(f):
    return str(g(f, "recording_type", "recordingType", default="")).strip().lower()


def _is_mp4(f):
    kind = str(g(f, "file_type", "fileType", default="")).upper()
    ext = str(g(f, "file_extension", "fileExtension", default="")).upper()
    return kind == "MP4" or ext == "MP4"


def _completed(f):
    status = str(g(f, "status", default="completed")).lower()
    return status in ("completed", "")


def _span(f):
    start = parse_time(g(f, "recording_start", "recordingStart"))
    end = parse_time(g(f, "recording_end", "recordingEnd"))
    if start and end and end > start:
        return start, end, (end - start).total_seconds()
    return start, end, 0.0


def _overlap(a, b):
    start = max(a[0], b[0])
    end = min(a[1], b[1])
    if end <= start:
        return 0.0
    return (end - start).total_seconds()


def _candidates(files, types):
    want = set(types)
    out = []
    for f in files:
        if not _is_mp4(f) or not _completed(f):
            continue
        if _type(f) not in want:
            continue
        out.append(f)
    return out


def window_duration(window):
    return (window[1] - window[0]).total_seconds()


def _pick_overlapping(files, window):
    if not files:
        return None
    if window is None:
        return max(files, key=lambda f: (_span(f)[2], int(g(f, "file_size", "fileSize", default=0) or 0)))
    session = window_duration(window)
    best = None
    best_key = None
    for f in files:
        start, end, dur = _span(f)
        size = int(g(f, "file_size", "fileSize", default=0) or 0)
        if start and end:
            ov = _overlap((start, end), window)
            if ov < 0.5 * min(dur or session, session) and ov < 30:
                continue
        else:
            ov = 0
        key = (dur, size, ov)
        if best_key is None or key > best_key:
            best_key = key
            best = f
    return best


def file_public(f, reference_start, path):
    start, end, dur = _span(f)
    offset = 0.0
    if start and reference_start:
        offset = (start - reference_start).total_seconds()
    info = {
        "recordingType": _type(f),
        "recordingStart": g(f, "recording_start", "recordingStart"),
        "recordingEnd": g(f, "recording_end", "recordingEnd"),
        "fileSize": int(g(f, "file_size", "fileSize", default=0) or 0),
        "durationSec": round(dur, 3),
        "offsetSec": round(offset, 3),
        "path": path,
        "id": g(f, "id"),
    }
    return info, g(f, "download_url", "downloadUrl"), start


def build_manifest(payload, date, raw_dir, meeting_id=None):
    meeting = select_meeting(payload, meeting_id)
    if meeting is None and isinstance(payload, dict) and g(payload, "meetings"):
        raise SystemExit("more than one meeting in the JSON; pass --meeting-id")
    if not isinstance(meeting, dict):
        raise SystemExit("JSON has no meeting object")
    files = g(meeting, "recording_files", "recordingFiles") or []
    combined_files = _candidates(files, COMBINED_TYPES)
    primary = None
    window = None
    # The longest combined file is the session. A short extra clip (11 Dec has a
    # 34 second file before the real session) must not become the reference.
    if combined_files:
        primary = max(combined_files, key=lambda f: (_span(f)[2], int(g(f, "file_size", "fileSize", default=0) or 0)))
        start, end, _dur = _span(primary)
        if start and end:
            window = (start, end)
    speaker = _pick_overlapping(_candidates(files, SPEAKER_TYPES), window)
    screen = _pick_overlapping(_candidates(files, SCREEN_TYPES), window)
    ref_start = None
    if primary:
        ref_start = _span(primary)[0]
    elif speaker:
        ref_start = _span(speaker)[0]

    stem = date
    paths = {
        "combined": os.path.join(raw_dir, f"{stem}.mp4"),
        "face": os.path.join(raw_dir, f"{stem}-speaker.mp4"),
        "screen": os.path.join(raw_dir, f"{stem}-screen.mp4"),
    }
    chosen = {}
    downloads = {}
    if primary:
        info, url, _st = file_public(primary, ref_start, paths["combined"])
        chosen["combined"] = info
        downloads["combined"] = url
    if speaker:
        info, url, _st = file_public(speaker, ref_start, paths["face"])
        chosen["face"] = info
        downloads["face"] = url
    if screen:
        info, url, _st = file_public(screen, ref_start, paths["screen"])
        chosen["screen"] = info
        downloads["screen"] = url

    missing = [name for name in ("face", "screen") if name not in chosen]
    if missing:
        mode = "combined-fallback"
        warning = WARNING
        if missing != ["face", "screen"]:
            warning = (
                "WARNING: separate Zoom files are incomplete for this session "
                f"(missing {', '.join(missing)}). "
                "Falling back to the combined recording. The face is cropped from the small "
                "webcam tile and upscaled, so it will look soft. Put this warning in the job report."
            )
    else:
        mode = "separate"
        warning = None
    manifest = {
        "mode": mode,
        "warning": warning,
        "date": date,
        "meetingId": g(meeting, "id"),
        "topic": g(meeting, "topic"),
        "reference": "combined" if primary else "face",
        "referenceStart": g(primary or speaker or {}, "recording_start", "recordingStart") if (primary or speaker) else None,
        "files": chosen,
    }
    plan = {
        "mode": mode,
        "warning": warning,
        "downloads": [
            {"role": role, "path": paths[role], "downloadUrl": downloads.get(role), **{k: chosen[role][k] for k in ("recordingType", "recordingStart", "offsetSec", "fileSize") if role in chosen}}
            for role in ("combined", "face", "screen")
            if role in chosen
        ],
    }
    return manifest, plan


def _self_test():
    # 11 Dec shape: a 34s extra clip, then the real session. Same start on the long files.
    meeting = {
        "id": 95542437668,
        "topic": "Friday Mastermind Session",
        "recording_files": [
            {"file_type": "MP4", "recording_type": "shared_screen", "file_size": 1504810,
             "recording_start": "2026-12-11T14:00:05Z", "recording_end": "2026-12-11T14:00:39Z",
             "status": "completed", "download_url": "https://example.invalid/short-screen"},
            {"file_type": "MP4", "recording_type": "active_speaker", "file_size": 135993,
             "recording_start": "2026-12-11T14:00:05Z", "recording_end": "2026-12-11T14:00:39Z",
             "status": "completed", "download_url": "https://example.invalid/short-speaker"},
            {"file_type": "MP4", "recording_type": "shared_screen_with_speaker_view", "file_size": 1470745,
             "recording_start": "2026-12-11T14:00:05Z", "recording_end": "2026-12-11T14:00:39Z",
             "status": "completed", "download_url": "https://example.invalid/short-combined"},
            {"file_type": "MP4", "recording_type": "shared_screen", "file_size": 660837875,
             "recording_start": "2026-12-11T14:05:34Z", "recording_end": "2026-12-11T16:36:20Z",
             "status": "completed", "download_url": "https://example.invalid/screen"},
            {"file_type": "MP4", "recording_type": "active_speaker", "file_size": 602851932,
             "recording_start": "2026-12-11T14:05:34Z", "recording_end": "2026-12-11T16:36:20Z",
             "status": "completed", "download_url": "https://example.invalid/speaker"},
            {"file_type": "TRANSCRIPT", "recording_type": "audio_transcript", "file_size": 151857,
             "recording_start": "2026-12-11T14:05:34Z", "recording_end": "2026-12-11T16:36:20Z",
             "status": "completed", "download_url": "https://example.invalid/vtt"},
            {"file_type": "MP4", "recording_type": "shared_screen_with_speaker_view", "file_size": 910165364,
             "recording_start": "2026-12-11T14:05:34Z", "recording_end": "2026-12-11T16:36:20Z",
             "status": "completed", "download_url": "https://example.invalid/combined"},
            {"file_type": "CHAT", "recording_type": "chat_file", "file_size": 100,
             "recording_start": "2026-12-11T14:05:34Z", "recording_end": "2026-12-11T16:36:20Z",
             "status": "completed"},
        ],
    }
    manifest, plan = build_manifest(meeting, "2026-12-11", "/home/user/zoom/raw")
    assert manifest["mode"] == "separate", manifest["mode"]
    assert manifest["warning"] is None
    assert manifest["files"]["face"]["recordingType"] == "active_speaker"
    assert manifest["files"]["face"]["fileSize"] == 602851932
    assert manifest["files"]["screen"]["recordingType"] == "shared_screen"
    assert manifest["files"]["combined"]["fileSize"] == 910165364
    assert manifest["files"]["face"]["offsetSec"] == 0.0
    assert manifest["files"]["screen"]["offsetSec"] == 0.0
    assert manifest["files"]["face"]["path"].endswith("2026-12-11-speaker.mp4")
    blob = json.dumps(manifest)
    assert "example.invalid" not in blob
    assert "download" not in blob.lower()
    urls = {row["role"]: row["downloadUrl"] for row in plan["downloads"]}
    assert urls["face"].endswith("/speaker")
    assert urls["screen"].endswith("/screen")
    # speaker starts 1.5s after the combined file
    meeting["recording_files"][4]["recording_start"] = "2026-12-11T14:05:35.500Z"
    manifest, _plan = build_manifest(meeting, "2026-12-11", "/tmp")
    assert abs(manifest["files"]["face"]["offsetSec"] - 1.5) < 0.01, manifest["files"]["face"]
    # no separate files
    bare = {"id": 1, "recording_files": [meeting["recording_files"][6]]}
    manifest, _plan = build_manifest(bare, "2026-12-04", "/tmp")
    assert manifest["mode"] == "combined-fallback"
    assert "job report" in manifest["warning"]
    # camelCase from the connector, and a list wrapper
    camel = {"meetings": [{
        "id": 7,
        "recordingFiles": [{
            "fileType": "MP4", "recordingType": "active_speaker", "fileSize": 10,
            "recordingStart": "2026-12-04T14:00:29Z", "recordingEnd": "2026-12-04T17:04:08Z",
            "status": "completed", "downloadUrl": "https://example.invalid/a",
        }, {
            "fileType": "MP4", "recordingType": "shared_screen", "fileSize": 11,
            "recordingStart": "2026-12-04T14:00:29Z", "recordingEnd": "2026-12-04T17:04:08Z",
            "status": "completed", "downloadUrl": "https://example.invalid/b",
        }, {
            "fileType": "MP4", "recordingType": "shared_screen_with_speaker_view", "fileSize": 12,
            "recordingStart": "2026-12-04T14:00:29Z", "recordingEnd": "2026-12-04T17:04:08Z",
            "status": "completed", "downloadUrl": "https://example.invalid/c",
        }],
    }]}
    manifest, _plan = build_manifest(camel, "2026-12-04", "/tmp", meeting_id=7)
    assert manifest["mode"] == "separate"
    # gallery is not the face
    gallery = {"id": 3, "recording_files": [
        {"file_type": "MP4", "recording_type": "gallery_view", "file_size": 999,
         "recording_start": "2026-12-04T14:00:29Z", "recording_end": "2026-12-04T17:04:08Z", "status": "completed"},
        {"file_type": "MP4", "recording_type": "shared_screen_with_speaker_view", "file_size": 50,
         "recording_start": "2026-12-04T14:00:29Z", "recording_end": "2026-12-04T17:04:08Z", "status": "completed"},
    ]}
    manifest, _plan = build_manifest(gallery, "2026-12-04", "/tmp")
    assert manifest["mode"] == "combined-fallback"
    assert "face" not in manifest["files"]
    print("zoom_sources self-test ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json_path", nargs="?", help="meeting JSON from recordings_list (or a list response)")
    ap.add_argument("--date", required="--self-test" not in sys.argv, help="Friday date YYYY-MM-DD")
    ap.add_argument("--raw-dir", default="/home/user/zoom/raw")
    ap.add_argument("--meeting-id", help="required when the JSON has more than one meeting")
    ap.add_argument("--manifest", help="write the URL-free manifest here (default: RAW/<date>.sources.json)")
    ap.add_argument("--plan", action="store_true", help="print download URLs as JSON on stdout")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        _self_test()
        return
    with open(args.json_path, encoding="utf-8") as f:
        payload = json.load(f)
    manifest, plan = build_manifest(payload, args.date, args.raw_dir, args.meeting_id)
    out = args.manifest or os.path.join(args.raw_dir, f"{args.date}.sources.json")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print(f"[zoom_sources] {manifest['mode']} -> {out}", file=sys.stderr)
    if manifest.get("warning"):
        print(manifest["warning"], file=sys.stderr)
    if args.plan:
        json.dump(plan, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        for row in plan["downloads"]:
            print(f"{row['role']}\t{row['recordingType']}\toffset {row['offsetSec']}\t{row['path']}")


if __name__ == "__main__":
    main()
