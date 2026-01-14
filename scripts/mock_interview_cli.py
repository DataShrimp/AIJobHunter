#!/usr/bin/env python3
"""
🎙️ 语音模拟面试 CLI - 高质量语音方案
支持语音输入 + 语音输出的完整语音面试体验

技术方案：
- TTS (语音合成): 
  * 优先: Coze TTS API (高质量，支持多种音色/情感/语速)
  * 回退: macOS 原生 `say` 命令 (免费，延迟 <100ms)
- ASR (语音识别): 
  * 优先: Coze REST API (简单可靠，中英文支持)
  * 回退: Google Speech API (免费，需科学上网)
- LLM (大模型): 支持智谱/Claude/DeepSeek 等多种后端

依赖安装：
pip install SpeechRecognition pyaudio anthropic python-dotenv requests

macOS 权限设置：
1. 系统设置 -> 隐私与安全 -> 麦克风 -> 允许终端访问
2. 系统设置 -> 隐私与安全 -> 语音识别 -> 允许

环境变量 (启用 Coze TTS + ASR):
COZE_API_KEY=你的Coze API Key
COZE_VOICE_ID=音色ID (可选，默认 7426720361733160969)
"""

import os
import sys
import subprocess
import argparse
import tempfile
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# 尝试导入必要库
try:
    import speech_recognition as sr
except ImportError:
    print("❌ 请先安装 speech_recognition: pip install SpeechRecognition pyaudio")
    sys.exit(1)


class CozeTTS:
    """Coze TTS API 封装 - 高质量语音合成"""
    
    API_URL = "https://api.coze.cn/v1/audio/speech"
    
    # 预设音色 (可根据需要扩展)
    VOICE_PRESETS = {
        "default": "7426720361733160969",      # 默认女声
        "professional": "7426720361733160969", # 专业面试官
    }
    
    # 情感预设
    EMOTIONS = ["neutral", "happy", "sad", "angry", "fearful", "surprised", "disgusted"]
    
    def __init__(
        self, 
        api_key: str = None, 
        voice_id: str = None,
        speed: float = 1.3,
        emotion: str = "neutral"
    ):
        self.api_key = api_key or os.environ.get("COZE_API_KEY")
        self.voice_id = voice_id or os.environ.get("COZE_VOICE_ID", self.VOICE_PRESETS["default"])
        self.speed = speed
        self.emotion = emotion
        
        if not self.api_key:
            raise ValueError("Coze API Key 未配置")
    
    def synthesize(self, text: str) -> Optional[bytes]:
        """调用 Coze TTS API 合成语音，返回音频数据"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "input": text,
            "voice_id": self.voice_id,
            "emotion": self.emotion,
            "speed": self.speed
        }
        
        try:
            response = requests.post(
                self.API_URL,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                # 检查返回的是音频数据还是 JSON 错误
                content_type = response.headers.get("Content-Type", "")
                if "audio" in content_type or "octet-stream" in content_type:
                    return response.content
                else:
                    # 可能是 JSON 错误响应
                    try:
                        error_data = response.json()
                        print(f"⚠️ Coze TTS 返回错误: {error_data}")
                    except:
                        pass
                    return None
            else:
                print(f"⚠️ Coze TTS 请求失败 (HTTP {response.status_code}): {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            print("⚠️ Coze TTS 请求超时")
            return None
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Coze TTS 网络错误: {e}")
            return None


class VoiceSynthesizer:
    """语音合成统一接口 - 优先使用 Coze TTS，自动回退到 macOS 原生"""
    
    # macOS 原生语音
    MACOS_CHINESE_VOICES = ["Ting-Ting", "Mei-Jia", "Sin-ji"]
    MACOS_ENGLISH_VOICES = ["Alex", "Samantha", "Daniel"]
    
    def __init__(
        self, 
        voice: str = "Ting-Ting", 
        rate: int = 240,
        use_coze: bool = True,
        coze_speed: float = 1.3,
        coze_emotion: str = "neutral"
    ):
        self.macos_voice = voice
        self.macos_rate = rate
        self.coze_tts = None
        self.use_coze = use_coze
        
        # 尝试初始化 Coze TTS
        if use_coze:
            try:
                self.coze_tts = CozeTTS(
                    speed=coze_speed,
                    emotion=coze_emotion
                )
                print(f"✅ Coze TTS 已启用 (语速: {coze_speed}, 情感: {coze_emotion})")
            except ValueError as e:
                print(f"⚠️ {e}，将使用 macOS 原生语音")
                self.coze_tts = None
        
        if not self.coze_tts:
            print(f"🔊 使用 macOS 原生语音: {voice}")
    
    def speak(self, text: str, wait: bool = True) -> None:
        """合成并播放语音"""
        # 优先使用 Coze TTS
        if self.coze_tts:
            audio_data = self.coze_tts.synthesize(text)
            if audio_data:
                self._play_audio_data(audio_data, wait)
                return
            else:
                print("⚠️ Coze TTS 失败，回退到 macOS 原生语音")
        
        # 回退到 macOS 原生
        self._speak_macos(text, wait)
    
    def _speak_macos(self, text: str, wait: bool = True) -> None:
        """使用 macOS say 命令朗读"""
        cmd = ["say", "-v", self.macos_voice, "-r", str(self.macos_rate), text]
        if wait:
            subprocess.run(cmd, check=True)
        else:
            subprocess.Popen(cmd)
    
    def _play_audio_data(self, audio_data: bytes, wait: bool = True) -> None:
        """播放音频数据 (通过临时文件 + afplay)"""
        # 创建临时文件存储音频
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            f.write(audio_data)
            temp_path = f.name
        
        try:
            # 使用 macOS afplay 播放音频
            cmd = ["afplay", temp_path]
            if wait:
                subprocess.run(cmd, check=True)
            else:
                subprocess.Popen(cmd)
                return  # 非阻塞模式下不立即删除文件
        finally:
            # 清理临时文件 (阻塞模式)
            if wait:
                try:
                    os.unlink(temp_path)
                except:
                    pass


class CozeASR:
    """Coze REST API 语音识别 - 简单可靠"""
    
    API_URL = "https://api.coze.cn/v1/audio/transcriptions"
    
    # 支持的音频格式
    SUPPORTED_FORMATS = ["opus", "ogg", "mp3", "wav", "m4a", "mp4", "pcm", "raw", "spx", "aac", "amr"]
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("COZE_API_KEY")
        if not self.api_key:
            raise ValueError("Coze API Key 未配置")
    
    def recognize(self, audio_data: bytes, sample_rate: int = 16000, channels: int = 1) -> Optional[str]:
        """
        使用 Coze REST API 识别音频
        
        Args:
            audio_data: PCM 格式音频数据 (16-bit)
            sample_rate: 采样率 (默认 16000)
            channels: 声道数 (默认 1)
            
        Returns:
            识别的文本，失败返回 None
        """
        import io
        import wave
        
        try:
            # 将 PCM 数据转换为 WAV 格式 (Coze API 需要文件格式)
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(channels)
                wav_file.setsampwidth(2)  # 16-bit = 2 bytes
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_data)
            
            wav_buffer.seek(0)
            wav_data = wav_buffer.read()
            
            # 调用 Coze API
            headers = {
                "Authorization": f"Bearer {self.api_key}"
            }
            
            # 使用 multipart/form-data 上传文件
            files = {
                "file": ("audio.wav", wav_data, "audio/wav")
            }
            
            response = requests.post(
                self.API_URL,
                headers=headers,
                files=files,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("code") == 0:
                    text = result.get("data", {}).get("text", "")
                    return text if text else None
                else:
                    error_msg = result.get("msg", "Unknown error")
                    print(f"⚠️ Coze ASR 返回错误: {error_msg}")
                    return None
            else:
                print(f"⚠️ Coze ASR 请求失败 (HTTP {response.status_code}): {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            print("⚠️ Coze ASR 请求超时")
            return None
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Coze ASR 网络错误: {e}")
            return None
        except Exception as e:
            print(f"⚠️ Coze ASR 处理错误: {e}")
            return None


class SpeechListener:
    """语音识别 - 支持 Coze ASR (REST API) + Google Speech API 双模式"""
    
    def __init__(self, language: str = "zh-CN", use_coze: bool = True):
        self.recognizer = sr.Recognizer()
        self.language = language
        self.microphone = sr.Microphone()
        self.coze_asr = None
        self.use_coze = use_coze
        
        # --- 优化语音识别参数 ---
        self.recognizer.pause_threshold = 2.0  # 关键：允许说话停顿 2 秒（默认 0.8）
        self.recognizer.phrase_threshold = 0.3 # 短于 0.3 秒的声音会被忽略（过滤噪音）
        self.recognizer.non_speaking_duration = 0.5
        # ---------------------
        
        # 尝试初始化 Coze ASR
        if use_coze:
            try:
                self.coze_asr = CozeASR()
                print("✅ Coze ASR (REST API) 已启用")
            except ValueError as e:
                print(f"⚠️ {e}，将使用 Google Speech API")
                self.coze_asr = None
        
        if not self.coze_asr:
            print("🎤 使用 Google Speech API 进行语音识别")
        
        print("🎤 正在校准麦克风（请保持安静 1 秒）...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("✅ 麦克风校准完成")
    
    def listen(self, timeout: int = 10, phrase_time_limit: int = None) -> str:
        """
        监听语音输入，优先使用 Coze ASR，失败时回退到 Google
        """
        import http.client
        import urllib.error
        
        with self.microphone as source:
            print("\n🎤 请开始说话... (停顿 2 秒自动发送)")
            
            try:
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                print("⏳ 正在识别...")
                
                # 优先使用 Coze ASR
                if self.coze_asr:
                    try:
                        # 获取 PCM 音频数据
                        pcm_data = audio.get_raw_data(convert_rate=16000, convert_width=2)
                        result = self.coze_asr.recognize(pcm_data, sample_rate=16000)
                        if result:
                            print(f"📝 识别结果 (Coze): {result}")
                            return result
                        else:
                            print("⚠️ Coze ASR 返回空结果，尝试 Google...")
                    except Exception as e:
                        print(f"⚠️ Coze ASR 失败: {e}，回退到 Google...")
                
                # 回退到 Google Speech API
                return self._recognize_google(audio)
                
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                print("⚠️ 无法识别语音，请重试")
                return ""
            except sr.RequestError as e:
                print(f"❌ 语音识别服务错误: {e}")
                return ""
            except Exception as e:
                print(f"❌ 发生未知错误: {e}")
                return ""
    
    def _recognize_google(self, audio) -> str:
        """使用 Google Speech API 识别"""
        import http.client
        import urllib.error
        
        max_retries = 2
        for attempt in range(max_retries):
            try:
                text = self.recognizer.recognize_google(audio, language=self.language)
                print(f"📝 识别结果 (Google): {text}")
                return text
            except (http.client.IncompleteRead, urllib.error.URLError, ConnectionResetError) as e:
                print(f"⚠️ 网络连接不稳定: {e}")
                if attempt < max_retries - 1:
                    print("🔄 正在重试...")
                    continue
                return ""
            except sr.UnknownValueError:
                print("⚠️ 无法识别语音")
                return ""
            except sr.RequestError as e:
                print(f"❌ Google 语音识别服务错误: {e}")
                return ""
        
        print("❌ 语音识别多次失败，请检查网络")
        return ""


class LLMClient:
    """LLM 客户端抽象，支持多种后端"""
    
    def __init__(self, api_key: str = None, model: str = None, base_url: str = None):
        self.model = model
        self.client = None
        self.client_type = None
        
        # 获取配置
        configured_key = api_key or os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
        configured_base = base_url or os.environ.get("OPENAI_BASE_URL", "")
        
        # 检查是否是智谱 BigModel 的 Anthropic 兼容 API
        if "bigmodel.cn/api/anthropic" in configured_base:
            try:
                import anthropic
                self.client = anthropic.Anthropic(
                    api_key=configured_key,
                    base_url=configured_base
                )
                self.client_type = "anthropic"
                self.model = model or "claude-3-5-sonnet-20241022"
                print(f"✅ 使用智谱 BigModel Anthropic API ({self.model})")
                return
            except ImportError:
                print("❌ 请安装 anthropic: pip install anthropic")
                sys.exit(1)
        
        # 尝试官方 Anthropic
        anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
        if anthropic_key:
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=anthropic_key)
                self.client_type = "anthropic"
                self.model = model or "claude-sonnet-4-20250514"
                print(f"✅ 使用 Anthropic Claude ({self.model})")
                return
            except ImportError:
                pass
        
        # 尝试 OpenAI 兼容
        openai_key = os.environ.get("OPENAI_API_KEY")
        if openai_key and "anthropic" not in configured_base.lower():
            try:
                import openai
                self.client = openai.OpenAI(
                    api_key=openai_key,
                    base_url=configured_base if configured_base else None
                )
                self.client_type = "openai"
                if "deepseek" in configured_base.lower():
                    self.model = model or "deepseek-chat"
                else:
                    self.model = model or "gpt-4o"
                print(f"✅ 使用 OpenAI 兼容 API ({self.model})")
                return
            except ImportError:
                pass
        
        print("""
❌ 未找到可用的 LLM API Key

请在 .env 文件中配置：
OPENAI_API_KEY=你的API Key
OPENAI_BASE_URL=https://open.bigmodel.cn/api/anthropic
""")
        sys.exit(1)
    
    def chat(self, system: str, messages: list) -> str:
        try:
            if self.client_type == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=500,
                    system=system,
                    messages=messages
                )
                return response.content[0].text
            
            elif self.client_type == "openai":
                full_messages = [{"role": "system", "content": system}] + messages
                response = self.client.chat.completions.create(
                    model=self.model,
                    max_tokens=500,
                    messages=full_messages
                )
                return response.choices[0].message.content
            
            raise RuntimeError("LLM client not initialized")
        except Exception as e:
            print(f"\n❌ LLM 调用失败: {e}")
            raise


class InterviewAgent:
    """AI 面试官"""
    
    def __init__(self, llm: LLMClient, jd: str = "", resume: str = "", interview_type: str = "技术面试"):
        self.llm = llm
        self.jd = jd
        self.resume = resume
        self.interview_type = interview_type
        self.conversation_history = []
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        return f"""你是一位专业的{self.interview_type}面试官，正在进行模拟面试练习。

## 你的角色
- 你是一位经验丰富、友善但专业的面试官
- 你的目标是帮助候选人提升面试表现
- 每次只问一个问题，等待候选人回答后再继续

## 职位信息
{self.jd if self.jd else "（未提供具体职位信息，进行通用面试）"}

## 候选人简历
{self.resume if self.resume else "（未提供简历，根据对话了解候选人）"}

## 面试流程
1. 开场问候，请候选人自我介绍 (1-2分钟)
2. 项目经历深挖，使用 STAR 追问 (10分钟)
3. 技术问题 (10分钟)
4. 行为面试情景题 (5分钟)
5. 候选人提问 (5分钟)
6. 总结反馈

## 回复规则
- 使用口语化表达，适合语音朗读
- 每次回复控制在 2-3 句话内
- 避免使用 Markdown 格式、列表、代码块
- 先简短点评上一个回答，再问下个问题
- 如果候选人说"结束面试"，给出整体评估和改进建议
"""

    def chat(self, user_input: str) -> str:
        self.conversation_history.append({"role": "user", "content": user_input})
        reply = self.llm.chat(self.system_prompt, self.conversation_history)
        self.conversation_history.append({"role": "assistant", "content": reply})
        return reply
    
    def get_transcript(self) -> str:
        lines = []
        for msg in self.conversation_history:
            role = "👤 候选人" if msg["role"] == "user" else "🤖 面试官"
            lines.append(f"{role}: {msg['content']}")
        return "\n\n".join(lines)


def load_file(path: str) -> str:
    p = Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def main():
    parser = argparse.ArgumentParser(description="🎙️ 语音模拟面试 CLI")
    parser.add_argument("--jd", help="JD 文件路径")
    parser.add_argument("--resume", help="简历文件路径")
    parser.add_argument("--type", default="技术面试", choices=["技术面试", "行为面试", "综合面试"])
    parser.add_argument("--voice", default="Ting-Ting", help="macOS 语音名称 (回退方案)")
    parser.add_argument("--text-only", action="store_true", help="纯文字模式")
    parser.add_argument("--model", help="指定模型名称")
    # Coze API 相关参数
    parser.add_argument("--no-coze-tts", action="store_true", help="禁用 Coze TTS，仅使用 macOS 原生语音")
    parser.add_argument("--no-coze-asr", action="store_true", help="禁用 Coze ASR，仅使用 Google Speech API")
    parser.add_argument("--tts-speed", type=float, default=1.3, help="Coze TTS 语速 (0.5-2.0，默认 1.3)")
    parser.add_argument("--tts-emotion", default="neutral", 
                       choices=["neutral", "happy", "sad", "angry", "fearful", "surprised", "disgusted"],
                       help="Coze TTS 情感 (默认 neutral)")
    args = parser.parse_args()
    
    print("""
╔══════════════════════════════════════════════════════════════╗
║           🎙️ 语音模拟面试 - JobHunter                        ║
║                                                              ║
║  说 "结束面试" 可以随时结束并获取反馈                           ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # 初始化 LLM
    llm = LLMClient(model=args.model)
    
    # 加载 JD 和简历
    jd = load_file(args.jd) if args.jd else ""
    resume = load_file(args.resume) if args.resume else ""
    
    if jd:
        print(f"📋 已加载 JD: {args.jd}")
    if resume:
        print(f"📄 已加载简历: {args.resume}")
    print(f"📝 面试类型: {args.type}\n")
    
    # 初始化组件
    voice = None
    listener = None
    if not args.text_only:
        voice = VoiceSynthesizer(
            voice=args.voice,
            use_coze=not args.no_coze_tts,
            coze_speed=args.tts_speed,
            coze_emotion=args.tts_emotion
        )
        listener = SpeechListener(use_coze=not args.no_coze_asr)
    interviewer = InterviewAgent(llm=llm, jd=jd, resume=resume, interview_type=args.type)
    
    # 开始面试
    opening = interviewer.chat("面试开始，请问候候选人并让他们自我介绍")
    print(f"\n🤖 面试官: {opening}")
    if voice:
        voice.speak(opening)
    
    # 面试循环
    while True:
        user_input = ""
        
        # 尝试语音输入
        if listener:
            user_input = listener.listen()
            
            # 如果语音识别失败（返回空），允许键盘输入作为备选
            if not user_input:
                user_input = input("\n⌨️ 语音识别未响应，请直接输入 (或按回车重试): ").strip()
                if not user_input:
                    continue
        else:
            # 纯文字模式
            try:
                user_input = input("\n👤 你: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n\n面试已中断")
                break
            if not user_input:
                continue
        
        # 检查结束信号
        if "结束面试" in user_input or "结束" in user_input:
            print("\n📋 正在生成面试总结...")
            
        # 获取面试官回复
        response = interviewer.chat(user_input)
        print(f"\n🤖 面试官: {response}")
        
        if voice:
            voice.speak(response)
        
        # 如果是结束，保存记录并退出
        if "结束面试" in user_input or "结束" in user_input:
            # 保存面试记录
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = Path(f"output/mock_interview_{timestamp}.md")
            output_path.parent.mkdir(exist_ok=True)
            
            transcript = f"""# 模拟面试记录
            
**日期**: {datetime.now().strftime("%Y-%m-%d %H:%M")}
**类型**: {args.type}

## 面试对话

{interviewer.get_transcript()}
"""
            output_path.write_text(transcript, encoding="utf-8")
            print(f"\n✅ 面试记录已保存至: {output_path}")
            break
    
    print("\n🎉 感谢使用 JobHunter 语音模拟面试！祝你面试顺利！")


if __name__ == "__main__":
    main()
