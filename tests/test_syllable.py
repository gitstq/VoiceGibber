"""Tests for the syllable generation and text analysis module."""

import unittest

from voicegibber.syllable import (
    GibberishSyllable,
    SyllableGenerator,
    SyllableSequence,
    generate_syllable_sequence,
)


class TestGibberishSyllable(unittest.TestCase):
    """Tests for the GibberishSyllable dataclass."""

    def test_default_values(self):
        """Test default syllable values."""
        syl = GibberishSyllable()
        self.assertEqual(syl.vowel, "a")
        self.assertEqual(syl.consonant_onset, "")
        self.assertEqual(syl.consonant_coda, "")
        self.assertAlmostEqual(syl.duration, 0.1)
        self.assertAlmostEqual(syl.pitch, 150.0)
        self.assertAlmostEqual(syl.stress, 0.5)
        self.assertFalse(syl.is_pause)

    def test_pause_syllable(self):
        """Test pause syllable creation."""
        syl = GibberishSyllable(is_pause=True, pause_duration=0.25)
        self.assertTrue(syl.is_pause)
        self.assertAlmostEqual(syl.pause_duration, 0.25)

    def test_to_dict(self):
        """Test dictionary serialization."""
        syl = GibberishSyllable(vowel="e", consonant_onset="b", pitch=200.0)
        d = syl.to_dict()
        self.assertEqual(d["vowel"], "e")
        self.assertEqual(d["consonant_onset"], "b")
        self.assertAlmostEqual(d["pitch"], 200.0)
        self.assertIn("is_pause", d)
        self.assertIn("duration", d)


class TestSyllableSequence(unittest.TestCase):
    """Tests for the SyllableSequence dataclass."""

    def test_empty_sequence(self):
        """Test empty sequence."""
        seq = SyllableSequence()
        self.assertEqual(len(seq.syllables), 0)
        self.assertEqual(seq.total_syllables, 0)
        self.assertAlmostEqual(seq.total_duration, 0.0)

    def test_to_dict(self):
        """Test dictionary serialization."""
        seq = SyllableSequence(
            original_text="hello",
            language="en",
            total_syllables=2,
            total_duration=0.3,
            syllables=[GibberishSyllable(vowel="a"), GibberishSyllable(vowel="e")],
        )
        d = seq.to_dict()
        self.assertEqual(d["original_text"], "hello")
        self.assertEqual(d["language"], "en")
        self.assertEqual(d["total_syllables"], 2)
        self.assertEqual(len(d["syllables"]), 2)


class TestSyllableGenerator(unittest.TestCase):
    """Tests for the SyllableGenerator class."""

    def test_generate_english(self):
        """Test syllable generation for English text."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("hello world", lang="en")
        self.assertEqual(seq.language, "en")
        self.assertGreater(seq.total_syllables, 0)
        self.assertGreater(seq.total_duration, 0.0)

    def test_generate_chinese(self):
        """Test syllable generation for Chinese text."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("你好世界", lang="zh")
        self.assertEqual(seq.language, "zh")
        # Each Chinese character should be one syllable
        self.assertEqual(seq.total_syllables, 4)

    def test_generate_japanese(self):
        """Test syllable generation for Japanese text."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("こんにちは", lang="ja")
        self.assertEqual(seq.language, "ja")
        self.assertGreater(seq.total_syllables, 0)

    def test_generate_korean(self):
        """Test syllable generation for Korean text."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("안녕하세요", lang="ko")
        self.assertEqual(seq.language, "ko")
        self.assertGreater(seq.total_syllables, 0)

    def test_generate_auto_detect_english(self):
        """Test auto language detection for English."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("Hello world", lang="auto")
        self.assertEqual(seq.language, "en")

    def test_generate_auto_detect_chinese(self):
        """Test auto language detection for Chinese."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("你好世界", lang="auto")
        self.assertEqual(seq.language, "zh")

    def test_generate_empty_text(self):
        """Test generation with empty text."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("", lang="en")
        self.assertEqual(seq.total_syllables, 0)
        self.assertEqual(len(seq.syllables), 0)

    def test_generate_with_punctuation(self):
        """Test that punctuation creates pauses."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("hello, world!", lang="en")
        has_pause = any(s.is_pause for s in seq.syllables)
        self.assertTrue(has_pause, "Punctuation should create pauses")

    def test_generate_with_speed(self):
        """Test that speed affects duration."""
        gen = SyllableGenerator(seed=42)
        seq_normal = gen.generate("hello world", lang="en", speed=1.0)
        seq_fast = gen.generate("hello world", lang="en", speed=2.0)
        self.assertLess(seq_fast.total_duration, seq_normal.total_duration)

    def test_generate_with_pitch(self):
        """Test that pitch parameters are applied."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("hello", lang="en", base_pitch=200.0, pitch_range=50.0)
        non_pause_syls = [s for s in seq.syllables if not s.is_pause]
        for syl in non_pause_syls:
            # Pitch should be near the base pitch
            self.assertGreater(syl.pitch, 100.0)
            self.assertLess(syl.pitch, 350.0)

    def test_seed_reproducibility(self):
        """Test that same seed produces same sequence."""
        gen1 = SyllableGenerator(seed=42)
        gen2 = SyllableGenerator(seed=42)
        seq1 = gen1.generate("hello world", lang="en")
        seq2 = gen2.generate("hello world", lang="en")
        self.assertEqual(seq1.total_syllables, seq2.total_syllables)
        for s1, s2 in zip(seq1.syllables, seq2.syllables):
            self.assertEqual(s1.vowel, s2.vowel)
            self.assertEqual(s1.consonant_onset, s2.consonant_onset)

    def test_original_text_preserved(self):
        """Test that original text is preserved in sequence."""
        gen = SyllableGenerator(seed=42)
        seq = gen.generate("Hello, world!", lang="en")
        self.assertEqual(seq.original_text, "Hello, world!")


class TestConvenienceFunction(unittest.TestCase):
    """Tests for the module-level generate_syllable_sequence function."""

    def test_basic_usage(self):
        """Test basic usage of convenience function."""
        seq = generate_syllable_sequence("hello", seed=42)
        self.assertIsInstance(seq, SyllableSequence)
        self.assertGreater(seq.total_syllables, 0)

    def test_with_all_parameters(self):
        """Test with all parameters specified."""
        seq = generate_syllable_sequence(
            text="hello world",
            lang="en",
            base_pitch=200.0,
            pitch_range=50.0,
            speed=1.5,
            seed=42,
        )
        self.assertGreater(seq.total_syllables, 0)
        self.assertGreater(seq.total_duration, 0.0)


if __name__ == "__main__":
    unittest.main()
