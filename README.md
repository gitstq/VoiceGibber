<p align="center">
  <h1 align="center">🎙️ VoiceGibber</h1>
  <p align="center">
    <strong>Lightweight Game Character Gibberish Voice Synthesis Engine</strong><br/>
    轻量级游戏角色碎碎念语音合成引擎
  </p>
  <p align="center">
    <a href="#-简体中文">简体中文</a> ·
    <a href="#-繁體中文">繁體中文</a> ·
    <a href="#-english">English</a>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+"/>
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"/>
    <img src="https://img.shields.io/badge/Zero_Dependencies-✓-success.svg" alt="Zero Dependencies"/>
    <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Cross Platform"/>
  </p>
</p>

---

## 🇨🇳 简体中文

### 🎉 项目介绍

**VoiceGibber** 是一款轻量级的游戏角色碎碎念语音合成引擎，专为独立游戏开发者、RPG制作人和视觉小说创作者设计。

**🎯 解决的痛点：**
- 独立游戏NPC对话缺少语音，但请配音演员成本太高
- 视觉小说/RPG游戏中角色对话需要"模拟人生"式的碎碎念语音来增强沉浸感
- 现有TTS工具生成的是真实语言，不适合奇幻/架空世界设定
- 商业语音合成服务收费昂贵，且需要网络连接

**✨ 自研差异化亮点：**
- 🔇 **零外部依赖** — 纯Python标准库实现，无需安装任何第三方包
- 🎭 **6种语音角色** — 儿童、长者、机器人、怪物、精灵等预设角色
- 😊 **6种情感修饰** — 开心、悲伤、愤怒、惊讶、耳语等情感调节
- 🌍 **多语言支持** — 中文、英文、日文、韩文自动检测
- 🎵 **共振峰合成** — 基于正弦波+噪声的物理建模合成，音质自然
- 📦 **一键导出** — WAV音频 + JSON元数据，方便游戏引擎集成

### ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🎭 **6种语音角色** | default（默认）、child（儿童）、elder（长者）、robot（机器人）、monster（怪物）、fairy（精灵） |
| 😊 **6种情感修饰** | neutral（中性）、happy（开心）、sad（悲伤）、angry（愤怒）、surprised（惊讶）、whisper（耳语） |
| 🌍 **4种语言** | 中文（zh）、英文（en）、日文（ja）、韩文（ko）自动检测 |
| 🎵 **共振峰合成** | 基于物理建模的元音/辅音合成，音质自然流畅 |
| 📦 **WAV导出** | 16-bit PCM，支持22050Hz/44100Hz采样率 |
| 📋 **JSON元数据** | 导出音节时间、音高数据等结构化信息 |
| 🔄 **批量处理** | 从文本文件读取多行对话批量生成 |
| 🔇 **零依赖** | 纯Python 3.8+标准库，跨平台兼容 |

### 🚀 快速开始

**环境要求：**
- Python 3.8 或更高版本
- 无需安装任何第三方依赖

**安装：**

```bash
# 从PyPI安装（推荐）
pip install voicegibber

# 或从源码安装
git clone https://github.com/gitstq/VoiceGibber.git
cd VoiceGibber
pip install -e .
```

**基本使用：**

```bash
# 生成英文碎碎念语音
voicegibber "Hello, welcome to our village!" --voice child --emotion happy -o greeting.wav

# 生成中文碎碎念语音
voicegibber "你好，欢迎来到我们的村庄！" --lang zh --voice fairy -o greeting.wav

# 生成日文碎碎念语音
voicegibber "こんにちは、ようこそ！" --lang ja --voice elder -o greeting.wav

# 预览音节分析（不生成音频）
voicegibber --preview "Hello, welcome to our village!"

# 查看所有可用角色
voicegibber --list-voices

# 查看所有可用情感
voicegibber --list-emotions
```

### 📖 详细使用指南

**CLI完整参数：**

```bash
voicegibber [TEXT] [OPTIONS]

参数：
  TEXT                    输入文本（与--file二选一）

选项：
  -o, --output PATH       输出WAV文件路径
  --voice NAME            语音角色（default/child/elder/robot/monster/fairy）
  --emotion NAME          情感修饰（neutral/happy/sad/angry/surprised/whisper）
  --lang CODE             语言代码（zh/en/ja/auto），默认自动检测
  --file PATH             从文件读取文本（批量模式）
  --batch                 批量模式，每行生成一个WAV文件
  --sample-rate RATE      采样率（22050/44100），默认22050
  --volume FLOAT          音量（0.0-2.0），默认1.0
  --preview               仅预览音节分析，不生成音频
  --list-voices           列出所有可用语音角色
  --list-emotions         列出所有可用情感修饰
  -h, --help              显示帮助信息
```

**Python API使用：**

```python
from voicegibber import VoiceGibber

# 创建合成器实例
vg = VoiceGibber(voice="child", emotion="happy")

# 生成音频
audio_data = vg.synthesize("Hello, welcome to our village!")

# 导出WAV文件
vg.export_wav("Hello, welcome!", "greeting.wav")

# 导出JSON元数据
vg.export_json("Hello, welcome!", "greeting.json")

# 使用自定义角色参数
from voicegibber import VoiceProfile, EmotionModifier

custom_voice = VoiceProfile(
    name="warrior",
    base_pitch=120,
    pitch_range=35,
    speed=0.9,
    formant_shift=0.75,
    breathiness=0.15,
    roughness=0.4
)
vg = VoiceGibber(voice=custom_voice, emotion="angry")
vg.export_wav("For the king!", "warrior.wav")
```

**批量处理：**

```bash
# 创建对话文件 dialogues.txt
cat > dialogues.txt << EOF
Hello, welcome to our village!
The dragon has been sighted near the mountain.
Be careful on your journey, brave adventurer.
EOF

# 批量生成（每行一个WAV文件）
voicegibber --file dialogues.txt --voice elder --emotion neutral --batch --output-dir ./output/
```

### 💡 设计思路与迭代规划

**设计理念：**
- **纯Python实现**：利用Python标准库的`wave`、`struct`、`math`模块完成所有音频合成，确保零外部依赖
- **共振峰合成**：通过模拟人声道的共振特性（F1/F2/F3共振峰频率），使用正弦波叠加+噪声滤波生成自然的人声效果
- **音节驱动**：分析输入文本的音节结构，为每个音节生成对应的声学参数（音高、时长、能量），确保语音节奏与原文匹配

**技术选型原因：**
- Python标准库：最大化兼容性，降低用户使用门槛
- 共振峰合成：相比拼接合成更灵活，相比神经网络合成零依赖
- CLI优先：方便集成到游戏开发流水线和CI/CD

**后续迭代计划：**
- [ ] 添加更多语音角色（如：战士、商人、国王等）
- [ ] 支持SSML标记控制语调变化
- [ ] 添加GUI界面（基于Tkinter）
- [ ] 支持OGG/MP3格式导出
- [ ] 添加Unity/Godot插件
- [ ] 支持自定义共振峰频率表

### 📦 打包与部署指南

**作为Python包安装：**

```bash
pip install voicegibber
```

**从源码构建：**

```bash
git clone https://github.com/gitstq/VoiceGibber.git
cd VoiceGibber
python -m build  # 需要安装 build: pip install build
pip install dist/voicegibber-*.whl
```

**兼容环境：**
- Python 3.8, 3.9, 3.10, 3.11, 3.12
- Windows 10+, macOS 10.14+, Linux (主流发行版)
- 无需GPU或特殊硬件

### 🤝 贡献指南

欢迎社区贡献！请遵循以下规范：

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m "feat: 添加你的特性"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

**提交规范：** 遵循 Angular Commit Convention
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

**Issue反馈：** 请使用GitHub Issues提交Bug报告或功能建议，附上复现步骤和环境信息。

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源，可自由用于商业和非商业项目。

生成的语音音频文件可自由用于任何游戏或应用项目，无需署名。

---

## 🇹🇼 繁體中文

### 🎉 專案介紹

**VoiceGibber** 是一款輕量級的遊戲角色碎碎念語音合成引擎，專為獨立遊戲開發者、RPG製作人和視覺小說創作者設計。

**🎯 解決的痛點：**
- 獨立遊戲NPC對話缺少語音，但請配音演員成本太高
- 視覺小說/RPG遊戲中角色對話需要「模擬市民」式的碎碎念語音來增強沉浸感
- 現有TTS工具生成的是真實語言，不適合奇幻/架空世界設定
- 商業語音合成服務收費昂貴，且需要網路連接

**✨ 自研差異化亮點：**
- 🔇 **零外部依賴** — 純Python標準庫實現，無需安裝任何第三方套件
- 🎭 **6種語音角色** — 兒童、長者、機器人、怪物、精靈等預設角色
- 😊 **6種情感修飾** — 開心、悲傷、憤怒、驚訝、耳語等情感調節
- 🌍 **多語言支援** — 中文、英文、日文、韓文自動偵測
- 🎵 **共振峰合成** — 基於正弦波+雜訊的物理建模合成，音質自然
- 📦 **一鍵匯出** — WAV音訊 + JSON元資料，方便遊戲引擎整合

### ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🎭 **6種語音角色** | default（預設）、child（兒童）、elder（長者）、robot（機器人）、monster（怪物）、fairy（精靈） |
| 😊 **6種情感修飾** | neutral（中性）、happy（開心）、sad（悲傷）、angry（憤怒）、surprised（驚訝）、whisper（耳語） |
| 🌍 **4種語言** | 中文（zh）、英文（en）、日文（ja）、韓文（ko）自動偵測 |
| 🎵 **共振峰合成** | 基於物理建模的元音/輔音合成，音質自然流暢 |
| 📦 **WAV匯出** | 16-bit PCM，支援22050Hz/44100Hz取樣率 |
| 📋 **JSON元資料** | 匯出音節時間、音高資料等結構化資訊 |
| 🔄 **批次處理** | 從文字檔讀取多行對話批次生成 |
| 🔇 **零依賴** | 純Python 3.8+標準庫，跨平台相容 |

### 🚀 快速開始

**環境需求：**
- Python 3.8 或更高版本
- 無需安裝任何第三方依賴

**安裝：**

```bash
# 從PyPI安裝（推薦）
pip install voicegibber

# 或從原始碼安裝
git clone https://github.com/gitstq/VoiceGibber.git
cd VoiceGibber
pip install -e .
```

**基本使用：**

```bash
# 生成英文碎碎念語音
voicegibber "Hello, welcome to our village!" --voice child --emotion happy -o greeting.wav

# 生成中文碎碎念語音
voicegibber "你好，歡迎來到我們的村莊！" --lang zh --voice fairy -o greeting.wav

# 生成日文碎碎念語音
voicegibber "こんにちは、ようこそ！" --lang ja --voice elder -o greeting.wav

# 預覽音節分析（不生成音訊）
voicegibber --preview "Hello, welcome to our village!"

# 查看所有可用角色
voicegibber --list-voices

# 查看所有可用情感
voicegibber --list-emotions
```

### 📖 詳細使用指南

**CLI完整參數：**

```bash
voicegibber [TEXT] [OPTIONS]

參數：
  TEXT                    輸入文字（與--file二選一）

選項：
  -o, --output PATH       輸出WAV檔案路徑
  --voice NAME            語音角色（default/child/elder/robot/monster/fairy）
  --emotion NAME          情感修飾（neutral/happy/sad/angry/surprised/whisper）
  --lang CODE             語言代碼（zh/en/ja/auto），預設自動偵測
  --file PATH             從檔案讀取文字（批次模式）
  --batch                 批次模式，每行生成一個WAV檔案
  --sample-rate RATE      取樣率（22050/44100），預設22050
  --volume FLOAT          音量（0.0-2.0），預設1.0
  --preview               僅預覽音節分析，不生成音訊
  --list-voices           列出所有可用語音角色
  --list-emotions         列出所有可用情感修飾
  -h, --help              顯示說明資訊
```

**Python API使用：**

```python
from voicegibber import VoiceGibber

# 建立合成器實例
vg = VoiceGibber(voice="child", emotion="happy")

# 生成音訊
audio_data = vg.synthesize("Hello, welcome to our village!")

# 匯出WAV檔案
vg.export_wav("Hello, welcome!", "greeting.wav")

# 匯出JSON元資料
vg.export_json("Hello, welcome!", "greeting.json")

# 使用自訂角色參數
from voicegibber import VoiceProfile, EmotionModifier

custom_voice = VoiceProfile(
    name="warrior",
    base_pitch=120,
    pitch_range=35,
    speed=0.9,
    formant_shift=0.75,
    breathiness=0.15,
    roughness=0.4
)
vg = VoiceGibber(voice=custom_voice, emotion="angry")
vg.export_wav("For the king!", "warrior.wav")
```

### 💡 設計思路與迭代規劃

**設計理念：**
- **純Python實現**：利用Python標準庫的`wave`、`struct`、`math`模組完成所有音訊合成，確保零外部依賴
- **共振峰合成**：透過模擬人聲道的共振特性（F1/F2/F3共振峰頻率），使用正弦波疊加+雜訊濾波生成自然的人聲效果
- **音節驅動**：分析輸入文字的音節結構，為每個音節生成對應的聲學參數（音高、時長、能量），確保語音節奏與原文匹配

**後續迭代計畫：**
- [ ] 新增更多語音角色（如：戰士、商人、國王等）
- [ ] 支援SSML標記控制語調變化
- [ ] 新增GUI介面（基於Tkinter）
- [ ] 支援OGG/MP3格式匯出
- [ ] 新增Unity/Godot插件
- [ ] 支援自訂共振峰頻率表

### 📦 打包與部署指南

**作為Python套件安裝：**

```bash
pip install voicegibber
```

**相容環境：**
- Python 3.8, 3.9, 3.10, 3.11, 3.12
- Windows 10+, macOS 10.14+, Linux（主流發行版）
- 無需GPU或特殊硬體

### 🤝 貢獻指南

歡迎社群貢獻！請遵循以下規範：

1. **Fork** 本儲存庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 提交變更：`git commit -m "feat: 新增你的特性"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

**提交規範：** 遵循 Angular Commit Convention
- `feat:` 新增功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關
- `chore:` 建構/工具相關

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源，可自由用於商業和非商業專案。

生成的語音音訊檔案可自由用於任何遊戲或應用專案，無需署名。

---

## 🇬🇧 English

### 🎉 Introduction

**VoiceGibber** is a lightweight game character gibberish voice synthesis engine, designed for indie game developers, RPG creators, and visual novel authors.

**🎯 Pain Points Solved:**
- Indie game NPC dialogue lacks voice, but hiring voice actors is too expensive
- Visual novels and RPGs need "Sim-like" gibberish speech to enhance immersion
- Existing TTS tools produce real language, unsuitable for fantasy/fictional settings
- Commercial speech synthesis services are expensive and require internet access

**✨ Unique Differentiators:**
- 🔇 **Zero Dependencies** — Pure Python standard library, no third-party packages needed
- 🎭 **6 Voice Characters** — Child, Elder, Robot, Monster, Fairy, and more presets
- 😊 **6 Emotion Modifiers** — Happy, Sad, Angry, Surprised, Whisper, and more
- 🌍 **Multi-Language** — Auto-detect Chinese, English, Japanese, Korean
- 🎵 **Formant Synthesis** — Physics-based sine wave + noise modeling for natural sound
- 📦 **One-Click Export** — WAV audio + JSON metadata for easy game engine integration

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🎭 **6 Voice Characters** | default, child, elder, robot, monster, fairy |
| 😊 **6 Emotion Modifiers** | neutral, happy, sad, angry, surprised, whisper |
| 🌍 **4 Languages** | Chinese (zh), English (en), Japanese (ja), Korean (ko) auto-detection |
| 🎵 **Formant Synthesis** | Physics-based vowel/consonant synthesis, natural sound quality |
| 📦 **WAV Export** | 16-bit PCM, 22050Hz/44100Hz sample rate support |
| 📋 **JSON Metadata** | Export syllable timing, pitch data, and structured info |
| 🔄 **Batch Processing** | Read multi-line dialogue from file for batch generation |
| 🔇 **Zero Dependencies** | Pure Python 3.8+ standard library, cross-platform |

### 🚀 Quick Start

**Requirements:**
- Python 3.8 or higher
- No third-party dependencies needed

**Installation:**

```bash
# Install from PyPI (recommended)
pip install voicegibber

# Or install from source
git clone https://github.com/gitstq/VoiceGibber.git
cd VoiceGibber
pip install -e .
```

**Basic Usage:**

```bash
# Generate English gibberish voice
voicegibber "Hello, welcome to our village!" --voice child --emotion happy -o greeting.wav

# Generate Chinese gibberish voice
voicegibber "你好，欢迎来到我们的村庄！" --lang zh --voice fairy -o greeting.wav

# Generate Japanese gibberish voice
voicegibber "こんにちは、ようこそ！" --lang ja --voice elder -o greeting.wav

# Preview syllable analysis (no audio generation)
voicegibber --preview "Hello, welcome to our village!"

# List all available voices
voicegibber --list-voices

# List all available emotions
voicegibber --list-emotions
```

### 📖 Detailed Usage Guide

**Full CLI Options:**

```bash
voicegibber [TEXT] [OPTIONS]

Arguments:
  TEXT                    Input text (mutually exclusive with --file)

Options:
  -o, --output PATH       Output WAV file path
  --voice NAME            Voice character (default/child/elder/robot/monster/fairy)
  --emotion NAME          Emotion modifier (neutral/happy/sad/angry/surprised/whisper)
  --lang CODE             Language code (zh/en/ja/auto), default: auto-detect
  --file PATH             Read text from file (batch mode)
  --batch                 Batch mode, generate one WAV per line
  --sample-rate RATE      Sample rate (22050/44100), default: 22050
  --volume FLOAT          Volume (0.0-2.0), default: 1.0
  --preview               Preview syllable analysis only, no audio
  --list-voices           List all available voice characters
  --list-emotions         List all available emotion modifiers
  -h, --help              Show help message
```

**Python API Usage:**

```python
from voicegibber import VoiceGibber

# Create synthesizer instance
vg = VoiceGibber(voice="child", emotion="happy")

# Generate audio
audio_data = vg.synthesize("Hello, welcome to our village!")

# Export WAV file
vg.export_wav("Hello, welcome!", "greeting.wav")

# Export JSON metadata
vg.export_json("Hello, welcome!", "greeting.json")

# Custom voice profile
from voicegibber import VoiceProfile, EmotionModifier

custom_voice = VoiceProfile(
    name="warrior",
    base_pitch=120,
    pitch_range=35,
    speed=0.9,
    formant_shift=0.75,
    breathiness=0.15,
    roughness=0.4
)
vg = VoiceGibber(voice=custom_voice, emotion="angry")
vg.export_wav("For the king!", "warrior.wav")
```

**Batch Processing:**

```bash
# Create dialogue file
cat > dialogues.txt << EOF
Hello, welcome to our village!
The dragon has been sighted near the mountain.
Be careful on your journey, brave adventurer.
EOF

# Batch generate (one WAV per line)
voicegibber --file dialogues.txt --voice elder --emotion neutral --batch --output-dir ./output/
```

### 💡 Design Philosophy & Roadmap

**Design Principles:**
- **Pure Python**: Uses Python standard library's `wave`, `struct`, `math` modules for all audio synthesis — zero external dependencies
- **Formant Synthesis**: Models human vocal tract resonance characteristics (F1/F2/F3 formant frequencies) using sine wave superposition + noise filtering for natural voice effects
- **Syllable-Driven**: Analyzes input text syllable structure, generating corresponding acoustic parameters (pitch, duration, energy) per syllable to match original text rhythm

**Why These Tech Choices:**
- Python standard library: Maximum compatibility, lowest barrier to entry
- Formant synthesis: More flexible than concatenative synthesis, zero dependencies vs neural approaches
- CLI-first: Easy integration into game dev pipelines and CI/CD

**Roadmap:**
- [ ] More voice characters (warrior, merchant, king, etc.)
- [ ] SSML markup support for intonation control
- [ ] GUI interface (Tkinter-based)
- [ ] OGG/MP3 format export
- [ ] Unity/Godot plugins
- [ ] Custom formant frequency tables

### 📦 Packaging & Deployment

**Install as Python Package:**

```bash
pip install voicegibber
```

**Build from Source:**

```bash
git clone https://github.com/gitstq/VoiceGibber.git
cd VoiceGibber
python -m build  # requires: pip install build
pip install dist/voicegibber-*.whl
```

**Compatible Environments:**
- Python 3.8, 3.9, 3.10, 3.11, 3.12
- Windows 10+, macOS 10.14+, Linux (major distributions)
- No GPU or special hardware required

### 🤝 Contributing

Community contributions are welcome! Please follow these guidelines:

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push the branch: `git push origin feature/your-feature`
5. Submit a **Pull Request**

**Commit Convention:** Follow Angular Commit Convention
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test-related
- `chore:` Build/tooling

**Issue Reporting:** Use GitHub Issues for bug reports or feature requests. Include reproduction steps and environment details.

### 📄 License

This project is licensed under the [MIT License](LICENSE). Free for both commercial and non-commercial use.

Generated voice audio files can be freely used in any game or application project without attribution.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
