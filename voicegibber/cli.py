"""
VoiceGibber - Command-line interface.

Provides the main CLI entry point for the gibberish voice synthesis tool.
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import List, Optional

from .emotions import get_emotion_modifier, list_emotion_modifiers
from .exporter import export_json, export_wav
from .syllable import SyllableGenerator, generate_syllable_sequence
from .synthesizer import Synthesizer
from .voice import get_voice_profile, list_voice_profiles


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI.

    Returns:
        Configured ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        prog="voicegibber",
        description=(
            "VoiceGibber - A lightweight game character gibberish/mumble "
            "voice synthesis engine. Generates NPC dialogue sound effects "
            "for indie games, RPGs, and visual novels."
        ),
        epilog=(
            "Examples:\n"
            '  voicegibber "Hello, welcome!" --voice child --emotion happy -o hello.wav\n'
            '  voicegibber --file lines.txt --voice elder --batch\n'
            '  voicegibber "你好世界" --lang zh --voice fairy -o greeting.wav\n'
            '  voicegibber --list-voices\n'
            '  voicegibber --list-emotions\n'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Input options
    input_group = parser.add_argument_group("Input Options")
    input_group.add_argument(
        "text",
        nargs="?",
        default=None,
        help="Text to synthesize into gibberish speech.",
    )
    input_group.add_argument(
        "--file", "-f",
        type=str,
        default=None,
        help="Read text from a file (one line per dialogue).",
    )
    input_group.add_argument(
        "--lang",
        type=str,
        default="auto",
        choices=["auto", "zh", "en", "ja", "ko"],
        help="Language of input text (default: auto-detect).",
    )

    # Voice options
    voice_group = parser.add_argument_group("Voice Options")
    voice_group.add_argument(
        "--voice", "-v",
        type=str,
        default="default",
        help="Voice character profile (default: default).",
    )
    voice_group.add_argument(
        "--emotion", "-e",
        type=str,
        default="neutral",
        help="Emotion modifier (default: neutral).",
    )

    # Output options
    output_group = parser.add_argument_group("Output Options")
    output_group.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Output WAV file path.",
    )
    output_group.add_argument(
        "--batch",
        action="store_true",
        default=False,
        help="Batch mode: process all lines from input file.",
    )
    output_group.add_argument(
        "--batch-dir",
        type=str,
        default=None,
        help="Output directory for batch mode (default: same as input file directory).",
    )
    output_group.add_argument(
        "--json",
        type=str,
        default=None,
        help="Also export metadata as JSON to this path.",
    )
    output_group.add_argument(
        "--sample-rate",
        type=int,
        default=22050,
        choices=[22050, 44100],
        help="Audio sample rate (default: 22050).",
    )
    output_group.add_argument(
        "--volume",
        type=float,
        default=1.0,
        help="Output volume multiplier (default: 1.0).",
    )

    # Utility options
    util_group = parser.add_argument_group("Utility")
    util_group.add_argument(
        "--list-voices",
        action="store_true",
        default=False,
        help="List all available voice profiles.",
    )
    util_group.add_argument(
        "--list-emotions",
        action="store_true",
        default=False,
        help="List all available emotion modifiers.",
    )
    util_group.add_argument(
        "--preview", "-p",
        action="store_true",
        default=False,
        help="Print syllable analysis without generating audio.",
    )
    util_group.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducible output.",
    )
    util_group.add_argument(
        "--version",
        action="version",
        version="VoiceGibber 1.0.0",
    )

    return parser


def cmd_list_vvoices() -> None:
    """Print all available voice profiles."""
    profiles = list_voice_profiles()
    print("Available voice profiles:")
    print("-" * 60)
    for name, profile in profiles.items():
        print(f"  {name:12s} - {profile.name}")
        print(f"    pitch={profile.base_pitch:.0f}Hz  "
              f"range={profile.pitch_range:.0f}Hz  "
              f"speed={profile.speed:.1f}x  "
              f"formant={profile.formant_shift:.2f}")
    print()


def cmd_list_emotions() -> None:
    """Print all available emotion modifiers."""
    modifiers = list_emotion_modifiers()
    print("Available emotion modifiers:")
    print("-" * 60)
    for name, mod in modifiers.items():
        print(f"  {name:12s} - {mod.name}")
        print(f"    pitch_shift={mod.pitch_shift:+.0f}Hz  "
              f"speed={mod.speed_shift:.2f}x  "
              f"volume={mod.volume_shift:.2f}x  "
              f"variation={mod.pitch_variation:.2f}x")
    print()


def cmd_preview(
    text: str,
    lang: str,
    voice_name: str,
    emotion_name: str,
    seed: Optional[int],
) -> None:
    """Print syllable analysis without generating audio.

    Args:
        text: Input text.
        lang: Language code.
        voice_name: Voice profile name.
        emotion_name: Emotion modifier name.
        seed: Random seed.
    """
    voice = get_voice_profile(voice_name)
    if voice is None:
        print(f"Error: Unknown voice profile '{voice_name}'", file=sys.stderr)
        sys.exit(1)

    emotion = get_emotion_modifier(emotion_name)
    if emotion is not None:
        voice = emotion.apply(voice)

    seq = generate_syllable_sequence(
        text=text,
        lang=lang,
        base_pitch=voice.base_pitch,
        pitch_range=voice.pitch_range,
        speed=voice.speed,
        seed=seed,
    )

    print(f"Text: {seq.original_text}")
    print(f"Language: {seq.language}")
    print(f"Total syllables: {seq.total_syllables}")
    print(f"Estimated duration: {seq.total_duration:.2f}s")
    print()
    print("Syllable breakdown:")
    print("-" * 50)

    for i, syl in enumerate(seq.syllables):
        if syl.is_pause:
            print(f"  [{i:3d}] PAUSE  ({syl.pause_duration:.3f}s)")
        else:
            onset = syl.consonant_onset or "-"
            coda = syl.consonant_coda or "-"
            print(
                f"  [{i:3d}] {onset}/{syl.vowel}/{coda}  "
                f"pitch={syl.pitch:.1f}Hz  "
                f"dur={syl.duration:.3f}s  "
                f"stress={syl.stress:.2f}"
            )


def cmd_synthesize_single(
    text: str,
    lang: str,
    voice_name: str,
    emotion_name: str,
    output_path: Optional[str],
    json_path: Optional[str],
    sample_rate: int,
    volume: float,
    seed: Optional[int],
) -> None:
    """Synthesize a single text input to WAV.

    Args:
        text: Input text.
        lang: Language code.
        voice_name: Voice profile name.
        emotion_name: Emotion modifier name.
        output_path: WAV output path.
        json_path: JSON output path (optional).
        sample_rate: Audio sample rate.
        volume: Volume multiplier.
        seed: Random seed.
    """
    voice = get_voice_profile(voice_name)
    if voice is None:
        print(f"Error: Unknown voice profile '{voice_name}'", file=sys.stderr)
        sys.exit(1)

    emotion = get_emotion_modifier(emotion_name)

    synth = Synthesizer(sample_rate=sample_rate, seed=seed)
    audio, seq = synth.synthesize(
        text=text,
        voice=voice,
        emotion=emotion,
        lang=lang,
        seed=seed,
    )

    # Determine output path
    if output_path is None:
        output_path = "output.wav"

    # Export WAV
    wav_path = export_wav(audio, output_path, sample_rate, volume)
    duration = len(audio) / sample_rate

    print(f"Generated: {wav_path}")
    print(f"  Duration: {duration:.2f}s")
    print(f"  Sample rate: {sample_rate}Hz")
    print(f"  Syllables: {seq.total_syllables}")
    print(f"  Voice: {voice_name}")
    print(f"  Emotion: {emotion_name}")

    # Export JSON if requested
    if json_path:
        metadata = {
            "voice": voice_name,
            "emotion": emotion_name,
            "sample_rate": sample_rate,
            "duration": duration,
        }
        json_p = export_json(seq, json_path, metadata)
        print(f"  Metadata: {json_p}")


def cmd_synthesize_batch(
    filepath: str,
    lang: str,
    voice_name: str,
    emotion_name: str,
    batch_dir: Optional[str],
    json_export: bool,
    sample_rate: int,
    volume: float,
    seed: Optional[int],
) -> None:
    """Synthesize multiple lines from a file in batch mode.

    Args:
        filepath: Input text file path.
        lang: Language code.
        voice_name: Voice profile name.
        emotion_name: Emotion modifier name.
        batch_dir: Output directory.
        json_export: Whether to also export JSON.
        sample_rate: Audio sample rate.
        volume: Volume multiplier.
        seed: Random seed.
    """
    voice = get_voice_profile(voice_name)
    if voice is None:
        print(f"Error: Unknown voice profile '{voice_name}'", file=sys.stderr)
        sys.exit(1)

    emotion = get_emotion_modifier(emotion_name)

    # Read input file
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Error: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)

    if not lines:
        print("Error: Input file is empty.", file=sys.stderr)
        sys.exit(1)

    # Determine output directory
    if batch_dir is None:
        batch_dir = str(Path(filepath).parent / "output")

    synth = Synthesizer(sample_rate=sample_rate, seed=seed)

    print(f"Processing {len(lines)} lines...")
    print(f"Output directory: {batch_dir}")
    print()

    for idx, line in enumerate(lines, 1):
        line_seed = seed + idx if seed is not None else None
        audio, seq = synth.synthesize(
            text=line,
            voice=voice,
            emotion=emotion,
            lang=lang,
            seed=line_seed,
        )

        # Generate filename
        safe_name = "".join(
            c if c.isalnum() or c in "-_" else "_"
            for c in line[:30]
        ).strip("_")
        if not safe_name:
            safe_name = f"line_{idx:03d}"

        wav_path = export_wav(
            audio,
            os.path.join(batch_dir, f"{safe_name}.wav"),
            sample_rate,
            volume,
        )

        duration = len(audio) / sample_rate
        print(f"  [{idx:3d}/{len(lines)}] {wav_path} ({duration:.2f}s)")

        if json_export:
            metadata = {
                "voice": voice_name,
                "emotion": emotion_name,
                "sample_rate": sample_rate,
                "line_index": idx,
                "duration": duration,
            }
            export_json(
                seq,
                os.path.join(batch_dir, f"{safe_name}.json"),
                metadata,
            )

    print(f"\nDone! Generated {len(lines)} files in {batch_dir}")


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entry point.

    Args:
        argv: Command-line arguments (defaults to sys.argv).

    Returns:
        Exit code (0 for success, non-zero for error).
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # Handle utility commands
    if args.list_voices:
        cmd_list_vvoices()
        return 0

    if args.list_emotions:
        cmd_list_emotions()
        return 0

    # Ensure we have input text
    if args.text is None and args.file is None:
        parser.print_help()
        print("\nError: Please provide text input or use --file.", file=sys.stderr)
        return 1

    # Handle preview mode
    if args.preview:
        text = args.text or ""
        if args.file:
            try:
                with open(args.file, "r", encoding="utf-8") as f:
                    text = f.read().strip()
            except FileNotFoundError:
                print(f"Error: File not found: {args.file}", file=sys.stderr)
                return 1
        cmd_preview(text, args.lang, args.voice, args.emotion, args.seed)
        return 0

    # Handle batch mode
    if args.batch:
        if args.file is None:
            print("Error: --batch requires --file.", file=sys.stderr)
            return 1
        cmd_synthesize_batch(
            filepath=args.file,
            lang=args.lang,
            voice_name=args.voice,
            emotion_name=args.emotion,
            batch_dir=args.batch_dir,
            json_export=args.json is not None,
            sample_rate=args.sample_rate,
            volume=args.volume,
            seed=args.seed,
        )
        return 0

    # Single synthesis mode
    text = args.text
    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                text = f.read().strip()
        except FileNotFoundError:
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            return 1

    if not text:
        print("Error: No input text provided.", file=sys.stderr)
        return 1

    cmd_synthesize_single(
        text=text,
        lang=args.lang,
        voice_name=args.voice,
        emotion_name=args.emotion,
        output_path=args.output,
        json_path=args.json,
        sample_rate=args.sample_rate,
        volume=args.volume,
        seed=args.seed,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
