import numpy as np

from madsister_engine.key import chord_profile, chroma_profile, estimate_key
from madsister_engine.quantize import ChordSegment


def _progression(*labels):
    return [ChordSegment(i * 2.0, i * 2.0 + 2.0, label) for i, label in enumerate(labels)]


def test_estimate_key_of_a_major_cadence_is_its_tonic():
    assert estimate_key(chord_profile(_progression("C:maj", "F:maj", "G:7", "C:maj"))) == "C"


def test_estimate_key_of_a_minor_cadence_is_minor_not_its_relative_major():
    assert estimate_key(chord_profile(_progression("A:min", "D:min", "E:7", "A:min"))) == "Am"


def test_estimate_key_spells_black_key_tonics_and_skips_no_chord():
    assert estimate_key(chord_profile(_progression("N", "Bb:maj", "Eb:maj", "F:7", "Bb:maj/3"))) == "Bb"


def test_estimate_key_spells_minor_keys_on_the_circle_of_fifths():
    assert estimate_key(chord_profile(_progression("C#:min", "F#:min", "G#:7", "C#:min"))) == "C#m"


def test_estimate_key_of_chroma_follows_its_strongest_tones():
    # Given chroma frames that keep sounding the D major triad, with the other D major scale tones weaker
    chroma = np.full((12, 20), 0.05)
    chroma[[2, 6, 9]] = 1.0
    chroma[[4, 7, 11, 1]] = 0.4

    assert estimate_key(chroma_profile(chroma)) == "D"


def test_estimate_key_of_silence_is_none():
    assert estimate_key(chord_profile(_progression("N"))) is None
    assert estimate_key(np.zeros(12)) is None
    assert estimate_key(np.ones(12)) is None
