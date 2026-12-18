#!/usr/bin/env python3
"""Align a speaker or screen file to the reference recording clock.

Word timings and the edit stay on the reference clock (the combined file, the
one the WAV was made from). A separate file's timestamp is:

    file_time = reference_time - offset_sec

offset_sec is file_recording_start - reference_recording_start. Audio
cross-correlation then nudges that by a fraction of a second when both files
have the same meeting audio. A weak peak keeps the timestamp offset.
"""
import sys

import numpy as np


def refine_offset(ref, other, sr, coarse, search):
    """Return (offset_sec, peak).

    `ref` is audio at reference time t0. `other` starts at file time
    (t0 - coarse - search) and is longer than `ref` by about 2*search.
    offset_sec is the value to subtract from a reference time.
    peak is 1.0 for a perfect match and near 0 for unrelated audio.
    """
    ref = np.asarray(ref, dtype=np.float64)
    other = np.asarray(other, dtype=np.float64)
    if ref.size < sr or other.size < ref.size + 8:
        return float(coarse), 0.0
    ref = ref - ref.mean()
    other = other - other.mean()
    ref_rms = float(np.sqrt(np.mean(ref ** 2))) + 1e-9
    other_rms = float(np.sqrt(np.mean(other ** 2))) + 1e-9
    ref = ref / ref_rms
    other = other / other_rms
    corr = np.correlate(other, ref, mode="valid")
    i = int(np.argmax(corr))
    peak = float(corr[i]) / len(ref)
    offset = float(coarse) + float(search) - (i / float(sr))
    return offset, peak


def accept_offset(coarse, refined, peak, min_peak=0.35, max_shift=None):
    """Keep the timestamp offset when the correlation peak is weak or far away."""
    if max_shift is None:
        max_shift = 1e9
    if peak < min_peak or abs(refined - coarse) > max_shift:
        return float(coarse), False
    return float(refined), True


def _self_test():
    sr = 1600
    rng = np.random.default_rng(4)
    ref = rng.normal(0, 1, sr * 4)
    coarse = 0.5
    search = 1.0
    true = 0.70
    # other starts at t0 - coarse - search, and the match sits at true offset
    lead = int(round((coarse + search - true) * sr))
    other = np.concatenate([np.zeros(lead), ref, np.zeros(int(2 * search * sr))])
    # trim to the expected length: ref + 2*search
    need = len(ref) + int(2 * search * sr)
    other = other[:need]
    got, peak = refine_offset(ref, other, sr, coarse, search)
    assert abs(got - true) < (2 / sr), (got, true, peak)
    assert peak > 0.8, peak
    kept, ok = accept_offset(coarse, got, peak, max_shift=search)
    assert ok and abs(kept - true) < (2 / sr)
    # noise does not move the timestamp
    noise = rng.normal(0, 1, need)
    bad, weak = refine_offset(ref, noise, sr, coarse, search)
    kept, ok = accept_offset(coarse, bad, weak)
    assert not ok and kept == coarse, (ok, kept, weak)
    print("av_sync self-test ok", round(got, 4), "peak", round(peak, 3))


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _self_test()
    else:
        print("usage: python3 av_sync.py --self-test", file=sys.stderr)
        sys.exit(2)
