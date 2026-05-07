"""
VoiceGibber - Utility functions for audio signal processing.

Provides low-level audio generation primitives including sine waves,
noise generators, envelopes, and signal mixing utilities.
All synthesis is done from scratch using only the Python standard library.
"""

import math
import random
import struct
from typing import List, Tuple


def generate_sine_wave(
    frequency: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
    phase: float = 0.0,
) -> List[float]:
    """Generate a sine wave signal.

    Args:
        frequency: Frequency in Hz.
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude (0.0 to 1.0).
        phase: Initial phase in radians.

    Returns:
        List of float samples in range [-amplitude, amplitude].
    """
    num_samples = int(duration * sample_rate)
    samples: List[float] = []
    two_pi = 2.0 * math.pi
    for i in range(num_samples):
        t = i / sample_rate
        value = amplitude * math.sin(two_pi * frequency * t + phase)
        samples.append(value)
    return samples


def generate_noise(
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
    seed: int = 0,
) -> List[float]:
    """Generate white noise signal.

    Args:
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude (0.0 to 1.0).
        seed: Random seed for reproducibility. 0 means no fixed seed.

    Returns:
        List of float samples.
    """
    num_samples = int(duration * sample_rate)
    rng = random.Random(seed) if seed != 0 else random.Random()
    samples: List[float] = []
    for _ in range(num_samples):
        value = amplitude * (rng.random() * 2.0 - 1.0)
        samples.append(value)
    return samples


def generate_sawtooth_wave(
    frequency: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> List[float]:
    """Generate a sawtooth wave signal.

    Args:
        frequency: Frequency in Hz.
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude (0.0 to 1.0).

    Returns:
        List of float samples.
    """
    num_samples = int(duration * sample_rate)
    samples: List[float] = []
    for i in range(num_samples):
        t = i / sample_rate
        phase = (t * frequency) % 1.0
        value = amplitude * (2.0 * phase - 1.0)
        samples.append(value)
    return samples


def generate_square_wave(
    frequency: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> List[float]:
    """Generate a square wave signal.

    Args:
        frequency: Frequency in Hz.
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude (0.0 to 1.0).

    Returns:
        List of float samples.
    """
    num_samples = int(duration * sample_rate)
    samples: List[float] = []
    for i in range(num_samples):
        t = i / sample_rate
        phase = (t * frequency) % 1.0
        value = amplitude if phase < 0.5 else -amplitude
        samples.append(value)
    return samples


def generate_triangle_wave(
    frequency: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> List[float]:
    """Generate a triangle wave signal.

    Args:
        frequency: Frequency in Hz.
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude (0.0 to 1.0).

    Returns:
        List of float samples.
    """
    num_samples = int(duration * sample_rate)
    samples: List[float] = []
    for i in range(num_samples):
        t = i / sample_rate
        phase = (t * frequency) % 1.0
        value = amplitude * (4.0 * abs(phase - 0.5) - 1.0)
        samples.append(value)
    return samples


def apply_adsr_envelope(
    samples: List[float],
    sample_rate: int,
    attack: float = 0.02,
    decay: float = 0.01,
    sustain_level: float = 0.7,
    release: float = 0.05,
) -> List[float]:
    """Apply an ADSR (Attack-Decay-Sustain-Release) envelope to samples.

    Args:
        samples: Input audio samples.
        sample_rate: Samples per second.
        attack: Attack time in seconds.
        decay: Decay time in seconds.
        sustain_level: Sustain amplitude level (0.0 to 1.0).
        release: Release time in seconds.

    Returns:
        Envelope-modulated samples.
    """
    total_samples = len(samples)
    if total_samples == 0:
        return samples

    total_duration = total_samples / sample_rate
    # Ensure ADSR doesn't exceed total duration
    max_adsr = attack + decay + release
    if max_adsr > total_duration:
        scale = total_duration / max_adsr * 0.9
        attack *= scale
        decay *= scale
        release *= scale

    attack_samples = int(attack * sample_rate)
    decay_samples = int(decay * sample_rate)
    release_samples = int(release * sample_rate)

    result: List[float] = []
    for i in range(total_samples):
        if i < attack_samples:
            # Attack phase: ramp up from 0 to 1
            envelope = i / attack_samples if attack_samples > 0 else 1.0
        elif i < attack_samples + decay_samples:
            # Decay phase: ramp from 1 to sustain_level
            decay_progress = (i - attack_samples) / decay_samples if decay_samples > 0 else 1.0
            envelope = 1.0 - (1.0 - sustain_level) * decay_progress
        elif i < total_samples - release_samples:
            # Sustain phase
            envelope = sustain_level
        else:
            # Release phase: ramp from sustain_level to 0
            release_progress = (i - (total_samples - release_samples)) / release_samples if release_samples > 0 else 1.0
            envelope = sustain_level * (1.0 - release_progress)

        result.append(samples[i] * envelope)

    return result


def apply_fade_in(samples: List[float], fade_duration: float, sample_rate: int) -> List[float]:
    """Apply a linear fade-in to the beginning of samples.

    Args:
        samples: Input audio samples.
        fade_duration: Fade-in duration in seconds.
        sample_rate: Samples per second.

    Returns:
        Samples with fade-in applied.
    """
    fade_samples = int(fade_duration * sample_rate)
    result = list(samples)
    for i in range(min(fade_samples, len(result))):
        result[i] *= i / fade_samples
    return result


def apply_fade_out(samples: List[float], fade_duration: float, sample_rate: int) -> List[float]:
    """Apply a linear fade-out to the end of samples.

    Args:
        samples: Input audio samples.
        fade_duration: Fade-out duration in seconds.
        sample_rate: Samples per second.

    Returns:
        Samples with fade-out applied.
    """
    fade_samples = int(fade_duration * sample_rate)
    result = list(samples)
    total = len(result)
    for i in range(min(fade_samples, total)):
        idx = total - fade_samples + i
        if idx >= 0:
            result[idx] *= 1.0 - i / fade_samples
    return result


def mix_signals(signals: List[List[float]], weights: List[float] = None) -> List[float]:
    """Mix multiple signals together.

    Args:
        signals: List of signal sample lists.
        weights: Optional per-signal weights. Defaults to equal weight.

    Returns:
        Mixed signal samples.
    """
    if not signals:
        return []

    max_length = max(len(s) for s in signals)
    if weights is None:
        weights = [1.0 / len(signals)] * len(signals)

    result: List[float] = [0.0] * max_length
    for sig, weight in zip(signals, weights):
        for i in range(len(sig)):
            result[i] += sig[i] * weight

    return result


def normalize(samples: List[float], target_peak: float = 0.9) -> List[float]:
    """Normalize audio samples to a target peak amplitude.

    Args:
        samples: Input audio samples.
        target_peak: Target peak amplitude (0.0 to 1.0).

    Returns:
        Normalized samples.
    """
    if not samples:
        return samples

    peak = max(abs(s) for s in samples)
    if peak < 1e-10:
        return samples

    scale = target_peak / peak
    return [s * scale for s in samples]


def clamp_samples(samples: List[float], max_val: float = 1.0) -> List[float]:
    """Clamp samples to prevent clipping.

    Args:
        samples: Input audio samples.
        max_val: Maximum absolute value.

    Returns:
        Clamped samples.
    """
    return [max(-max_val, min(max_val, s)) for s in samples]


def float_to_int16(samples: List[float]) -> List[int]:
    """Convert float samples to 16-bit integer samples.

    Args:
        samples: Float samples in range [-1.0, 1.0].

    Returns:
        Integer samples in range [-32768, 32767].
    """
    return [int(max(-32768, min(32767, s * 32767))) for s in samples]


def int16_to_bytes(samples: List[int]) -> bytes:
    """Convert 16-bit integer samples to raw bytes.

    Args:
        samples: Integer samples.

    Returns:
        Packed byte data (little-endian).
    """
    return struct.pack(f"<{len(samples)}h", *samples)


def low_pass_filter_simple(
    samples: List[float],
    cutoff_ratio: float,
) -> List[float]:
    """Apply a simple one-pole low-pass filter.

    This is a basic IIR filter for smoothing signals. The cutoff_ratio
    should be between 0 and 1, where lower values mean more filtering.

    Args:
        samples: Input audio samples.
        cutoff_ratio: Filter coefficient (0.0 = full filter, 1.0 = no filter).

    Returns:
        Filtered samples.
    """
    if not samples:
        return samples

    alpha = max(0.0, min(1.0, cutoff_ratio))
    result: List[float] = [samples[0]]
    for i in range(1, len(samples)):
        result.append(alpha * samples[i] + (1.0 - alpha) * result[i - 1])
    return result


def generate_formant(
    frequency: float,
    bandwidth: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> List[float]:
    """Generate a formant (resonance) using a damped sine wave.

    A formant is a resonance in the vocal tract that gives vowel sounds
    their distinctive character. This is approximated with a decaying
    sine wave at the formant frequency.

    Args:
        frequency: Formant center frequency in Hz.
        bandwidth: Formant bandwidth in Hz.
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude.

    Returns:
        Formant signal samples.
    """
    num_samples = int(duration * sample_rate)
    samples: List[float] = []
    two_pi = 2.0 * math.pi
    decay_rate = math.pi * bandwidth  # Exponential decay rate

    for i in range(num_samples):
        t = i / sample_rate
        envelope = math.exp(-decay_rate * t)
        value = amplitude * envelope * math.sin(two_pi * frequency * t)
        samples.append(value)

    return samples


def generate_pitch_contour(
    num_syllables: int,
    base_pitch: float,
    pitch_range: float,
    seed: int = 42,
) -> List[float]:
    """Generate a natural-sounding pitch contour across syllables.

    Creates a pitch trajectory that rises and falls naturally,
    with a general declination trend (like natural speech).

    Args:
        num_syllables: Number of syllables.
        base_pitch: Base pitch in Hz.
        pitch_range: Maximum pitch deviation in Hz.
        seed: Random seed.

    Returns:
        List of pitch values (Hz) for each syllable.
    """
    rng = random.Random(seed)
    pitches: List[float] = []

    for i in range(num_syllables):
        # Natural speech tends to decline in pitch over time
        declination = (1.0 - i / max(num_syllables, 1)) * 0.3

        # Random variation within range
        variation = rng.uniform(-0.5, 0.5) * pitch_range

        # Phrase-final lowering for the last syllable
        if i == num_syllables - 1 and num_syllables > 1:
            final_lower = -pitch_range * 0.3
            pitch = base_pitch + final_lower + variation * 0.3
        else:
            pitch = base_pitch + variation * (0.5 + declination)

        pitches.append(pitch)

    return pitches


def generate_breath_sound(
    duration: float,
    sample_rate: int,
    amplitude: float = 0.15,
    seed: int = 0,
) -> List[float]:
    """Generate a breath-like sound using filtered noise.

    Args:
        duration: Duration in seconds.
        sample_rate: Samples per second.
        amplitude: Peak amplitude.
        seed: Random seed.

    Returns:
        Breath sound samples.
    """
    noise = generate_noise(duration, sample_rate, amplitude, seed)
    # Low-pass filter to make it sound like breath
    filtered = low_pass_filter_simple(noise, 0.05)
    # Apply envelope
    result = apply_adsr_envelope(
        filtered, sample_rate,
        attack=0.08, decay=0.0, sustain_level=0.6, release=0.1,
    )
    return result


def samples_to_duration(samples: List[float], sample_rate: int) -> float:
    """Calculate the duration of a sample list.

    Args:
        samples: Audio samples.
        sample_rate: Samples per second.

    Returns:
        Duration in seconds.
    """
    return len(samples) / sample_rate if sample_rate > 0 else 0.0


def generate_silence(duration: float, sample_rate: int) -> List[float]:
    """Generate silence (zero-valued samples).

    Args:
        duration: Duration in seconds.
        sample_rate: Samples per second.

    Returns:
        List of zero-valued samples.
    """
    return [0.0] * int(duration * sample_rate)


def concatenate_signals(signals: List[List[float]]) -> List[float]:
    """Concatenate multiple signals end-to-end.

    Args:
        signals: List of signal sample lists.

    Returns:
        Concatenated signal.
    """
    result: List[float] = []
    for sig in signals:
        result.extend(sig)
    return result
