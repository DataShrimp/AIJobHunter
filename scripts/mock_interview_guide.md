# 🎙️ AI 模拟面试指南

JobHunter 提供两个 AI 模拟面试脚本，帮助你在真正面试前进行充分练习：

| 脚本                     | 模式     | 适用场景           |
| ------------------------ | -------- | ------------------ |
| `mock_interview_cli.py`  | 语音对话 | 完整的语音面试体验 |
| `mock_interview_text.py` | 文字对话 | 安静环境或快速练习 |

---

## 📋 目录

- [技术架构](#技术架构)
- [环境准备](#环境准备)
- [快速开始](#快速开始)
- [配置详解](#配置详解)
- [命令行参数](#命令行参数)
- [使用技巧](#使用技巧)
- [常见问题](#常见问题)

---

## 技术架构

### 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI 模拟面试系统                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐        │
│  │  语音输入    │ →  │  语音识别    │ →  │   文本      │        │
│  │ (麦克风)    │    │  (ASR)      │    │             │        │
│  └─────────────┘    └─────────────┘    └──────┬──────┘        │
│                                               │               │
│                                               ▼               │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐        │
│  │  语音播放    │ ←  │  语音合成    │ ←  │   LLM       │        │
│  │ (扬声器)    │    │  (TTS)      │    │  面试官     │        │
│  └─────────────┘    └─────────────┘    └─────────────┘        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 技术栈

#### 语音识别 (ASR)
| 方案              | 说明                 | 优先级 |
| ----------------- | -------------------- | ------ |
| **Coze REST API** | 高质量中英文识别     | ⭐ 优先 |
| Google Speech API | 免费方案，需科学上网 | 回退   |

#### 语音合成 (TTS)
| 方案             | 说明                      | 优先级 |
| ---------------- | ------------------------- | ------ |
| **Coze TTS API** | 高质量，支持情感/语速调节 | ⭐ 优先 |
| macOS `say` 命令 | 免费，延迟低              | 回退   |

#### LLM 后端
| 方案             | 环境变量配置                                                                |
| ---------------- | --------------------------------------------------------------------------- |
| 智谱 BigModel    | `OPENAI_API_KEY` + `OPENAI_BASE_URL=https://open.bigmodel.cn/api/anthropic` |
| Anthropic Claude | `ANTHROPIC_API_KEY`                                                         |
| DeepSeek         | `OPENAI_API_KEY` + `OPENAI_BASE_URL=https://api.deepseek.com`               |
| OpenAI           | `OPENAI_API_KEY`                                                            |

---

## 环境准备

### 1. 安装依赖

```bash
pip install SpeechRecognition pyaudio anthropic python-dotenv requests
```

**macOS 用户注意**：安装 `pyaudio` 可能需要先安装 portaudio：

```bash
brew install portaudio
pip install pyaudio
```

### 2. 配置环境变量

在项目根目录创建 `.env` 文件：

```bash
# Coze API (语音识别 + 语音合成)
COZE_API_KEY=你的Coze API Key
COZE_VOICE_ID=7426720361733160969  # 可选，默认女声

# LLM API (三选一)
# 方式 1: 智谱 BigModel (推荐)
OPENAI_API_KEY=你的智谱API Key
OPENAI_BASE_URL=https://open.bigmodel.cn/api/anthropic

# 方式 2: Anthropic Claude
# ANTHROPIC_API_KEY=sk-ant-xxx

# 方式 3: DeepSeek
# OPENAI_API_KEY=sk-xxx
# OPENAI_BASE_URL=https://api.deepseek.com
```

### 3. macOS 权限设置

1. **系统设置 → 隐私与安全 → 麦克风** → 允许终端访问
2. **系统设置 → 隐私与安全 → 语音识别** → 允许

---

## 快速开始

### 语音模式 (推荐)

```bash
# 完整语音面试体验
python scripts/mock_interview_cli.py
```

### 文字模式

```bash
# 纯文字面试
python scripts/mock_interview_text.py

# 文字输入 + 语音输出
python scripts/mock_interview_text.py --voice
```

### 带 JD 和简历的面试

```bash
python scripts/mock_interview_cli.py \
  --jd data/opportunities/xxx/jd.md \
  --resume output/xxx/resume.md
```

---

## 配置详解

### API Key 获取

#### Coze API Key
1. 访问 [扣子开放平台](https://www.coze.cn/open)
2. 登录后进入「API 密钥」页面
3. 创建个人令牌 (PAT)，勾选 `createTranscription` 和 `createSpeech` 权限

#### 智谱 BigModel API Key
1. 访问 [智谱开放平台](https://open.bigmodel.cn/)
2. 登录后进入「API 密钥」页面
3. 创建 API Key

### 语音配置

#### Coze TTS 参数

| 参数            | 说明 | 可选值                                                    |
| --------------- | ---- | --------------------------------------------------------- |
| `--tts-speed`   | 语速 | 0.5 - 2.0，默认 1.3                                       |
| `--tts-emotion` | 情感 | neutral, happy, sad, angry, fearful, surprised, disgusted |

---

## 命令行参数

### mock_interview_cli.py (语音版)

```bash
python scripts/mock_interview_cli.py [OPTIONS]

选项:
  --jd PATH           JD 文件路径
  --resume PATH       简历文件路径
  --type TYPE         面试类型: 技术面试, 行为面试, 综合面试
  --voice NAME        macOS 语音名称 (回退方案)
  --text-only         纯文字模式，禁用语音
  --model NAME        LLM 模型名称
  --no-coze-tts       禁用 Coze TTS
  --no-coze-asr       禁用 Coze ASR
  --tts-speed FLOAT   语速 (0.5-2.0)
  --tts-emotion NAME  情感
```

### mock_interview_text.py (文字版)

```bash
python scripts/mock_interview_text.py [OPTIONS]

选项:
  --jd PATH           JD 文件路径
  --resume PATH       简历文件路径
  --type TYPE         面试类型: 技术面试, 行为面试, 综合面试
  --voice             启用语音朗读
  --voice-name NAME   macOS 语音名称
  --no-coze-tts       禁用 Coze TTS
  --tts-speed FLOAT   语速 (0.5-2.0)
  --api-key KEY       LLM API Key
  --model NAME        模型名称
  --base-url URL      API Base URL
```

---

## 使用技巧

### 面试流程

1. **开场自我介绍** (1-2 分钟)
   - 简要介绍背景、技术栈、当前工作

2. **项目经历深挖** (10 分钟)
   - AI 会使用 STAR 方法追问
   - 准备好 2-3 个核心项目的详细描述

3. **技术问题** (10 分钟)
   - 根据 JD 和简历内容提问
   - 可以是概念题或场景设计题

4. **行为面试** (5 分钟)
   - 常见问题：冲突处理、失败经历、团队协作

5. **反向提问** (5 分钟)
   - 准备 2-3 个你想了解的问题

6. **结束面试**
   - 说「结束面试」获取整体评估和改进建议
   - 面试记录会自动保存到 `output/` 目录

### 最佳实践

- 🎯 **模拟真实环境**：在安静的房间，使用耳机麦克风
- 📝 **准备 JD 和简历**：让 AI 针对性地提问
- 🔄 **多次练习**：每次面试后查看反馈，改进回答
- ⏱️ **控制时间**：自我介绍 1-2 分钟，其他回答 2-3 分钟
- 🗣️ **停顿 2 秒**：说完后停顿 2 秒，系统会自动发送

---

## 常见问题

### Q: Coze ASR 无法识别？

**A**: 检查以下几点：
1. 确认 `.env` 中已配置 `COZE_API_KEY`
2. 确认 API Key 拥有 `createTranscription` 权限
3. 麦克风是否正常工作

如果问题持续，可以使用 `--no-coze-asr` 回退到 Google Speech API。

### Q: 语音合成没有声音？

**A**: 检查以下几点：
1. 确认系统音量已开启
2. 确认 Coze API Key 配置正确
3. 尝试 `--no-coze-tts` 使用 macOS 原生语音

### Q: LLM 调用失败？

**A**: 检查以下几点：
1. 确认 API Key 配置正确
2. 如使用智谱，确认 `OPENAI_BASE_URL` 设置正确
3. 检查网络连接

### Q: 如何查看面试记录？

**A**: 面试结束后，记录会保存到：
```
output/mock_interview_YYYYMMDD_HHMMSS.md
```

---

## 相关文件

- `scripts/mock_interview_cli.py` - 语音版面试脚本
- `scripts/mock_interview_text.py` - 文字版面试脚本
- `.env` - 环境变量配置

---

*最后更新: 2026-01-08*
