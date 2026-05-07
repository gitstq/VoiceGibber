"""
VoiceGibber - A lightweight game character gibberish/mumble voice synthesis engine.

Generates realistic-sounding gibberish speech from text input for use as
NPC dialogue sound effects in indie games, RPGs, and visual novels.

This package uses only the Python standard library - zero external dependencies.
"""

__version__ = "1.0.0"
__author__ = "VoiceGibber"

from .emotions import (
    EmotionModifier,
    create_custom_emotion,
    get_emotion_modifier,
    list_emotion_modifiers,
)
from .exporter import (
    batch_export_json,
    batch_export_wav,
    export_json,
    export_wav,
    read_wav_info,
    read_wav_samples,
)
from .languages import (
    analyze_text,
    detect_language,
    estimate_syllables_en,
    estimate_syllables_ja,
    estimate_syllables_ko,
    estimate_syllables_zh,
    split_sentences,
    total_syllable_count,
)
from .syllable import (
    GibberishSyllable,
    SyllableGenerator,
    SyllableSequence,
    generate_syllable_sequence,
)
from .synthesizer import Synthesizer, synthesize
from .voice import (
    VoiceProfile,
    create_custom_profile,
    get_voice_profile,
    list_voice_profiles,
)

__all__ = [
    # Version
    "__version__",
    # Synthesizer
    "Synthesizer",
    "synthesize",
    # Voice
    "VoiceProfile",
    "get_voice_profile",
    "list_voice_profiles",
    "create_custom_profile",
    # Emotions
    "EmotionModifier",
    "get_emotion_modifier",
    "list_emotion_modifiers",
    "create_custom_emotion",
    # Syllable
    "GibberishSyllable",
    "SyllableSequence",
    "SyllableGenerator",
    "generate_syllable_sequence",
    # Languages
    "detect_language",
    "analyze_text",
    "split_sentences",
    "total_syllable_count",
    "estimate_syllables_en",
    "estimate_syllables_zh",
    "estimate_syllables_ja",
    "estimate_syllables_ko",
    # Exporter
    "export_wav",
    "export_json",
    "batch_export_wav",
    "batch_export_json",
    "read_wav_info",
    "read_wav_samples",
]
