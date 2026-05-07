#!/usr/bin/env python3
"""
VoiceGibber Demo Script

Demonstrates the usage of the VoiceGibber gibberish voice synthesis engine.
Run this script to generate sample WAV files with different voices and emotions.
"""

import os
import sys

# Add parent directory to path for development
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from voicegibber.emotions import get_emotion_modifier, list_emotion_modifiers
from voicegibber.exporter import export_json, export_wav
from voicegibber.synthesizer import Synthesizer
from voicegibber.voice import get_voice_profile, list_voice_profiles


def demo_basic_usage():
    """Demonstrate basic synthesis usage."""
    print("=" * 60)
    print("VoiceGibber Demo - Basic Usage")
    print("=" * 60)

    output_dir = os.path.join(os.path.dirname(__file__), "demo_output")
    os.makedirs(output_dir, exist_ok=True)

    # Create synthesizer
    synth = Synthesizer(sample_rate=22050, seed=42)

    # Basic English synthesis
    print("\n1. Basic English synthesis:")
    voice = get_voice_profile("default")
    audio, seq = synth.synthesize("Hello, welcome to our village!", voice)
    filepath = export_wav(audio, os.path.join(output_dir, "demo_english.wav"))
    print(f"   Generated: {filepath}")
    print(f"   Duration: {len(audio)/22050:.2f}s, Syllables: {seq.total_syllables}")

    # Chinese synthesis
    print("\n2. Chinese synthesis:")
    audio, seq = synth.synthesize("你好，欢迎来到我们的村庄！", voice, lang="zh")
    filepath = export_wav(audio, os.path.join(output_dir, "demo_chinese.wav"))
    print(f"   Generated: {filepath}")
    print(f"   Duration: {len(audio)/22050:.2f}s, Syllables: {seq.total_syllables}")

    # Japanese synthesis
    print("\n3. Japanese synthesis:")
    audio, seq = synth.synthesize("こんにちは、ようこそ！", voice, lang="ja")
    filepath = export_wav(audio, os.path.join(output_dir, "demo_japanese.wav"))
    print(f"   Generated: {filepath}")

    # Korean synthesis
    print("\n4. Korean synthesis:")
    audio, seq = synth.synthesize("안녕하세요, 환영합니다!", voice, lang="ko")
    filepath = export_wav(audio, os.path.join(output_dir, "demo_korean.wav"))
    print(f"   Generated: {filepath}")


def demo_voices():
    """Demonstrate different voice characters."""
    print("\n" + "=" * 60)
    print("VoiceGibber Demo - Voice Characters")
    print("=" * 60)

    output_dir = os.path.join(os.path.dirname(__file__), "demo_output")
    os.makedirs(output_dir, exist_ok=True)

    synth = Synthesizer(sample_rate=22050, seed=42)
    text = "The quick brown fox jumps over the lazy dog."

    for name in ["default", "child", "elder", "robot", "monster", "fairy"]:
        voice = get_voice_profile(name)
        audio, seq = synth.synthesize(text, voice)
        filepath = export_wav(audio, os.path.join(output_dir, f"voice_{name}.wav"))
        duration = len(audio) / 22050
        print(f"   {name:10s} - {duration:.2f}s - {filepath}")


def demo_emotions():
    """Demonstrate different emotion modifiers."""
    print("\n" + "=" * 60)
    print("VoiceGibber Demo - Emotion Modifiers")
    print("=" * 60)

    output_dir = os.path.join(os.path.dirname(__file__), "demo_output")
    os.makedirs(output_dir, exist_ok=True)

    synth = Synthesizer(sample_rate=22050, seed=42)
    voice = get_voice_profile("default")
    text = "I have something important to tell you."

    for name in ["neutral", "happy", "sad", "angry", "surprised", "whisper"]:
        emotion = get_emotion_modifier(name)
        audio, seq = synth.synthesize(text, voice, emotion=emotion)
        filepath = export_wav(
            audio, os.path.join(output_dir, f"emotion_{name}.wav")
        )
        duration = len(audio) / 22050
        print(f"   {name:10s} - {duration:.2f}s - {filepath}")


def demo_json_export():
    """Demonstrate JSON metadata export."""
    print("\n" + "=" * 60)
    print("VoiceGibber Demo - JSON Metadata Export")
    print("=" * 60)

    output_dir = os.path.join(os.path.dirname(__file__), "demo_output")
    os.makedirs(output_dir, exist_ok=True)

    synth = Synthesizer(sample_rate=22050, seed=42)
    voice = get_voice_profile("child")
    emotion = get_emotion_modifier("happy")

    audio, seq = synth.synthesize("Hello there!", voice, emotion=emotion)

    wav_path = export_wav(audio, os.path.join(output_dir, "meta_demo.wav"))
    json_path = export_json(
        seq,
        os.path.join(output_dir, "meta_demo.json"),
        extra_metadata={
            "voice": "child",
            "emotion": "happy",
            "sample_rate": 22050,
        },
    )

    print(f"   WAV: {wav_path}")
    print(f"   JSON: {json_path}")
    print(f"   Syllables: {seq.total_syllables}")
    print(f"   Duration: {seq.total_duration:.2f}s")


def demo_programmatic_api():
    """Demonstrate the programmatic Python API."""
    print("\n" + "=" * 60)
    print("VoiceGibber Demo - Programmatic API")
    print("=" * 60)

    from voicegibber import (
        Synthesizer,
        create_custom_profile,
        create_custom_emotion,
        export_wav,
    )

    output_dir = os.path.join(os.path.dirname(__file__), "demo_output")
    os.makedirs(output_dir, exist_ok=True)

    # Create a custom voice
    custom_voice = create_custom_profile(
        name="Alien",
        base_pitch=350.0,
        pitch_range=120.0,
        speed=1.4,
        formant_shift=1.8,
        breathiness=0.15,
        vibrato_depth=6.0,
    )

    # Create a custom emotion
    custom_emotion = create_custom_emotion(
        name="Curious",
        pitch_shift=15.0,
        speed_shift=1.1,
        pitch_variation=1.6,
    )

    synth = Synthesizer(sample_rate=22050, seed=42)
    audio, seq = synth.synthesize(
        "What an interesting creature you are!",
        custom_voice,
        emotion=custom_emotion,
    )

    filepath = export_wav(audio, os.path.join(output_dir, "custom_alien.wav"))
    print(f"   Custom Alien voice: {filepath}")
    print(f"   Duration: {len(audio)/22050:.2f}s")


def main():
    """Run all demos."""
    print()
    print("  _   _            ___  ____   ")
    print(" | | | | __ _  ___/ _ \\/ ___|  ")
    print(" | |_| |/ _` |/ __/ | | \\___ \\  ")
    print(" |  _  | (_| | (__/ |_| |___) | ")
    print(" |_| |_|\\__,_|\\___\\___/|____/  ")
    print()
    print("  Gibberish Voice Synthesis Engine")
    print()

    demo_basic_usage()
    demo_voices()
    demo_emotions()
    demo_json_export()
    demo_programmatic_api()

    print("\n" + "=" * 60)
    print("All demos complete! Check the demo_output/ directory.")
    print("=" * 60)


if __name__ == "__main__":
    main()
