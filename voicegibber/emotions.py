"""
VoiceGibber - Emotional tone modifiers.

Defines emotion presets that modify voice parameters to convey
different emotional states in synthesized gibberish speech.
"""

from typing import Dict, Optional

from .voice import VoiceProfile


class EmotionModifier:
    """An emotion modifier that adjusts voice parameters.

    Attributes:
        name: Human-readable name of the emotion.
        pitch_shift: Additive pitch shift in Hz.
        speed_shift: Multiplicative speed modifier.
        volume_shift: Multiplicative volume modifier.
        pitch_variation: Multiplicative modifier for pitch_range.
        roughness_add: Additive roughness value.
        breathiness_add: Additive breathiness value.
        vibrato_depth_add: Additive vibrato depth.
    """

    def __init__(
        self,
        name: str,
        pitch_shift: float = 0.0,
        speed_shift: float = 1.0,
        volume_shift: float = 1.0,
        pitch_variation: float = 1.0,
        roughness_add: float = 0.0,
        breathiness_add: float = 0.0,
        vibrato_depth_add: float = 0.0,
    ) -> None:
        self.name = name
        self.pitch_shift = pitch_shift
        self.speed_shift = speed_shift
        self.volume_shift = volume_shift
        self.pitch_variation = pitch_variation
        self.roughness_add = roughness_add
        self.breathiness_add = breathiness_add
        self.vibrato_depth_add = vibrato_depth_add

    def apply(self, profile: VoiceProfile) -> VoiceProfile:
        """Apply this emotion modifier to a voice profile.

        Creates a new VoiceProfile with modified parameters.

        Args:
            profile: Original voice profile.

        Returns:
            New VoiceProfile with emotion applied.
        """
        return VoiceProfile(
            name=f"{profile.name} ({self.name})",
            base_pitch=profile.base_pitch + self.pitch_shift,
            pitch_range=profile.pitch_range * self.pitch_variation,
            speed=profile.speed * self.speed_shift,
            formant_shift=profile.formant_shift,
            breathiness=max(0.0, min(1.0, profile.breathiness + self.breathiness_add)),
            roughness=max(0.0, min(1.0, profile.roughness + self.roughness_add)),
            volume=max(0.0, min(1.0, profile.volume * self.volume_shift)),
            vibrato_rate=profile.vibrato_rate,
            vibrato_depth=max(0.0, profile.vibrato_depth + self.vibrato_depth_add),
        )

    def to_dict(self) -> Dict[str, float]:
        """Convert modifier to a dictionary.

        Returns:
            Dictionary of parameter name to value.
        """
        return {
            "name": self.name,
            "pitch_shift": self.pitch_shift,
            "speed_shift": self.speed_shift,
            "volume_shift": self.volume_shift,
            "pitch_variation": self.pitch_variation,
            "roughness_add": self.roughness_add,
            "breathiness_add": self.breathiness_add,
            "vibrato_depth_add": self.vibrato_depth_add,
        }

    def __repr__(self) -> str:
        return (f"EmotionModifier(name={self.name!r}, "
                f"pitch_shift={self.pitch_shift}, "
                f"speed_shift={self.speed_shift})")


# ---------------------------------------------------------------------------
# Preset emotion modifiers
# ---------------------------------------------------------------------------

EMOTION_PRESETS: Dict[str, EmotionModifier] = {
    "neutral": EmotionModifier(
        name="Neutral",
        pitch_shift=0.0,
        speed_shift=1.0,
        volume_shift=1.0,
        pitch_variation=1.0,
        roughness_add=0.0,
        breathiness_add=0.0,
    ),
    "happy": EmotionModifier(
        name="Happy",
        pitch_shift=20.0,
        speed_shift=1.15,
        volume_shift=1.1,
        pitch_variation=1.4,
        roughness_add=0.0,
        breathiness_add=0.02,
        vibrato_depth_add=1.0,
    ),
    "sad": EmotionModifier(
        name="Sad",
        pitch_shift=-25.0,
        speed_shift=0.85,
        volume_shift=0.8,
        pitch_variation=0.6,
        roughness_add=0.05,
        breathiness_add=0.1,
        vibrato_depth_add=-0.5,
    ),
    "angry": EmotionModifier(
        name="Angry",
        pitch_shift=15.0,
        speed_shift=1.1,
        volume_shift=1.3,
        pitch_variation=1.5,
        roughness_add=0.2,
        breathiness_add=0.05,
        vibrato_depth_add=2.0,
    ),
    "surprised": EmotionModifier(
        name="Surprised",
        pitch_shift=35.0,
        speed_shift=1.2,
        volume_shift=1.2,
        pitch_variation=1.8,
        roughness_add=0.0,
        breathiness_add=0.08,
        vibrato_depth_add=3.0,
    ),
    "whisper": EmotionModifier(
        name="Whisper",
        pitch_shift=-10.0,
        speed_shift=0.9,
        volume_shift=0.35,
        pitch_variation=0.7,
        roughness_add=0.0,
        breathiness_add=0.3,
        vibrato_depth_add=-1.5,
    ),
}


def get_emotion_modifier(name: str) -> Optional[EmotionModifier]:
    """Get an emotion modifier by name.

    Args:
        name: Emotion preset name (case-insensitive).

    Returns:
        EmotionModifier if found, None otherwise.
    """
    return EMOTION_PRESETS.get(name.lower())


def list_emotion_modifiers() -> Dict[str, EmotionModifier]:
    """List all available emotion modifiers.

    Returns:
        Dictionary mapping name to EmotionModifier.
    """
    return dict(EMOTION_PRESETS)


def create_custom_emotion(
    name: str,
    pitch_shift: float = 0.0,
    speed_shift: float = 1.0,
    volume_shift: float = 1.0,
    pitch_variation: float = 1.0,
    roughness_add: float = 0.0,
    breathiness_add: float = 0.0,
    vibrato_depth_add: float = 0.0,
) -> EmotionModifier:
    """Create a custom emotion modifier.

    Args:
        name: Name for the custom emotion.
        pitch_shift: Additive pitch shift in Hz.
        speed_shift: Multiplicative speed modifier.
        volume_shift: Multiplicative volume modifier.
        pitch_variation: Multiplicative pitch range modifier.
        roughness_add: Additive roughness.
        breathiness_add: Additive breathiness.
        vibrato_depth_add: Additive vibrato depth.

    Returns:
        New EmotionModifier instance.
    """
    return EmotionModifier(
        name=name,
        pitch_shift=pitch_shift,
        speed_shift=speed_shift,
        volume_shift=volume_shift,
        pitch_variation=pitch_variation,
        roughness_add=roughness_add,
        breathiness_add=breathiness_add,
        vibrato_depth_add=vibrato_depth_add,
    )
