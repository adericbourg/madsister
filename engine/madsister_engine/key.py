"""Song key estimate: a 12-bin pitch-class profile matched against the 24 Krumhansl–Kessler key profiles."""

import numpy as np

from madsister_engine.add_heuristic import _pitch_class
from madsister_engine.bass import _BASS_TONES
from madsister_engine.quantize import NO_CHORD, ChordSegment

# Krumhansl & Kessler (1982) probe-tone ratings, tonic first.
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
MAJOR_NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
MINOR_NAMES = ["Cm", "C#m", "Dm", "Ebm", "Em", "Fm", "F#m", "Gm", "G#m", "Am", "Bbm", "Bm"]  # circle-of-fifths spellings


def chord_profile(segments: list[ChordSegment]) -> np.ndarray:
    """Each chord's tones (root + `bass._BASS_TONES`), weighted by the segment's duration; N is skipped."""
    profile = np.zeros(12)
    for seg in segments:
        if seg.label == NO_CHORD:
            continue
        root, _, quality = seg.label.partition(":")
        pc = _pitch_class(root)
        for interval in (0, *_BASS_TONES.get(quality.split("/")[0], ())):
            profile[(pc + interval) % 12] += seg.end - seg.start
    return profile


def chroma_profile(chroma: np.ndarray) -> np.ndarray:
    return chroma.mean(axis=1)


def estimate_key(profile: np.ndarray) -> str | None:
    """The best-matching key as "C" / "Am" (the app's format); None for a silent or chordless profile."""
    if np.ptp(profile) == 0:  # silence, or every pitch class equal: no key to find, and the correlation would be NaN
        return None
    # Pearson correlation, not a dot product: it ignores the profile's overall level (loud vs quiet, long vs short song).
    scores = [
        (np.corrcoef(profile, np.roll(template, tonic))[0, 1], names[tonic])
        for template, names in ((MAJOR, MAJOR_NAMES), (MINOR, MINOR_NAMES))
        for tonic in range(12)
    ]
    return max(scores)[1]
