"""Tests for the core audio synthesizer module."""

import os
import struct
import tempfile
import wave
import unittest

from voicegibber.emotions import get_emotion_modifier
from voicegibber.exporter import export_wav, read_wav_info, read_wav_samples
from voicegibber.synthesizer import Synthesizer, synthesize
from voicegibber.voice import get_voice_profile


class TestSynthesizer(unittest.TestCase):
    """Tests for the Synthesizer class."""

    def setUp(self):
        self.synth = Synthesizer(sample_rate=22050, seed=42)
        self.voice = get_voice_profile("default")

    def test_synthesize_returns_audio_and_sequence(self):
        """Test that synthesize returns audio samples and a sequence."""
        audio, seq = self.synth.synthesize("hello world", self.voice)
        self.assertIsInstance(audio, list)
        self.assertIsInstance(seq, object)
        self.assertGreater(len(audio), 0)

    def test_synthesize_english_text(self):
        """Test synthesis of English text produces non-silent audio."""
        audio, seq = self.synth.synthesize(
            "Hello, welcome to our village!",
            self.voice,
        )
        self.assertGreater(len(audio), 0)
        # Audio should not be all zeros
        max_val = max(abs(s) for s in audio)
        self.assertGreater(max_val, 0.01, "Audio should not be silent")

    def test_synthesize_chinese_text(self):
        """Test synthesis of Chinese text."""
        audio, seq = self.synth.synthesize(
            "你好世界",
            self.voice,
            lang="zh",
        )
        self.assertGreater(len(audio), 0)
        max_val = max(abs(s) for s in audio)
        self.assertGreater(max_val, 0.01)

    def test_synthesize_japanese_text(self):
        """Test synthesis of Japanese text."""
        audio, seq = self.synth.synthesize(
            "こんにちは",
            self.voice,
            lang="ja",
        )
        self.assertGreater(len(audio), 0)

    def test_synthesize_korean_text(self):
        """Test synthesis of Korean text."""
        audio, seq = self.synth.synthesize(
            "안녕하세요",
            self.voice,
            lang="ko",
        )
        self.assertGreater(len(audio), 0)

    def test_synthesize_empty_text(self):
        """Test that empty text returns empty audio."""
        audio, seq = self.synth.synthesize("", self.voice)
        self.assertEqual(len(audio), 0)

    def test_synthesize_with_emotion(self):
        """Test synthesis with emotion modifier."""
        emotion = get_emotion_modifier("happy")
        audio, seq = self.synth.synthesize(
            "test",
            self.voice,
            emotion=emotion,
        )
        self.assertGreater(len(audio), 0)

    def test_different_voices_produce_different_audio(self):
        """Test that different voice profiles produce different results."""
        child_voice = get_voice_profile("child")
        monster_voice = get_voice_profile("monster")

        audio_child, _ = self.synth.synthesize("hello", child_voice, seed=42)
        audio_monster, _ = self.synth.synthesize("hello", monster_voice, seed=42)

        # They should have different lengths due to different speeds
        # or at least different content
        self.assertNotEqual(audio_child, audio_monster)

    def test_seed_reproducibility(self):
        """Test that same seed produces same output."""
        audio1, _ = self.synth.synthesize("hello world", self.voice, seed=123)
        audio2, _ = self.synth.synthesize("hello world", self.voice, seed=123)
        self.assertEqual(audio1, audio2)

    def test_different_seeds_produce_different_output(self):
        """Test that different seeds produce different output."""
        audio1, _ = self.synth.synthesize("hello world", self.voice, seed=1)
        audio2, _ = self.synth.synthesize("hello world", self.voice, seed=2)
        self.assertNotEqual(audio1, audio2)

    def test_sample_rate_44100(self):
        """Test synthesis at 44100 Hz sample rate."""
        synth = Synthesizer(sample_rate=44100, seed=42)
        audio, seq = synth.synthesize("test", self.voice)
        self.assertGreater(len(audio), 0)

    def test_convenience_function(self):
        """Test the module-level synthesize() convenience function."""
        audio, seq = synthesize(
            "hello",
            self.voice,
            sample_rate=22050,
            seed=42,
        )
        self.assertGreater(len(audio), 0)

    def test_audio_not_clipped(self):
        """Test that audio samples are within valid range."""
        audio, _ = self.synth.synthesize(
            "Hello, welcome to our village!",
            self.voice,
        )
        for sample in audio:
            self.assertGreaterEqual(sample, -1.0)
            self.assertLessEqual(sample, 1.0)

    def test_longer_text_produces_longer_audio(self):
        """Test that longer text produces longer audio."""
        short_audio, _ = self.synth.synthesize("hi", self.voice, seed=42)
        long_audio, _ = self.synth.synthesize(
            "Hello, welcome to our village!",
            self.voice,
            seed=42,
        )
        self.assertGreater(len(long_audio), len(short_audio))


class TestWAVExport(unittest.TestCase):
    """Tests for WAV file export functionality."""

    def setUp(self):
        self.synth = Synthesizer(sample_rate=22050, seed=42)
        self.voice = get_voice_profile("default")
        self.tmpdir = tempfile.mkdtemp()

    def test_export_wav_creates_valid_file(self):
        """Test that WAV export creates a valid WAV file."""
        audio, _ = self.synth.synthesize("hello world", self.voice)
        filepath = os.path.join(self.tmpdir, "test.wav")
        result = export_wav(audio, filepath, sample_rate=22050)

        self.assertTrue(os.path.exists(result))

        # Verify it's a valid WAV file
        with wave.open(result, "rb") as wf:
            self.assertEqual(wf.getnchannels(), 1)
            self.assertEqual(wf.getsampwidth(), 2)
            self.assertEqual(wf.getframerate(), 22050)
            self.assertGreater(wf.getnframes(), 0)

    def test_export_wav_44100(self):
        """Test WAV export at 44100 Hz."""
        synth = Synthesizer(sample_rate=44100, seed=42)
        audio, _ = synth.synthesize("test", self.voice)
        filepath = os.path.join(self.tmpdir, "test44100.wav")
        export_wav(audio, filepath, sample_rate=44100)

        with wave.open(filepath, "rb") as wf:
            self.assertEqual(wf.getframerate(), 44100)

    def test_export_wav_duration_matches(self):
        """Test that WAV duration matches expected duration."""
        audio, _ = self.synth.synthesize("hello world", self.voice)
        filepath = os.path.join(self.tmpdir, "test_dur.wav")
        export_wav(audio, filepath, sample_rate=22050)

        info = read_wav_info(filepath)
        expected_duration = len(audio) / 22050
        self.assertAlmostEqual(info["duration"], expected_duration, places=2)

    def test_read_wav_samples_roundtrip(self):
        """Test that reading back WAV samples preserves audio."""
        audio, _ = self.synth.synthesize("hello", self.voice)
        filepath = os.path.join(self.tmpdir, "test_rt.wav")
        export_wav(audio, filepath, sample_rate=22050)

        read_samples, sr = read_wav_samples(filepath)
        self.assertEqual(sr, 22050)
        self.assertEqual(len(read_samples), len(audio))

        # Samples should be close (16-bit quantization introduces small error)
        for orig, read in zip(audio, read_samples):
            self.assertAlmostEqual(orig, read, places=3)

    def test_export_wav_creates_directories(self):
        """Test that export creates parent directories if needed."""
        audio, _ = self.synth.synthesize("test", self.voice)
        filepath = os.path.join(self.tmpdir, "sub", "dir", "test.wav")
        export_wav(audio, filepath)

        self.assertTrue(os.path.exists(filepath))


class TestSynthesizerIntegration(unittest.TestCase):
    """Integration tests combining multiple features."""

    def setUp(self):
        self.synth = Synthesizer(sample_rate=22050, seed=42)

    def test_all_voice_emotion_combinations(self):
        """Test that all voice + emotion combinations produce audio."""
        from voicegibber.voice import list_voice_profiles
        from voicegibber.emotions import list_emotion_modifiers

        voices = list_voice_profiles()
        emotions = list_emotion_modifiers()

        for vname, voice in voices.items():
            for ename, emotion in emotions.items():
                audio, seq = self.synth.synthesize(
                    "test",
                    voice,
                    emotion=emotion,
                )
                self.assertGreater(
                    len(audio), 0,
                    f"Voice={vname}, Emotion={ename} produced no audio"
                )
                max_val = max(abs(s) for s in audio)
                self.assertGreater(
                    max_val, 0.001,
                    f"Voice={vname}, Emotion={ename} produced silent audio"
                )

    def test_batch_synthesis(self):
        """Test synthesizing multiple texts in sequence."""
        texts = [
            "Hello!",
            "你好世界",
            "This is a longer sentence with more syllables.",
            "Short.",
        ]
        for text in texts:
            voice = get_voice_profile("default")
            audio, seq = self.synth.synthesize(text, voice)
            self.assertGreater(len(audio), 0)


if __name__ == "__main__":
    unittest.main()
