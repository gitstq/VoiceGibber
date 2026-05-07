"""Tests for WAV/JSON export functionality."""

import json
import os
import struct
import tempfile
import unittest
import wave

from voicegibber.exporter import (
    batch_export_json,
    batch_export_wav,
    export_json,
    export_wav,
    read_wav_info,
    read_wav_samples,
)
from voicegibber.syllable import (
    GibberishSyllable,
    SyllableSequence,
    generate_syllable_sequence,
)
from voicegibber.synthesizer import Synthesizer
from voicegibber.voice import get_voice_profile


class TestExportWAV(unittest.TestCase):
    """Tests for WAV file export."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.synth = Synthesizer(sample_rate=22050, seed=42)
        self.voice = get_voice_profile("default")
        self.audio, self.seq = self.synth.synthesize("hello world", self.voice)

    def test_export_creates_file(self):
        """Test that export creates a file."""
        filepath = os.path.join(self.tmpdir, "test.wav")
        result = export_wav(self.audio, filepath)
        self.assertTrue(os.path.exists(result))

    def test_export_wav_format(self):
        """Test WAV file format is correct."""
        filepath = os.path.join(self.tmpdir, "format.wav")
        export_wav(self.audio, filepath, sample_rate=22050)

        with wave.open(filepath, "rb") as wf:
            self.assertEqual(wf.getnchannels(), 1)  # Mono
            self.assertEqual(wf.getsampwidth(), 2)  # 16-bit
            self.assertEqual(wf.getframerate(), 22050)

    def test_export_wav_44100(self):
        """Test WAV export at 44100 Hz."""
        synth = Synthesizer(sample_rate=44100, seed=42)
        audio, _ = synth.synthesize("test", self.voice)
        filepath = os.path.join(self.tmpdir, "sr44100.wav")
        export_wav(audio, filepath, sample_rate=44100)

        with wave.open(filepath, "rb") as wf:
            self.assertEqual(wf.getframerate(), 44100)

    def test_export_wav_non_silent(self):
        """Test that exported WAV is not silent."""
        filepath = os.path.join(self.tmpdir, "nonsilent.wav")
        export_wav(self.audio, filepath)

        samples, sr = read_wav_samples(filepath)
        max_val = max(abs(s) for s in samples)
        self.assertGreater(max_val, 0.01)

    def test_export_wav_volume(self):
        """Test volume parameter."""
        filepath_normal = os.path.join(self.tmpdir, "vol_normal.wav")
        filepath_loud = os.path.join(self.tmpdir, "vol_loud.wav")

        export_wav(self.audio, filepath_normal, volume=1.0)
        export_wav(self.audio, filepath_loud, volume=2.0)

        samples_normal, _ = read_wav_samples(filepath_normal)
        samples_loud, _ = read_wav_samples(filepath_loud)

        # Louder version should have higher peak (but may be clipped)
        peak_normal = max(abs(s) for s in samples_normal)
        peak_loud = max(abs(s) for s in samples_loud)
        # At minimum they should be equal (if normal was already near max)
        self.assertGreaterEqual(peak_loud, peak_normal * 0.9)

    def test_export_wav_creates_parent_dirs(self):
        """Test that parent directories are created."""
        filepath = os.path.join(self.tmpdir, "a", "b", "c", "test.wav")
        export_wav(self.audio, filepath)
        self.assertTrue(os.path.exists(filepath))

    def test_export_empty_audio(self):
        """Test exporting empty audio."""
        filepath = os.path.join(self.tmpdir, "empty.wav")
        export_wav([], filepath)
        self.assertTrue(os.path.exists(filepath))

        with wave.open(filepath, "rb") as wf:
            self.assertEqual(wf.getnframes(), 0)


class TestReadWAV(unittest.TestCase):
    """Tests for reading WAV files."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.synth = Synthesizer(sample_rate=22050, seed=42)
        self.voice = get_voice_profile("default")
        self.audio, self.seq = self.synth.synthesize("hello", self.voice)
        self.filepath = os.path.join(self.tmpdir, "test.wav")
        export_wav(self.audio, self.filepath)

    def test_read_wav_info(self):
        """Test reading WAV file info."""
        info = read_wav_info(self.filepath)
        self.assertEqual(info["channels"], 1)
        self.assertEqual(info["sample_width"], 2)
        self.assertEqual(info["frame_rate"], 22050)
        self.assertGreater(info["num_frames"], 0)
        self.assertGreater(info["duration"], 0.0)
        self.assertEqual(info["compression"], "NONE")

    def test_read_wav_samples(self):
        """Test reading WAV samples."""
        samples, sr = read_wav_samples(self.filepath)
        self.assertEqual(sr, 22050)
        self.assertEqual(len(samples), len(self.audio))
        self.assertIsInstance(samples[0], float)

    def test_read_wav_samples_range(self):
        """Test that read samples are in valid range."""
        samples, _ = read_wav_samples(self.filepath)
        for s in samples:
            self.assertGreaterEqual(s, -1.0)
            self.assertLessEqual(s, 1.0)


class TestExportJSON(unittest.TestCase):
    """Tests for JSON metadata export."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.seq = generate_syllable_sequence("hello world", seed=42)

    def test_export_creates_file(self):
        """Test that JSON export creates a file."""
        filepath = os.path.join(self.tmpdir, "test.json")
        result = export_json(self.seq, filepath)
        self.assertTrue(os.path.exists(result))

    def test_json_content(self):
        """Test JSON file content."""
        filepath = os.path.join(self.tmpdir, "content.json")
        export_json(self.seq, filepath)

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(data["original_text"], "hello world")
        self.assertEqual(data["language"], "en")
        self.assertGreater(data["total_syllables"], 0)
        self.assertGreater(data["total_duration"], 0.0)
        self.assertIsInstance(data["syllables"], list)

    def test_json_syllable_details(self):
        """Test JSON syllable detail format."""
        filepath = os.path.join(self.tmpdir, "details.json")
        export_json(self.seq, filepath)

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        for syl_data in data["syllables"]:
            self.assertIn("vowel", syl_data)
            self.assertIn("duration", syl_data)
            self.assertIn("pitch", syl_data)
            self.assertIn("is_pause", syl_data)

    def test_json_with_extra_metadata(self):
        """Test JSON export with extra metadata."""
        filepath = os.path.join(self.tmpdir, "meta.json")
        metadata = {"voice": "child", "emotion": "happy"}
        export_json(self.seq, filepath, metadata)

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertIn("metadata", data)
        self.assertEqual(data["metadata"]["voice"], "child")

    def test_json_creates_parent_dirs(self):
        """Test that parent directories are created."""
        filepath = os.path.join(self.tmpdir, "a", "b", "test.json")
        export_json(self.seq, filepath)
        self.assertTrue(os.path.exists(filepath))


class TestBatchExport(unittest.TestCase):
    """Tests for batch export functionality."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.synth = Synthesizer(sample_rate=22050, seed=42)
        self.voice = get_voice_profile("default")

    def test_batch_export_wav(self):
        """Test batch WAV export."""
        items = []
        for i in range(3):
            audio, _ = self.synth.synthesize(f"line {i}", self.voice)
            items.append((audio, f"line_{i}"))

        out_dir = os.path.join(self.tmpdir, "batch_wav")
        results = batch_export_wav(items, out_dir)

        self.assertEqual(len(results), 3)
        for path in results:
            self.assertTrue(os.path.exists(path))

    def test_batch_export_json(self):
        """Test batch JSON export."""
        items = []
        for i in range(3):
            seq = generate_syllable_sequence(f"line {i}", seed=42 + i)
            items.append((seq, f"line_{i}"))

        out_dir = os.path.join(self.tmpdir, "batch_json")
        results = batch_export_json(items, out_dir)

        self.assertEqual(len(results), 3)
        for path in results:
            self.assertTrue(os.path.exists(path))

    def test_batch_export_with_prefix(self):
        """Test batch export with filename prefix."""
        items = [
            ([0.5, -0.3], "test"),
        ]
        out_dir = os.path.join(self.tmpdir, "prefix")
        results = batch_export_wav(items, out_dir, prefix="voice_")

        self.assertEqual(len(results), 1)
        self.assertIn("voice_test.wav", results[0])


if __name__ == "__main__":
    unittest.main()
