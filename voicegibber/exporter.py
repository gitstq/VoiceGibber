"""
VoiceGibber - WAV and JSON export functionality.

Handles exporting synthesized audio to WAV files and metadata to JSON.
"""

import json
import struct
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .syllable import SyllableSequence
from .utils import clamp_samples, float_to_int16, int16_to_bytes


def export_wav(
    samples: List[float],
    filepath: str,
    sample_rate: int = 22050,
    volume: float = 1.0,
) -> str:
    """Export audio samples to a WAV file.

    Args:
        samples: Float audio samples in range [-1.0, 1.0].
        filepath: Output file path.
        sample_rate: Sample rate in Hz.
        volume: Volume multiplier (0.0 to 2.0).

    Returns:
        Absolute path to the created WAV file.
    """
    # Apply volume
    if volume != 1.0:
        samples = [s * volume for s in samples]

    # Clamp to prevent clipping
    samples = clamp_samples(samples, 1.0)

    # Convert to 16-bit integers
    int_samples = float_to_int16(samples)

    # Ensure output directory exists
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Write WAV file using the wave module
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)  # Mono
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(int16_to_bytes(int_samples))

    return str(path.resolve())


def export_json(
    seq: SyllableSequence,
    filepath: str,
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> str:
    """Export syllable sequence metadata to a JSON file.

    Args:
        seq: SyllableSequence to export.
        filepath: Output file path.
        extra_metadata: Optional additional metadata to include.

    Returns:
        Absolute path to the created JSON file.
    """
    data = seq.to_dict()

    if extra_metadata:
        data["metadata"] = extra_metadata

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return str(path.resolve())


def read_wav_info(filepath: str) -> Dict[str, Any]:
    """Read basic information from a WAV file.

    Args:
        filepath: Path to WAV file.

    Returns:
        Dictionary with WAV file metadata.
    """
    with wave.open(filepath, "rb") as wf:
        return {
            "channels": wf.getnchannels(),
            "sample_width": wf.getsampwidth(),
            "frame_rate": wf.getframerate(),
            "num_frames": wf.getnframes(),
            "duration": wf.getnframes() / wf.getframerate(),
            "compression": wf.getcomptype(),
        }


def read_wav_samples(filepath: str) -> Tuple[List[float], int]:
    """Read audio samples from a WAV file.

    Args:
        filepath: Path to WAV file.

    Returns:
        Tuple of (samples as floats, sample_rate).
    """
    with wave.open(filepath, "rb") as wf:
        sample_rate = wf.getframerate()
        num_frames = wf.getnframes()
        raw_data = wf.readframes(num_frames)

    # Convert bytes to 16-bit integers
    num_samples = len(raw_data) // 2
    int_samples = struct.unpack(f"<{num_samples}h", raw_data)

    # Convert to float
    samples = [s / 32767.0 for s in int_samples]

    return samples, sample_rate


def batch_export_wav(
    items: List[Tuple[List[float], str]],
    output_dir: str,
    sample_rate: int = 22050,
    volume: float = 1.0,
    prefix: str = "",
) -> List[str]:
    """Export multiple audio items to WAV files.

    Args:
        items: List of (samples, name) tuples.
        output_dir: Output directory.
        sample_rate: Sample rate in Hz.
        volume: Volume multiplier.
        prefix: Filename prefix.

    Returns:
        List of created file paths.
    """
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    created: List[str] = []
    for samples, name in items:
        filename = f"{prefix}{name}.wav"
        filepath = str(out_path / filename)
        export_wav(samples, filepath, sample_rate, volume)
        created.append(filepath)

    return created


def batch_export_json(
    items: List[Tuple[SyllableSequence, str]],
    output_dir: str,
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """Export multiple syllable sequences to JSON files.

    Args:
        items: List of (sequence, name) tuples.
        output_dir: Output directory.
        extra_metadata: Optional additional metadata.

    Returns:
        List of created file paths.
    """
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    created: List[str] = []
    for seq, name in items:
        filename = f"{name}.json"
        filepath = str(out_path / filename)
        export_json(seq, filepath, extra_metadata)
        created.append(filepath)

    return created
