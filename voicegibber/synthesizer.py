"""
VoiceGibber - Core audio synthesis engine.

Generates gibberish speech audio from syllable descriptors using
formant synthesis, noise bursts, and various vocal effects.
All synthesis is performed from scratch using mathematical functions.
"""

import math
import random
from typing import Dict, List, Optional, Tuple

from .syllable import GibberishSyllable, SyllableSequence, SyllableGenerator
from .voice import VoiceProfile
from .emotions import EmotionModifier
from .utils import (
    apply_adsr_envelope,
    apply_fade_in,
    apply_fade_out,
    clamp_samples,
    concatenate_signals,
    float_to_int16,
    generate_breath_sound,
    generate_noise,
    generate_sine_wave,
    generate_silence,
    int16_to_bytes,
    low_pass_filter_simple,
    mix_signals,
    normalize,
    samples_to_duration,
)


# ---------------------------------------------------------------------------
# Formant frequency tables (Hz) for different vowel sounds
# Each vowel has F1 (first formant) and F2 (second formant)
# These approximate the vocal tract resonances for each vowel
# ---------------------------------------------------------------------------

VOWEL_FORMANTS: Dict[str, Tuple[float, float]] = {
    # Standard vowels - (F1, F2)
    "a":  (800, 1150),
    "e":  (400, 1600),
    "i":  (270, 2290),
    "o":  (450,  800),
    "u":  (325,  700),
    # Diphthongs - start formants
    "ae": (750, 1600),
    "ai": (600, 1800),
    "au": (700, 1100),
    "ei": (450, 2000),
    "eu": (350, 1800),
    # Variants
    "oh": (500,  900),
    "ah": (850, 1200),
    "ee": (270, 2400),
    "oo": (300,  750),
    "uh": (350,  900),
}

# Consonant types and their synthesis parameters
# type -> (noise_duration_factor, filter_cutoff_ratio, amplitude_factor)
CONSONANT_PARAMS: Dict[str, Tuple[float, float, float]] = {
    # Voiced stops - short noise burst, moderate filtering
    "b": (0.04, 0.15, 0.7),
    "d": (0.035, 0.18, 0.7),
    "g": (0.045, 0.12, 0.65),
    # Voiceless stops - sharper noise burst
    "p": (0.05, 0.1, 0.8),
    "t": (0.04, 0.14, 0.8),
    "k": (0.05, 0.08, 0.75),
    # Nasals - low frequency, longer
    "m": (0.06, 0.08, 0.5),
    "n": (0.055, 0.1, 0.5),
    # Liquids
    "l": (0.04, 0.12, 0.4),
    "r": (0.035, 0.1, 0.45),
    # Fricatives - longer noise, more filtering
    "f": (0.06, 0.06, 0.6),
    "s": (0.07, 0.04, 0.55),
    "sh": (0.08, 0.05, 0.5),
    # Voiced fricatives
    "v": (0.06, 0.07, 0.5),
    "z": (0.07, 0.05, 0.45),
    # Glides - short transitions
    "w": (0.04, 0.09, 0.35),
    "y": (0.03, 0.11, 0.35),
}


class Synthesizer:
    """Core gibberish voice synthesis engine.

    Converts syllable sequences into audio waveforms using formant
    synthesis, noise generation, and vocal effects.

    Args:
        sample_rate: Audio sample rate in Hz.
        seed: Random seed for reproducible output.
    """

    def __init__(self, sample_rate: int = 22050, seed: Optional[int] = None) -> None:
        self.sample_rate = sample_rate
        self._rng = random.Random(seed)

    def synthesize(
        self,
        text: str,
        voice: VoiceProfile,
        emotion: Optional[EmotionModifier] = None,
        lang: str = "auto",
        seed: Optional[int] = None,
    ) -> Tuple[List[float], SyllableSequence]:
        """Synthesize gibberish audio from text.

        Args:
            text: Input text to convert to gibberish speech.
            voice: Voice character profile.
            emotion: Optional emotion modifier.
            lang: Language code ('auto', 'zh', 'en', 'ja', 'ko').
            seed: Random seed for syllable generation.

        Returns:
            Tuple of (audio_samples, syllable_sequence).
        """
        # Apply emotion to voice if provided
        effective_voice = voice
        if emotion is not None:
            effective_voice = emotion.apply(voice)

        # Reset internal RNG for reproducibility when seed is provided
        if seed is not None:
            self._rng = random.Random(seed)

        # Generate syllable sequence
        gen = SyllableGenerator(seed=seed)
        seq = gen.generate(
            text=text,
            lang=lang,
            base_pitch=effective_voice.base_pitch,
            pitch_range=effective_voice.pitch_range,
            speed=effective_voice.speed,
        )

        # Synthesize audio from syllable sequence
        audio = self._synthesize_sequence(seq, effective_voice)

        return audio, seq

    def synthesize_sequence(
        self,
        seq: SyllableSequence,
        voice: VoiceProfile,
    ) -> List[float]:
        """Synthesize audio from a pre-built syllable sequence.

        Args:
            seq: SyllableSequence to synthesize.
            voice: Voice profile to use.

        Returns:
            List of float audio samples.
        """
        return self._synthesize_sequence(seq, voice)

    def _synthesize_sequence(
        self,
        seq: SyllableSequence,
        voice: VoiceProfile,
    ) -> List[float]:
        """Synthesize audio from a syllable sequence.

        Args:
            seq: SyllableSequence to synthesize.
            voice: Voice profile to use.

        Returns:
            List of float audio samples.
        """
        audio_segments: List[List[float]] = []
        prev_pitch = voice.base_pitch

        for i, syl in enumerate(seq.syllables):
            if syl.is_pause:
                # Insert silence for pauses
                pause = generate_silence(syl.pause_duration, self.sample_rate)
                audio_segments.append(pause)

                # Add breath sound between phrases (longer pauses)
                if syl.pause_duration > 0.2:
                    breath = generate_breath_sound(
                        duration=min(0.12, syl.pause_duration * 0.3),
                        sample_rate=self.sample_rate,
                        amplitude=voice.breathiness * 0.5,
                        seed=self._rng.randint(0, 99999),
                    )
                    audio_segments.append(breath)
                    pause_silence = generate_silence(
                        syl.pause_duration * 0.7,
                        self.sample_rate,
                    )
                    audio_segments.append(pause_silence)
                continue

            # Synthesize the syllable
            syl_audio = self._synthesize_syllable(syl, voice, prev_pitch)
            audio_segments.append(syl_audio)
            prev_pitch = syl.pitch

        # Concatenate all segments
        audio = concatenate_signals(audio_segments)

        # Apply global fade in/out to prevent clicks
        audio = apply_fade_in(audio, 0.01, self.sample_rate)
        audio = apply_fade_out(audio, 0.02, self.sample_rate)

        # Normalize volume
        audio = normalize(audio, target_peak=voice.volume)

        return audio

    def _synthesize_syllable(
        self,
        syl: GibberishSyllable,
        voice: VoiceProfile,
        prev_pitch: float,
    ) -> List[float]:
        """Synthesize a single gibberish syllable.

        A syllable consists of:
        1. Optional consonant onset (noise burst)
        2. Vowel (formant synthesis with pitch)
        3. Optional consonant coda (noise burst)
        4. ADSR envelope shaping
        5. Vibrato and effects

        Args:
            syl: GibberishSyllable descriptor.
            voice: Voice profile.
            prev_pitch: Pitch of previous syllable for transition.

        Returns:
            List of float audio samples.
        """
        components: List[List[float]] = []
        weights: List[float] = []

        # Calculate timing
        total_duration = syl.duration
        onset_dur = 0.0
        vowel_dur = total_duration
        coda_dur = 0.0

        if syl.consonant_onset:
            onset_dur = total_duration * 0.2
            vowel_dur = total_duration * 0.7
        if syl.consonant_coda:
            if syl.consonant_onset:
                vowel_dur = total_duration * 0.55
                coda_dur = total_duration * 0.25
            else:
                vowel_dur = total_duration * 0.75
                coda_dur = total_duration * 0.25

        # 1. Generate consonant onset
        if syl.consonant_onset and onset_dur > 0:
            onset_audio = self._synthesize_consonant(
                syl.consonant_onset, onset_dur, syl.pitch, voice
            )
            components.append(onset_audio)
            weights.append(0.6)

        # 2. Generate vowel with formants
        if vowel_dur > 0:
            vowel_audio = self._synthesize_vowel(
                syl.vowel, vowel_dur, syl.pitch, voice, prev_pitch
            )
            components.append(vowel_audio)
            weights.append(1.0)

        # 3. Generate consonant coda
        if syl.consonant_coda and coda_dur > 0:
            coda_audio = self._synthesize_consonant(
                syl.consonant_coda, coda_dur, syl.pitch, voice
            )
            components.append(coda_audio)
            weights.append(0.5)

        if not components:
            return generate_silence(total_duration, self.sample_rate)

        # Mix components
        audio = mix_signals(components, weights)

        # 4. Apply ADSR envelope
        attack = 0.01 + syl.stress * 0.01
        release = 0.015 + (1.0 - syl.stress) * 0.02
        audio = apply_adsr_envelope(
            audio, self.sample_rate,
            attack=attack,
            decay=0.01,
            sustain_level=0.7 + syl.stress * 0.2,
            release=release,
        )

        # 5. Add vibrato
        if voice.vibrato_rate > 0 and voice.vibrato_depth > 0:
            audio = self._apply_vibrato(audio, voice.vibrato_rate, voice.vibrato_depth)

        # 6. Add breathiness
        if voice.breathiness > 0:
            breath = generate_noise(
                len(audio) / self.sample_rate,
                self.sample_rate,
                amplitude=voice.breathiness * 0.3,
                seed=self._rng.randint(0, 99999),
            )
            breath = low_pass_filter_simple(breath, 0.08)
            audio = [a + b for a, b in zip(audio, breath)]

        # 7. Add roughness
        if voice.roughness > 0:
            rough = generate_noise(
                len(audio) / self.sample_rate,
                self.sample_rate,
                amplitude=voice.roughness * 0.15,
                seed=self._rng.randint(0, 99999),
            )
            rough = low_pass_filter_simple(rough, 0.15)
            audio = [a + r for a, r in zip(audio, rough)]

        # Pad or trim to exact duration
        target_samples = int(total_duration * self.sample_rate)
        if len(audio) < target_samples:
            audio.extend([0.0] * (target_samples - len(audio)))
        elif len(audio) > target_samples:
            audio = audio[:target_samples]

        return audio

    def _synthesize_vowel(
        self,
        vowel: str,
        duration: float,
        pitch: float,
        voice: VoiceProfile,
        prev_pitch: float,
    ) -> List[float]:
        """Synthesize a vowel sound using formant synthesis.

        Creates a vowel by combining sine waves at the fundamental
        frequency and its harmonics, shaped by formant resonances.

        Args:
            vowel: Vowel identifier.
            duration: Duration in seconds.
            pitch: Fundamental frequency in Hz.
            voice: Voice profile.
            prev_pitch: Previous pitch for smooth transition.

        Returns:
            List of float audio samples.
        """
        # Get formant frequencies for this vowel
        formants = VOWEL_FORMANTS.get(vowel, VOWEL_FORMANTS["a"])
        f1, f2 = formants

        # Apply formant shift from voice profile
        f1 *= voice.formant_shift
        f2 *= voice.formant_shift

        num_samples = int(duration * self.sample_rate)
        samples: List[float] = [0.0] * num_samples

        # Generate harmonics with formant weighting
        # Use up to 12 harmonics for richness
        num_harmonics = min(12, max(3, int(self.sample_rate / (2 * pitch))))

        for h in range(1, num_harmonics + 1):
            harmonic_freq = pitch * h

            # Calculate formant amplitudes for this harmonic
            # Each formant boosts harmonics near its center frequency
            f1_amplitude = self._formant_amplitude(harmonic_freq, f1, 80.0)
            f2_amplitude = self._formant_amplitude(harmonic_freq, f2, 100.0)

            # Combined amplitude with spectral tilt (higher harmonics are quieter)
            spectral_tilt = 1.0 / (1.0 + 0.5 * (h - 1))
            amplitude = (f1_amplitude * 0.6 + f2_amplitude * 0.4) * spectral_tilt

            if amplitude < 0.01:
                continue

            # Generate the harmonic with pitch transition
            for i in range(num_samples):
                t = i / self.sample_rate
                progress = i / max(num_samples - 1, 1)

                # Smooth pitch transition from previous syllable
                current_pitch = prev_pitch + (pitch - prev_pitch) * min(1.0, progress * 3.0)

                # Add slight pitch variation for naturalness
                pitch_var = math.sin(2 * math.pi * 0.5 * t) * 2.0
                actual_freq = current_pitch * h + pitch_var * h * 0.1

                phase = 2.0 * math.pi * actual_freq * t
                samples[i] += amplitude * math.sin(phase)

        # Normalize the vowel
        peak = max(abs(s) for s in samples) if samples else 0.0
        if peak > 0:
            scale = 0.8 / peak
            samples = [s * scale for s in samples]

        return samples

    def _formant_amplitude(
        self,
        frequency: float,
        formant_freq: float,
        bandwidth: float,
    ) -> float:
        """Calculate the amplitude boost from a formant resonance.

        Uses a simplified Lorentzian (resonance) curve.

        Args:
            frequency: The harmonic frequency.
            formant_freq: Formant center frequency.
            bandwidth: Formant bandwidth.

        Returns:
            Amplitude factor (0.0 to 1.0).
        """
        diff = frequency - formant_freq
        half_bw = bandwidth / 2.0
        return 1.0 / (1.0 + (diff / half_bw) ** 2)

    def _synthesize_consonant(
        self,
        consonant: str,
        duration: float,
        pitch: float,
        voice: VoiceProfile,
    ) -> List[float]:
        """Synthesize a consonant-like sound.

        Uses filtered noise bursts to approximate consonant sounds.
        Voiced consonants also include a low-frequency periodic component.

        Args:
            consonant: Consonant identifier.
            duration: Duration in seconds.
            pitch: Fundamental frequency (for voiced consonants).
            voice: Voice profile.

        Returns:
            List of float audio samples.
        """
        params = CONSONANT_PARAMS.get(consonant, (0.04, 0.1, 0.5))
        noise_factor, filter_cutoff, amp_factor = params

        actual_duration = duration * noise_factor / 0.04
        actual_duration = min(actual_duration, duration)

        # Generate noise burst
        noise = generate_noise(
            actual_duration,
            self.sample_rate,
            amplitude=amp_factor * 0.8,
            seed=self._rng.randint(0, 99999),
        )

        # Apply low-pass filter for consonant character
        filtered = low_pass_filter_simple(noise, filter_cutoff)

        # For voiced consonants, add a low-frequency component
        voiced_consonants = {"b", "d", "g", "m", "n", "l", "r", "v", "z"}
        if consonant in voiced_consonants:
            voiced = generate_sine_wave(
                pitch * 0.5,  # Lower than vowel
                actual_duration,
                self.sample_rate,
                amplitude=amp_factor * 0.3,
            )
            voiced = apply_adsr_envelope(
                voiced, self.sample_rate,
                attack=0.005, decay=0.01,
                sustain_level=0.4, release=0.01,
            )
            # Mix noise and voiced components
            combined = [n + v for n, v in zip(filtered, voiced)]
            filtered = combined

        # Apply envelope
        filtered = apply_adsr_envelope(
            filtered, self.sample_rate,
            attack=0.003, decay=0.005,
            sustain_level=0.3, release=0.008,
        )

        # Pad to full duration with silence
        target_samples = int(duration * self.sample_rate)
        if len(filtered) < target_samples:
            filtered.extend([0.0] * (target_samples - len(filtered)))

        return filtered

    def _apply_vibrato(
        self,
        samples: List[float],
        rate: float,
        depth: float,
    ) -> List[float]:
        """Apply vibrato to audio samples using frequency modulation.

        Vibrato is a periodic variation in pitch achieved by
        time-varying delay (simplified here as amplitude modulation
        of higher harmonics).

        Args:
            samples: Input audio samples.
            rate: Vibrato rate in Hz.
            depth: Vibrato depth (amplitude modulation amount).

        Returns:
            Samples with vibrato applied.
        """
        result = list(samples)
        num_samples = len(result)
        for i in range(num_samples):
            t = i / self.sample_rate
            # Subtle amplitude modulation to simulate vibrato
            mod = 1.0 + depth * 0.02 * math.sin(2 * math.pi * rate * t)
            result[i] *= mod
        return result


def synthesize(
    text: str,
    voice: VoiceProfile,
    emotion: Optional[EmotionModifier] = None,
    lang: str = "auto",
    sample_rate: int = 22050,
    seed: Optional[int] = None,
) -> Tuple[List[float], SyllableSequence]:
    """Convenience function to synthesize gibberish speech.

    Args:
        text: Input text.
        voice: Voice profile.
        emotion: Optional emotion modifier.
        lang: Language code.
        sample_rate: Audio sample rate.
        seed: Random seed.

    Returns:
        Tuple of (audio_samples, syllable_sequence).
    """
    synth = Synthesizer(sample_rate=sample_rate, seed=seed)
    return synth.synthesize(
        text=text,
        voice=voice,
        emotion=emotion,
        lang=lang,
        seed=seed,
    )
