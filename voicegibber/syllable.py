"""
VoiceGibber - Syllable generation and text analysis.

Converts analyzed text segments into gibberish syllable descriptors
that the synthesizer can use to generate audio. Each syllable has
properties like vowel type, consonant type, duration, and pitch.
"""

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .languages import (
    analyze_text,
    detect_language,
    get_pause_duration,
    is_punctuation,
    total_syllable_count,
)


# Gibberish vowel inventory - these map to formant configurations
GIBBERISH_VOWELS = [
    "a", "e", "i", "o", "u",       # Standard vowels
    "ae", "ai", "au", "ei", "eu",  # Diphthongs
    "oh", "ah", "ee", "oo", "uh",  # Variants
]

# Gibberish consonant inventory - these map to noise burst configurations
GIBBERISH_CONSONANTS = [
    "b", "d", "g",   # Voiced stops
    "p", "t", "k",   # Voiceless stops
    "m", "n",        # Nasals
    "l", "r",        # Liquids
    "f", "s", "sh",  # Fricatives
    "v", "z",        # Voiced fricatives
    "w", "y",        # Glides
]

# Syllable structure templates (C = consonant, V = vowel)
SYLLABLE_TEMPLATES = [
    "V",       # Just a vowel
    "CV",      # Consonant + vowel (most common)
    "VC",      # Vowel + consonant
    "CVC",     # Consonant + vowel + consonant
    "CV",      # Weight towards CV (most natural)
    "CV",      # Weight towards CV
    "V",       # Also common
]


@dataclass
class GibberishSyllable:
    """A single gibberish syllable descriptor.

    Attributes:
        vowel: Vowel sound identifier.
        consonant_onset: Consonant at the start (empty string if none).
        consonant_coda: Consonant at the end (empty string if none).
        duration: Duration in seconds.
        pitch: Target pitch in Hz.
        stress: Stress level (0.0 to 1.0).
        is_pause: Whether this is a silence/pause.
        pause_duration: Duration of pause in seconds (if is_pause).
    """
    vowel: str = "a"
    consonant_onset: str = ""
    consonant_coda: str = ""
    duration: float = 0.1
    pitch: float = 150.0
    stress: float = 0.5
    is_pause: bool = False
    pause_duration: float = 0.0

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "vowel": self.vowel,
            "consonant_onset": self.consonant_onset,
            "consonant_coda": self.consonant_coda,
            "duration": self.duration,
            "pitch": self.pitch,
            "stress": self.stress,
            "is_pause": self.is_pause,
            "pause_duration": self.pause_duration,
        }


@dataclass
class SyllableSequence:
    """A sequence of gibberish syllables with metadata.

    Attributes:
        syllables: List of GibberishSyllable objects.
        original_text: The original input text.
        language: Detected language code.
        total_duration: Total duration in seconds.
        total_syllables: Number of non-pause syllables.
    """
    syllables: List[GibberishSyllable] = field(default_factory=list)
    original_text: str = ""
    language: str = "en"
    total_duration: float = 0.0
    total_syllables: int = 0

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "original_text": self.original_text,
            "language": self.language,
            "total_duration": self.total_duration,
            "total_syllables": self.total_syllables,
            "syllables": [s.to_dict() for s in self.syllables],
        }


class SyllableGenerator:
    """Generates gibberish syllable sequences from text input.

    Analyzes input text to determine rhythm, syllable count, and prosody,
    then creates matching gibberish syllable descriptors.

    Args:
        seed: Random seed for reproducible output. None for random.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(seed)

    def generate(
        self,
        text: str,
        lang: str = "auto",
        base_pitch: float = 150.0,
        pitch_range: float = 40.0,
        speed: float = 1.0,
    ) -> SyllableSequence:
        """Generate a gibberish syllable sequence from text.

        Args:
            text: Input text to convert to gibberish.
            lang: Language code ('auto', 'zh', 'en', 'ja', 'ko').
            base_pitch: Base pitch in Hz.
            pitch_range: Pitch variation range in Hz.
            speed: Speed multiplier.

        Returns:
            SyllableSequence with generated syllables.
        """
        if lang == "auto":
            lang = detect_language(text)

        segments = analyze_text(text, lang)
        syllable_count = total_syllable_count(segments)

        if syllable_count == 0:
            return SyllableSequence(
                original_text=text,
                language=lang,
                syllables=[],
                total_duration=0.0,
                total_syllables=0,
            )

        # Generate pitch contour
        pitches = self._generate_pitch_contour(
            syllable_count, base_pitch, pitch_range
        )

        # Build syllable sequence from segments
        syllables: List[GibberishSyllable] = []
        pitch_idx = 0
        total_dur = 0.0
        actual_syllable_count = 0

        for segment_text, seg_syllables, stress in segments:
            if not segment_text:
                continue

            # Check if this segment is punctuation
            if len(segment_text) == 1 and is_punctuation(segment_text):
                pause_dur = get_pause_duration(segment_text) / speed
                syllables.append(GibberishSyllable(
                    is_pause=True,
                    pause_duration=pause_dur,
                ))
                total_dur += pause_dur
                continue

            # Check if all characters are punctuation/spaces
            if all(is_punctuation(c) for c in segment_text):
                for c in segment_text:
                    pause_dur = get_pause_duration(c) / speed
                    syllables.append(GibberishSyllable(
                        is_pause=True,
                        pause_duration=pause_dur,
                    ))
                    total_dur += pause_dur
                continue

            # Generate gibberish syllables for this segment
            num_syl = max(1, seg_syllables) if seg_syllables > 0 else 1
            for _ in range(num_syl):
                if pitch_idx < len(pitches):
                    pitch = pitches[pitch_idx]
                else:
                    pitch = base_pitch + self._rng.uniform(
                        -pitch_range * 0.3, pitch_range * 0.3
                    )

                gib_syl = self._create_gibberish_syllable(
                    pitch=pitch,
                    stress=stress,
                    speed=speed,
                )
                syllables.append(gib_syl)
                total_dur += gib_syl.duration
                pitch_idx += 1
                actual_syllable_count += 1

        return SyllableSequence(
            syllables=syllables,
            original_text=text,
            language=lang,
            total_duration=total_dur,
            total_syllables=actual_syllable_count,
        )

    def _create_gibberish_syllable(
        self,
        pitch: float,
        stress: float,
        speed: float,
    ) -> GibberishSyllable:
        """Create a single random gibberish syllable.

        Args:
            pitch: Target pitch in Hz.
            stress: Stress level (0.0 to 1.0).
            speed: Speed multiplier.

        Returns:
            A GibberishSyllable instance.
        """
        # Pick a syllable template
        template = self._rng.choice(SYLLABLE_TEMPLATES)

        # Pick vowel
        vowel = self._rng.choice(GIBBERISH_VOWELS)

        # Pick consonants if needed
        consonant_onset = ""
        consonant_coda = ""
        if "C" in template:
            consonant_onset = self._rng.choice(GIBBERISH_CONSONANTS)
        if template.count("C") > 1:
            consonant_coda = self._rng.choice(GIBBERISH_CONSONANTS)

        # Duration based on stress and speed
        base_duration = 0.08 + stress * 0.06
        duration = base_duration / speed

        # Add slight random variation to duration
        duration *= self._rng.uniform(0.85, 1.15)

        return GibberishSyllable(
            vowel=vowel,
            consonant_onset=consonant_onset,
            consonant_coda=consonant_coda,
            duration=duration,
            pitch=pitch,
            stress=stress,
        )

    def _generate_pitch_contour(
        self,
        num_syllables: int,
        base_pitch: float,
        pitch_range: float,
    ) -> List[float]:
        """Generate a natural pitch contour for the syllable sequence.

        Uses a combination of global declination and local variation
        to create natural-sounding intonation.

        Args:
            num_syllables: Number of syllables.
            base_pitch: Base pitch in Hz.
            pitch_range: Maximum pitch deviation in Hz.

        Returns:
            List of pitch values for each syllable.
        """
        if num_syllables == 0:
            return []

        pitches: List[float] = []

        for i in range(num_syllables):
            # Global declination: pitch gradually decreases
            progress = i / max(num_syllables - 1, 1)
            declination = -pitch_range * 0.2 * progress

            # Local variation
            local_var = self._rng.uniform(-0.5, 0.5) * pitch_range * 0.6

            # Phrase-final lowering
            final_lower = 0.0
            if i == num_syllables - 1 and num_syllables > 1:
                final_lower = -pitch_range * 0.25

            pitch = base_pitch + declination + local_var + final_lower
            pitches.append(pitch)

        return pitches


def generate_syllable_sequence(
    text: str,
    lang: str = "auto",
    base_pitch: float = 150.0,
    pitch_range: float = 40.0,
    speed: float = 1.0,
    seed: Optional[int] = None,
) -> SyllableSequence:
    """Convenience function to generate a gibberish syllable sequence.

    Args:
        text: Input text.
        lang: Language code.
        base_pitch: Base pitch in Hz.
        pitch_range: Pitch variation range in Hz.
        speed: Speed multiplier.
        seed: Random seed.

    Returns:
        SyllableSequence with generated syllables.
    """
    gen = SyllableGenerator(seed=seed)
    return gen.generate(
        text=text,
        lang=lang,
        base_pitch=base_pitch,
        pitch_range=pitch_range,
        speed=speed,
    )
