"""
VoiceGibber - Voice character profiles and parameters.

Defines preset voice characters with distinct vocal qualities,
each characterized by pitch, speed, formant, and timbre parameters.
"""

from typing import Dict, Optional


class VoiceProfile:
    """A voice character profile defining vocal synthesis parameters.

    Attributes:
        name: Human-readable name of the voice character.
        base_pitch: Fundamental frequency in Hz.
        pitch_range: Maximum pitch deviation in Hz.
        speed: Speech rate multiplier (1.0 = normal).
        formant_shift: Multiplier for formant frequencies.
        breathiness: Amount of breath noise (0.0 to 1.0).
        roughness: Amount of vocal roughness/noise (0.0 to 1.0).
        volume: Base volume level (0.0 to 1.0).
        vibrato_rate: Vibrato speed in Hz (0 = no vibrato).
        vibrato_depth: Vibrato depth in Hz.
    """

    def __init__(
        self,
        name: str,
        base_pitch: float = 150.0,
        pitch_range: float = 40.0,
        speed: float = 1.0,
        formant_shift: float = 1.0,
        breathiness: float = 0.05,
        roughness: float = 0.0,
        volume: float = 0.8,
        vibrato_rate: float = 5.0,
        vibrato_depth: float = 2.0,
    ) -> None:
        self.name = name
        self.base_pitch = base_pitch
        self.pitch_range = pitch_range
        self.speed = speed
        self.formant_shift = formant_shift
        self.breathiness = breathiness
        self.roughness = roughness
        self.volume = volume
        self.vibrato_rate = vibrato_rate
        self.vibrato_depth = vibrato_depth

    def to_dict(self) -> Dict[str, float]:
        """Convert profile to a dictionary.

        Returns:
            Dictionary of parameter name to value.
        """
        return {
            "name": self.name,
            "base_pitch": self.base_pitch,
            "pitch_range": self.pitch_range,
            "speed": self.speed,
            "formant_shift": self.formant_shift,
            "breathiness": self.breathiness,
            "roughness": self.roughness,
            "volume": self.volume,
            "vibrato_rate": self.vibrato_rate,
            "vibrato_depth": self.vibrato_depth,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> "VoiceProfile":
        """Create a VoiceProfile from a dictionary.

        Args:
            data: Dictionary of parameter name to value.

        Returns:
            VoiceProfile instance.
        """
        name = data.pop("name", "custom")
        return cls(name=name, **data)

    def __repr__(self) -> str:
        return (f"VoiceProfile(name={self.name!r}, "
                f"base_pitch={self.base_pitch}, "
                f"pitch_range={self.pitch_range}, "
                f"speed={self.speed})")


# ---------------------------------------------------------------------------
# Preset voice characters
# ---------------------------------------------------------------------------

VOICE_PRESETS: Dict[str, VoiceProfile] = {
    "default": VoiceProfile(
        name="Default",
        base_pitch=150.0,
        pitch_range=40.0,
        speed=1.0,
        formant_shift=1.0,
        breathiness=0.05,
        roughness=0.0,
        volume=0.8,
        vibrato_rate=5.0,
        vibrato_depth=2.0,
    ),
    "child": VoiceProfile(
        name="Child",
        base_pitch=260.0,
        pitch_range=60.0,
        speed=1.2,
        formant_shift=1.3,
        breathiness=0.08,
        roughness=0.0,
        volume=0.7,
        vibrato_rate=5.5,
        vibrato_depth=3.0,
    ),
    "elder": VoiceProfile(
        name="Elder",
        base_pitch=110.0,
        pitch_range=25.0,
        speed=0.8,
        formant_shift=0.85,
        breathiness=0.12,
        roughness=0.08,
        volume=0.7,
        vibrato_rate=4.5,
        vibrato_depth=1.5,
    ),
    "robot": VoiceProfile(
        name="Robot",
        base_pitch=130.0,
        pitch_range=5.0,
        speed=1.0,
        formant_shift=0.7,
        breathiness=0.0,
        roughness=0.0,
        volume=0.85,
        vibrato_rate=0.0,
        vibrato_depth=0.0,
    ),
    "monster": VoiceProfile(
        name="Monster",
        base_pitch=75.0,
        pitch_range=30.0,
        speed=0.7,
        formant_shift=0.6,
        breathiness=0.2,
        roughness=0.35,
        volume=0.9,
        vibrato_rate=3.0,
        vibrato_depth=8.0,
    ),
    "fairy": VoiceProfile(
        name="Fairy",
        base_pitch=400.0,
        pitch_range=80.0,
        speed=1.3,
        formant_shift=1.6,
        breathiness=0.25,
        roughness=0.0,
        volume=0.5,
        vibrato_rate=7.0,
        vibrato_depth=5.0,
    ),
}


def get_voice_profile(name: str) -> Optional[VoiceProfile]:
    """Get a voice profile by name.

    Args:
        name: Voice preset name (case-insensitive).

    Returns:
        VoiceProfile if found, None otherwise.
    """
    return VOICE_PRESETS.get(name.lower())


def list_voice_profiles() -> Dict[str, VoiceProfile]:
    """List all available voice profiles.

    Returns:
        Dictionary mapping name to VoiceProfile.
    """
    return dict(VOICE_PRESETS)


def create_custom_profile(
    name: str,
    base_pitch: float = 150.0,
    pitch_range: float = 40.0,
    speed: float = 1.0,
    formant_shift: float = 1.0,
    breathiness: float = 0.05,
    roughness: float = 0.0,
    volume: float = 0.8,
    vibrato_rate: float = 5.0,
    vibrato_depth: float = 2.0,
) -> VoiceProfile:
    """Create a custom voice profile.

    Args:
        name: Name for the custom profile.
        base_pitch: Fundamental frequency in Hz.
        pitch_range: Maximum pitch deviation in Hz.
        speed: Speech rate multiplier.
        formant_shift: Formant frequency multiplier.
        breathiness: Breath noise amount.
        roughness: Vocal roughness amount.
        volume: Base volume level.
        vibrato_rate: Vibrato speed in Hz.
        vibrato_depth: Vibrato depth in Hz.

    Returns:
        New VoiceProfile instance.
    """
    return VoiceProfile(
        name=name,
        base_pitch=base_pitch,
        pitch_range=pitch_range,
        speed=speed,
        formant_shift=formant_shift,
        breathiness=breathiness,
        roughness=roughness,
        volume=volume,
        vibrato_rate=vibrato_rate,
        vibrato_depth=vibrato_depth,
    )
