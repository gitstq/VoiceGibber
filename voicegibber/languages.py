"""
VoiceGibber - Multi-language text analysis module.

Supports syllable estimation and text analysis for Chinese (zh),
English (en), Japanese (ja), and Korean (ko).
"""

import re
import unicodedata
from typing import List, Tuple


# Common English vowel patterns
_ENGLISH_VOWELS = set("aeiouAEIOU")

# Common English syllable patterns (simplified)
_ENGLISH_CONSONANT_CLUSTERS = {
    "bl", "br", "ch", "cl", "cr", "dr", "fl", "fr", "gl", "gr",
    "pl", "pr", "sc", "sh", "sk", "sl", "sm", "sn", "sp", "st",
    "sw", "th", "tr", "tw", "wh", "wr", "sch", "scr", "shr", "sph",
    "spl", "spr", "squ", "str", "thr",
}

_ENGLISH_FINAL_CLUSTERS = {
    "ct", "ft", "lt", "nt", "pt", "sk", "sp", "st", "nd", "nk",
    "mp", "ng", "ch", "sh", "th", "ck", "rt", "rn", "rm", "rs",
    "ts", "ds", "ls", "ns", "ms",
}

# Japanese hiragana/katakana ranges
_JP_HIRAGANA_RANGE = (0x3040, 0x309F)
_JP_KATAKANA_RANGE = (0x30A0, 0x30FF)

# Korean Hangul syllable range
_KO_HANGUL_RANGE = (0xAC00, 0xD7AF)
_KO_JAMO_RANGE = (0x1100, 0x11FF)

# Chinese CJK Unified Ideographs range
_ZH_CJK_RANGE = (0x4E00, 0x9FFF)
_ZH_CJK_EXT_A = (0x3400, 0x4DBF)

# Chinese pinyin syllable patterns (common finals)
_ZH_PINYIN_FINALS = [
    "a", "o", "e", "ai", "ei", "ao", "ou", "an", "en", "ang", "eng",
    "ong", "ia", "ie", "iao", "iu", "ian", "in", "iang", "ing", "iong",
    "ua", "uo", "uai", "ui", "uan", "un", "uang", "ue", "ve",
]


def detect_language(text: str) -> str:
    """Detect the dominant language of the input text.

    Args:
        text: Input text string.

    Returns:
        Language code: 'zh', 'en', 'ja', 'ko', or 'unknown'.
    """
    if not text:
        return "unknown"

    counts = {"zh": 0, "en": 0, "ja": 0, "ko": 0}

    for char in text:
        cp = ord(char)
        if _ZH_CJK_RANGE[0] <= cp <= _ZH_CJK_RANGE[1]:
            counts["zh"] += 1
        elif _ZH_CJK_EXT_A[0] <= cp <= _ZH_CJK_EXT_A[1]:
            counts["zh"] += 1
        elif _JP_HIRAGANA_RANGE[0] <= cp <= _JP_HIRAGANA_RANGE[1]:
            counts["ja"] += 1
        elif _JP_KATAKANA_RANGE[0] <= cp <= _JP_KATAKANA_RANGE[1]:
            counts["ja"] += 1
        elif _KO_HANGUL_RANGE[0] <= cp <= _KO_HANGUL_RANGE[1]:
            counts["ko"] += 1
        elif _KO_JAMO_RANGE[0] <= cp <= _KO_JAMO_RANGE[1]:
            counts["ko"] += 1
        elif char.isalpha():
            counts["en"] += 1

    # Japanese also uses CJK characters, so check for hiragana/katakana
    if counts["ja"] > 0:
        return "ja"

    total_cjk = counts["zh"]
    if total_cjk > 0 and counts["en"] == 0:
        return "zh"
    if total_cjk > counts["en"]:
        return "zh"

    if counts["ko"] > 0 and counts["ko"] >= counts["en"]:
        return "ko"

    if counts["en"] > 0:
        return "en"

    return "unknown"


def is_cjk_char(char: str) -> bool:
    """Check if a character is a CJK ideograph.

    Args:
        char: Single character.

    Returns:
        True if the character is CJK.
    """
    cp = ord(char)
    return (_ZH_CJK_RANGE[0] <= cp <= _ZH_CJK_RANGE[1] or
            _ZH_CJK_EXT_A[0] <= cp <= _ZH_CJK_EXT_A[1])


def is_punctuation(char: str) -> bool:
    """Check if a character is punctuation or whitespace.

    Args:
        char: Single character.

    Returns:
        True if punctuation or whitespace.
    """
    if char.isspace():
        return True
    cat = unicodedata.category(char)
    return cat.startswith("P") or cat.startswith("S")


def split_sentences(text: str) -> List[str]:
    """Split text into sentences based on punctuation.

    Args:
        text: Input text.

    Returns:
        List of sentence strings.
    """
    # Split on common sentence-ending punctuation
    pattern = r'(?<=[.!?。！？\n])\s*'
    sentences = re.split(pattern, text.strip())
    return [s.strip() for s in sentences if s.strip()]


def estimate_syllables_en(word: str) -> int:
    """Estimate the number of syllables in an English word.

    Uses vowel counting with adjustments for common patterns.

    Args:
        word: An English word (lowercase recommended).

    Returns:
        Estimated syllable count.
    """
    word = word.lower().strip()
    if not word:
        return 0

    # Remove non-alphabetic characters
    word = re.sub(r'[^a-z]', '', word)
    if not word:
        return 0

    count = 0
    prev_vowel = False

    for i, char in enumerate(word):
        is_vowel = char in _ENGLISH_VOWELS

        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel

    # Adjustments for silent e
    if word.endswith("e") and not word.endswith("le") and count > 1:
        count -= 1

    # Adjustments for common patterns
    if word.endswith("le") and len(word) > 2 and word[-3] not in _ENGLISH_VOWELS:
        count += 1

    # Ensure at least 1 syllable
    return max(1, count)


def estimate_syllables_zh(text: str) -> int:
    """Estimate the number of syllables in Chinese text.

    In Chinese, each character typically corresponds to one syllable.

    Args:
        text: Chinese text.

    Returns:
        Estimated syllable count (number of CJK characters).
    """
    count = 0
    for char in text:
        if is_cjk_char(char):
            count += 1
    return max(1, count) if count > 0 else 0


def estimate_syllables_ja(text: str) -> int:
    """Estimate the number of syllables (morae) in Japanese text.

    Each hiragana/katakana character is one mora. CJK characters
    are counted as one mora each.

    Args:
        text: Japanese text.

    Returns:
        Estimated mora count.
    """
    count = 0
    for char in text:
        cp = ord(char)
        if (_JP_HIRAGANA_RANGE[0] <= cp <= _JP_HIRAGANA_RANGE[1] or
                _JP_KATAKANA_RANGE[0] <= cp <= _JP_KATAKANA_RANGE[1] or
                is_cjk_char(char)):
            # Small kana (ya, yu, yo, tsu, etc.) modify the previous mora
            # but we still count them for simplicity
            count += 1
    return max(1, count) if count > 0 else 0


def estimate_syllables_ko(text: str) -> int:
    """Estimate the number of syllables in Korean text.

    Each Hangul syllable block corresponds to one syllable.

    Args:
        text: Korean text.

    Returns:
        Estimated syllable count.
    """
    count = 0
    for char in text:
        cp = ord(char)
        if _KO_HANGUL_RANGE[0] <= cp <= _KO_HANGUL_RANGE[1]:
            count += 1
    return max(1, count) if count > 0 else 0


def analyze_text(
    text: str,
    lang: str = "auto",
) -> List[Tuple[str, int, float]]:
    """Analyze text and return a list of (segment, syllable_count, stress) tuples.

    Segments are chunks of text separated by punctuation or spaces.
    Stress values range from 0.0 (unstressed) to 1.0 (stressed).

    Args:
        text: Input text to analyze.
        lang: Language code ('auto', 'zh', 'en', 'ja', 'ko').

    Returns:
        List of (segment_text, syllable_count, stress_level) tuples.
    """
    if lang == "auto":
        lang = detect_language(text)

    if lang == "zh":
        return _analyze_zh(text)
    elif lang == "ja":
        return _analyze_ja(text)
    elif lang == "ko":
        return _analyze_ko(text)
    else:
        return _analyze_en(text)


def _analyze_en(text: str) -> List[Tuple[str, int, float]]:
    """Analyze English text into segments with syllable counts and stress."""
    results: List[Tuple[str, int, float]] = []

    # Split into words, keeping punctuation as separate entries
    tokens = re.findall(r"[a-zA-Z']+|[.,!?;:\-\s]+", text)

    for token in tokens:
        token = token.strip()
        if not token:
            continue

        # Check if it's punctuation/space
        if re.match(r'^[.,!?;:\-\s]+$', token):
            results.append((token, 0, 0.0))
            continue

        syllables = estimate_syllables_en(token)

        # Simple stress estimation: first syllable stressed in multi-syllable words
        if syllables == 1:
            stress = 0.6
        elif syllables == 2:
            stress = 0.8
        else:
            stress = 0.9

        results.append((token, syllables, stress))

    return results


def _analyze_zh(text: str) -> List[Tuple[str, int, float]]:
    """Analyze Chinese text into segments with syllable counts and stress."""
    results: List[Tuple[str, int, float]] = []

    # Split by punctuation, keeping CJK characters as individual syllables
    current_segment = ""
    for char in text:
        if is_cjk_char(char):
            if current_segment:
                # Process accumulated non-CJK segment
                if current_segment.strip():
                    results.append((current_segment.strip(), 0, 0.0))
                current_segment = ""
            results.append((char, 1, 0.6))
        elif is_punctuation(char):
            if current_segment.strip():
                results.append((current_segment.strip(), 0, 0.0))
                current_segment = ""
            results.append((char, 0, 0.0))
        else:
            current_segment += char

    if current_segment.strip():
        results.append((current_segment.strip(), 0, 0.0))

    return results


def _analyze_ja(text: str) -> List[Tuple[str, int, float]]:
    """Analyze Japanese text into segments with mora counts and stress."""
    results: List[Tuple[str, int, float]] = []

    current_segment = ""
    for char in text:
        cp = ord(char)
        is_jp_char = (_JP_HIRAGANA_RANGE[0] <= cp <= _JP_HIRAGANA_RANGE[1] or
                      _JP_KATAKANA_RANGE[0] <= cp <= _JP_KATAKANA_RANGE[1])

        if is_jp_char or is_cjk_char(char):
            if current_segment:
                if current_segment.strip():
                    results.append((current_segment.strip(), 0, 0.0))
                current_segment = ""
            results.append((char, 1, 0.6))
        elif is_punctuation(char):
            if current_segment.strip():
                results.append((current_segment.strip(), 0, 0.0))
                current_segment = ""
            results.append((char, 0, 0.0))
        else:
            current_segment += char

    if current_segment.strip():
        results.append((current_segment.strip(), 0, 0.0))

    return results


def _analyze_ko(text: str) -> List[Tuple[str, int, float]]:
    """Analyze Korean text into segments with syllable counts and stress."""
    results: List[Tuple[str, int, float]] = []

    current_segment = ""
    for char in text:
        cp = ord(char)
        if _KO_HANGUL_RANGE[0] <= cp <= _KO_HANGUL_RANGE[1]:
            if current_segment:
                if current_segment.strip():
                    results.append((current_segment.strip(), 0, 0.0))
                current_segment = ""
            results.append((char, 1, 0.6))
        elif is_punctuation(char):
            if current_segment.strip():
                results.append((current_segment.strip(), 0, 0.0))
                current_segment = ""
            results.append((char, 0, 0.0))
        else:
            current_segment += char

    if current_segment.strip():
        results.append((current_segment.strip(), 0, 0.0))

    return results


def get_pause_duration(char: str) -> float:
    """Get the pause duration for a punctuation character.

    Args:
        char: A punctuation character.

    Returns:
        Pause duration in seconds.
    """
    pause_map = {
        ",": 0.15,
        "，": 0.15,
        ".": 0.25,
        "。": 0.25,
        "!": 0.3,
        "！": 0.3,
        "?": 0.3,
        "？": 0.3,
        ";": 0.2,
        "；": 0.2,
        ":": 0.2,
        "：": 0.2,
        "-": 0.1,
        "—": 0.15,
        " ": 0.05,
        "\n": 0.3,
    }
    return pause_map.get(char, 0.05)


def total_syllable_count(segments: List[Tuple[str, int, float]]) -> int:
    """Count total syllables from analyzed segments.

    Args:
        segments: List of (segment, syllable_count, stress) tuples.

    Returns:
        Total syllable count.
    """
    return sum(syl for _, syl, _ in segments)
