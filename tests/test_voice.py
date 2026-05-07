"""Tests for voice character profiles and emotion modifiers."""

import unittest

from voicegibber.voice import (
    VoiceProfile,
    create_custom_profile,
    get_voice_profile,
    list_voice_profiles,
    VOICE_PRESETS,
)
from voicegibber.emotions import (
    EmotionModifier,
    create_custom_emotion,
    get_emotion_modifier,
    list_emotion_modifiers,
    EMOTION_PRESETS,
)


class TestVoiceProfile(unittest.TestCase):
    """Tests for the VoiceProfile class."""

    def test_default_creation(self):
        """Test creating a voice profile with defaults."""
        vp = VoiceProfile(name="Test")
        self.assertEqual(vp.name, "Test")
        self.assertAlmostEqual(vp.base_pitch, 150.0)
        self.assertAlmostEqual(vp.speed, 1.0)
        self.assertAlmostEqual(vp.volume, 0.8)

    def test_custom_parameters(self):
        """Test creating a voice profile with custom parameters."""
        vp = VoiceProfile(
            name="Custom",
            base_pitch=200.0,
            pitch_range=60.0,
            speed=1.5,
            formant_shift=1.2,
            breathiness=0.3,
            roughness=0.1,
        )
        self.assertEqual(vp.name, "Custom")
        self.assertAlmostEqual(vp.base_pitch, 200.0)
        self.assertAlmostEqual(vp.pitch_range, 60.0)
        self.assertAlmostEqual(vp.speed, 1.5)
        self.assertAlmostEqual(vp.formant_shift, 1.2)
        self.assertAlmostEqual(vp.breathiness, 0.3)
        self.assertAlmostEqual(vp.roughness, 0.1)

    def test_to_dict(self):
        """Test dictionary serialization."""
        vp = VoiceProfile(name="Test", base_pitch=200.0)
        d = vp.to_dict()
        self.assertEqual(d["name"], "Test")
        self.assertAlmostEqual(d["base_pitch"], 200.0)
        self.assertIn("pitch_range", d)
        self.assertIn("speed", d)

    def test_from_dict(self):
        """Test creating from dictionary."""
        data = {"name": "FromDict", "base_pitch": 180.0, "speed": 0.9}
        vp = VoiceProfile.from_dict(data)
        self.assertEqual(vp.name, "FromDict")
        self.assertAlmostEqual(vp.base_pitch, 180.0)
        self.assertAlmostEqual(vp.speed, 0.9)

    def test_repr(self):
        """Test string representation."""
        vp = VoiceProfile(name="Test")
        r = repr(vp)
        self.assertIn("Test", r)
        self.assertIn("base_pitch", r)


class TestVoicePresets(unittest.TestCase):
    """Tests for built-in voice presets."""

    def test_all_presets_exist(self):
        """Test that all expected presets are available."""
        expected = {"default", "child", "elder", "robot", "monster", "fairy"}
        self.assertTrue(expected.issubset(set(VOICE_PRESETS.keys())))

    def test_get_voice_profile(self):
        """Test getting a voice profile by name."""
        vp = get_voice_profile("child")
        self.assertIsNotNone(vp)
        self.assertEqual(vp.name, "Child")

    def test_get_voice_profile_case_insensitive(self):
        """Test case-insensitive lookup."""
        vp = get_voice_profile("CHILD")
        self.assertIsNotNone(vp)

    def test_get_voice_profile_unknown(self):
        """Test that unknown profile returns None."""
        vp = get_voice_profile("nonexistent")
        self.assertIsNone(vp)

    def test_list_voice_profiles(self):
        """Test listing all profiles."""
        profiles = list_voice_profiles()
        self.assertIsInstance(profiles, dict)
        self.assertGreaterEqual(len(profiles), 6)

    def test_preset_parameters_sanity(self):
        """Test that all preset parameters are within reasonable ranges."""
        for name, vp in VOICE_PRESETS.items():
            self.assertGreater(vp.base_pitch, 30.0, f"{name}: base_pitch too low")
            self.assertLess(vp.base_pitch, 600.0, f"{name}: base_pitch too high")
            self.assertGreater(vp.speed, 0.3, f"{name}: speed too low")
            self.assertLess(vp.speed, 2.0, f"{name}: speed too high")
            self.assertGreaterEqual(vp.breathiness, 0.0, f"{name}: breathiness negative")
            self.assertLessEqual(vp.breathiness, 1.0, f"{name}: breathiness > 1.0")
            self.assertGreaterEqual(vp.roughness, 0.0, f"{name}: roughness negative")
            self.assertLessEqual(vp.roughness, 1.0, f"{name}: roughness > 1.0")

    def test_child_has_higher_pitch(self):
        """Test that child voice has higher pitch than default."""
        child = get_voice_profile("child")
        default = get_voice_profile("default")
        self.assertGreater(child.base_pitch, default.base_pitch)

    def test_elder_has_lower_pitch(self):
        """Test that elder voice has lower pitch than default."""
        elder = get_voice_profile("elder")
        default = get_voice_profile("default")
        self.assertLess(elder.base_pitch, default.base_pitch)

    def test_robot_has_low_pitch_range(self):
        """Test that robot voice has very low pitch range."""
        robot = get_voice_profile("robot")
        self.assertLess(robot.pitch_range, 10.0)

    def test_monster_has_highest_roughness(self):
        """Test that monster voice has the most roughness."""
        monster = get_voice_profile("monster")
        default = get_voice_profile("default")
        self.assertGreater(monster.roughness, default.roughness)

    def test_create_custom_profile(self):
        """Test creating a custom profile."""
        vp = create_custom_profile(
            name="MyVoice",
            base_pitch=300.0,
            pitch_range=100.0,
        )
        self.assertEqual(vp.name, "MyVoice")
        self.assertAlmostEqual(vp.base_pitch, 300.0)


class TestEmotionModifier(unittest.TestCase):
    """Tests for the EmotionModifier class."""

    def setUp(self):
        self.voice = VoiceProfile(
            name="Test",
            base_pitch=150.0,
            pitch_range=40.0,
            speed=1.0,
            volume=0.8,
            breathiness=0.05,
            roughness=0.0,
            vibrato_depth=2.0,
        )

    def test_default_creation(self):
        """Test creating an emotion modifier with defaults."""
        em = EmotionModifier(name="Test")
        self.assertEqual(em.name, "Test")
        self.assertAlmostEqual(em.pitch_shift, 0.0)
        self.assertAlmostEqual(em.speed_shift, 1.0)

    def test_apply_neutral(self):
        """Test that neutral emotion doesn't change parameters much."""
        neutral = get_emotion_modifier("neutral")
        modified = neutral.apply(self.voice)
        self.assertAlmostEqual(modified.base_pitch, self.voice.base_pitch, places=1)
        self.assertAlmostEqual(modified.speed, self.voice.speed, places=1)

    def test_apply_happy(self):
        """Test that happy emotion raises pitch and increases speed."""
        happy = get_emotion_modifier("happy")
        modified = happy.apply(self.voice)
        self.assertGreater(modified.base_pitch, self.voice.base_pitch)
        self.assertGreater(modified.speed, self.voice.speed)

    def test_apply_sad(self):
        """Test that sad emotion lowers pitch and decreases speed."""
        sad = get_emotion_modifier("sad")
        modified = sad.apply(self.voice)
        self.assertLess(modified.base_pitch, self.voice.base_pitch)
        self.assertLess(modified.speed, self.voice.speed)

    def test_apply_whisper(self):
        """Test that whisper reduces volume and increases breathiness."""
        whisper = get_emotion_modifier("whisper")
        modified = whisper.apply(self.voice)
        self.assertLess(modified.volume, self.voice.volume)
        self.assertGreater(modified.breathiness, self.voice.breathiness)

    def test_apply_angry(self):
        """Test that angry increases volume and roughness."""
        angry = get_emotion_modifier("angry")
        modified = angry.apply(self.voice)
        self.assertGreater(modified.volume, self.voice.volume)
        self.assertGreater(modified.roughness, self.voice.roughness)

    def test_apply_preserves_name(self):
        """Test that applying emotion preserves voice name with modifier."""
        happy = get_emotion_modifier("happy")
        modified = happy.apply(self.voice)
        self.assertIn("Test", modified.name)
        self.assertIn("Happy", modified.name)

    def test_to_dict(self):
        """Test dictionary serialization."""
        em = EmotionModifier(name="Test", pitch_shift=10.0)
        d = em.to_dict()
        self.assertEqual(d["name"], "Test")
        self.assertAlmostEqual(d["pitch_shift"], 10.0)

    def test_breathiness_clamped(self):
        """Test that breathiness is clamped to [0, 1]."""
        high_breath = VoiceProfile(
            name="High", base_pitch=150.0, breathiness=0.9
        )
        whisper = get_emotion_modifier("whisper")
        modified = whisper.apply(high_breath)
        self.assertLessEqual(modified.breathiness, 1.0)

    def test_roughness_clamped(self):
        """Test that roughness is clamped to [0, 1]."""
        high_rough = VoiceProfile(
            name="High", base_pitch=150.0, roughness=0.9
        )
        angry = get_emotion_modifier("angry")
        modified = angry.apply(high_rough)
        self.assertLessEqual(modified.roughness, 1.0)


class TestEmotionPresets(unittest.TestCase):
    """Tests for built-in emotion presets."""

    def test_all_presets_exist(self):
        """Test that all expected presets are available."""
        expected = {"neutral", "happy", "sad", "angry", "surprised", "whisper"}
        self.assertTrue(expected.issubset(set(EMOTION_PRESETS.keys())))

    def test_get_emotion_modifier(self):
        """Test getting an emotion modifier by name."""
        em = get_emotion_modifier("happy")
        self.assertIsNotNone(em)
        self.assertEqual(em.name, "Happy")

    def test_get_emotion_modifier_case_insensitive(self):
        """Test case-insensitive lookup."""
        em = get_emotion_modifier("HAPPY")
        self.assertIsNotNone(em)

    def test_get_emotion_modifier_unknown(self):
        """Test that unknown emotion returns None."""
        em = get_emotion_modifier("nonexistent")
        self.assertIsNone(em)

    def test_list_emotion_modifiers(self):
        """Test listing all modifiers."""
        modifiers = list_emotion_modifiers()
        self.assertIsInstance(modifiers, dict)
        self.assertGreaterEqual(len(modifiers), 6)

    def test_create_custom_emotion(self):
        """Test creating a custom emotion modifier."""
        em = create_custom_emotion(
            name="Excited",
            pitch_shift=30.0,
            speed_shift=1.3,
        )
        self.assertEqual(em.name, "Excited")
        self.assertAlmostEqual(em.pitch_shift, 30.0)


if __name__ == "__main__":
    unittest.main()
