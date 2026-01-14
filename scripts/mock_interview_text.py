#!/usr/bin/env python3
"""
🎙️ 模拟面试 CLI (文字版) - 即开即用

支持多种 LLM 后端：
- Anthropic Claude (需要 ANTHROPIC_API_KEY)
- OpenAI / OpenAI 兼容 API，如 DeepSeek (需要 OPENAI_API_KEY)

语音合成 (可选):
- Coze TTS API (高质量，需要 COZE_API_KEY)
- macOS 原生语音 (免费回退方案)

使用方法：
# 使用 Anthropic Claude
export ANTHROPIC_API_KEY="sk-ant-xxx"
python scripts/mock_interview_text.py

# 使用 DeepSeek
export OPENAI_API_KEY="sk-xxx"
export OPENAI_BASE_URL="https://api.deepseek.com"
python scripts/mock_interview_text.py --model deepseek-chat

# 启用语音朗读 (需要 COZE_API_KEY)
python scripts/mock_interview_text.py --voice

# 直接传入 API Key
python scripts/mock_interview_text.py --api-key "sk-ant-xxx"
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
    pass  # dotenv 是可选的


class CozeTTS:
    """Coze TTS API 封装 - 高质量语音合成"""
    
    API_URL = "https://api.coze.cn/v1/audio/speech"
    
    def __init__(
        self, 
        api_key: str = None, 
        voice_id: str = None,
        speed: float = 1.3,
        emotion: str = "neutral"
    ):
        self.api_key = api_key or os.environ.get("COZE_API_KEY")
        self.voice_id = voice_id or os.environ.get("COZE_VOICE_ID", "7426720361733160969")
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
                content_type = response.headers.get("Content-Type", "")
                if "audio" in content_type or "octet-stream" in content_type:
                    return response.content
            return None
                
        except Exception:
            return None


class VoiceSynthesizer:
    """语音合成 - 优先使用 Coze TTS，自动回退到 macOS 原生"""
    
    def __init__(
        self, 
        voice: str = "Ting-Ting", 
        rate: int = 200,
        enabled: bool = True,
        use_coze: bool = True,
        coze_speed: float = 1.3
    ):
        self.macos_voice = voice
        self.macos_rate = rate
        self.enabled = enabled
        self.coze_tts = None
        
        if not enabled:
            return
            
        # 尝试初始化 Coze TTS
        if use_coze:
            try:
                self.coze_tts = CozeTTS(speed=coze_speed)
                print(f"✅ Coze TTS 已启用 (语速: {coze_speed})")
            except ValueError:
                print(f"⚠️ Coze API Key 未配置，使用 macOS 原生语音")
        
        if not self.coze_tts and enabled:
            print(f"🔊 使用 macOS 原生语音: {voice}")
    
    def speak(self, text: str) -> None:
        """合成并播放语音"""
        if not self.enabled:
            return
            
        # 优先使用 Coze TTS
        if self.coze_tts:
            audio_data = self.coze_tts.synthesize(text)
            if audio_data:
                self._play_audio_data(audio_data)
                return
        
        # 回退到 macOS 原生
        self._speak_macos(text)
    
    def _speak_macos(self, text: str) -> None:
        """使用 macOS say 命令朗读"""
        try:
            subprocess.run(
                ["say", "-v", self.macos_voice, "-r", str(self.macos_rate), text],
                check=True,
                capture_output=True
            )
        except Exception as e:
            print(f"⚠️ 语音合成失败: {e}")
    
    def _play_audio_data(self, audio_data: bytes) -> None:
        """播放音频数据"""
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            f.write(audio_data)
            temp_path = f.name
        
        try:
            subprocess.run(["afplay", temp_path], check=True, capture_output=True)
        finally:
            try:
                os.unlink(temp_path)
            except:
                pass


class LLMClient:
    """LLM 客户端抽象，支持多种后端"""
    
    def __init__(self, api_key: str = None, model: str = None, base_url: str = None):
        """
        初始化 LLM 客户端
        
        支持的后端：
        1. Anthropic Claude (官方)
        2. 智谱 BigModel Anthropic 兼容 API
        3. OpenAI / DeepSeek 等 OpenAI 兼容 API
        """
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
                self.model = model or "claude-3-5-sonnet-20241022"  # 智谱支持的模型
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
        
        # 尝试 OpenAI 兼容 (DeepSeek, OpenAI 等)
        openai_key = os.environ.get("OPENAI_API_KEY")
        if openai_key and "anthropic" not in configured_base.lower():
            try:
                import openai
                self.client = openai.OpenAI(
                    api_key=openai_key,
                    base_url=configured_base if configured_base else None
                )
                self.client_type = "openai"
                # 根据 base_url 选择默认模型
                if "deepseek" in configured_base.lower():
                    self.model = model or "deepseek-chat"
                else:
                    self.model = model or "gpt-4o"
                print(f"✅ 使用 OpenAI 兼容 API ({self.model} @ {configured_base or 'OpenAI'})")
                return
            except ImportError:
                pass
        
        # 都失败了
        print("""
❌ 未找到可用的 LLM API Key

请在 .env 文件中配置以下任一选项：

方式 1: 智谱 BigModel (推荐)
  OPENAI_API_KEY=你的智谱API Key
  OPENAI_BASE_URL=https://open.bigmodel.cn/api/anthropic

方式 2: Anthropic Claude
  ANTHROPIC_API_KEY=sk-ant-xxx

方式 3: DeepSeek
  OPENAI_API_KEY=sk-xxx
  OPENAI_BASE_URL=https://api.deepseek.com
""")
        sys.exit(1)
    
    def chat(self, system: str, messages: list) -> str:
        """调用 LLM 对话"""
        try:
            if self.client_type == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=600,
                    system=system,
                    messages=messages
                )
                return response.content[0].text
            
            elif self.client_type == "openai":
                full_messages = [{"role": "system", "content": system}] + messages
                response = self.client.chat.completions.create(
                    model=self.model,
                    max_tokens=600,
                    messages=full_messages
                )
                return response.choices[0].message.content
            
            raise RuntimeError("LLM client not initialized")
            
        except Exception as e:
            print(f"\n❌ LLM 调用失败: {e}")
            print(f"   模型: {self.model}")
            print(f"   客户端类型: {self.client_type}")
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
        jd_section = f"## 职位信息\n{self.jd}" if self.jd else "（未提供职位信息，进行通用面试）"
        resume_section = f"## 候选人简历\n{self.resume}" if self.resume else "（未提供简历）"
        
        return f"""你是一位专业的{self.interview_type}面试官，正在进行模拟面试练习。

## 角色设定
- 你是经验丰富、友善但专业的面试官
- 每次只问一个问题，等候选人回答后再继续
- 使用口语化表达，适合朗读

{jd_section}

{resume_section}

## 面试流程
1. 开场问候，请候选人自我介绍 (1-2分钟)
2. 项目经历深挖，使用 STAR 追问 (10分钟)
3. 技术/专业问题 (10分钟)  
4. 行为面试情景题 (5分钟)
5. 候选人提问时间 (5分钟)
6. 总结反馈

## 回复规则
- 每次回复控制在 2-4 句话
- 先简短点评上一个回答，再问下个问题
- 不使用 Markdown 格式
- 若候选人说"结束面试"，给出整体评估和具体改进建议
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
    parser = argparse.ArgumentParser(description="🎙️ 模拟面试 CLI")
    parser.add_argument("--jd", help="JD 文件路径")
    parser.add_argument("--resume", help="简历文件路径")
    parser.add_argument("--type", default="技术面试", choices=["技术面试", "行为面试", "综合面试"])
    parser.add_argument("--voice", action="store_true", help="启用 macOS 语音朗读")
    parser.add_argument("--voice-name", default="Ting-Ting", help="macOS 语音名称 (回退方案)")
    parser.add_argument("--no-coze-tts", action="store_true", help="禁用 Coze TTS，仅使用 macOS 原生语音")
    parser.add_argument("--tts-speed", type=float, default=1.3, help="Coze TTS 语速 (0.5-2.0，默认 1.3)")
    parser.add_argument("--api-key", help="LLM API Key (可选，也可通过环境变量设置)")
    parser.add_argument("--model", help="模型名称 (如 claude-sonnet-4-20250514, deepseek-chat, gpt-4o)")
    parser.add_argument("--base-url", help="API Base URL (用于 OpenAI 兼容 API)")
    args = parser.parse_args()
    
    print("""
╔══════════════════════════════════════════════════════════════════╗
║        🎙️ 模拟面试 CLI - JobHunter                               ║
║                                                                  ║
║   输入你的回答，按回车发送                                          ║
║   输入 "结束" 或 "结束面试" 获取反馈并退出                           ║
║   输入 "q" 直接退出                                                ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    # 初始化 LLM
    llm = LLMClient(api_key=args.api_key, model=args.model, base_url=args.base_url)
    
    # 加载数据
    jd = load_file(args.jd) if args.jd else ""
    resume = load_file(args.resume) if args.resume else ""
    
    if jd:
        print(f"📋 已加载 JD: {args.jd}")
    if resume:
        print(f"📄 已加载简历: {args.resume}")
    print(f"📝 面试类型: {args.type}\n")
    
    # 初始化
    interviewer = InterviewAgent(llm=llm, jd=jd, resume=resume, interview_type=args.type)
    voice = VoiceSynthesizer(
        voice=args.voice_name,
        enabled=args.voice,
        use_coze=not args.no_coze_tts,
        coze_speed=args.tts_speed
    )
    
    # 开场
    opening = interviewer.chat("请开始面试，向候选人问好并请他们自我介绍")
    print(f"🤖 面试官: {opening}\n")
    voice.speak(opening)
    
    # 面试循环
    while True:
        try:
            user_input = input("👤 你: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n面试已中断")
            break
            
        if not user_input:
            continue
        if user_input.lower() == "q":
            print("\n面试已退出")
            break
            
        # 获取回复
        response = interviewer.chat(user_input)
        print(f"\n🤖 面试官: {response}\n")
        voice.speak(response)
        
        # 检查结束
        if "结束" in user_input:
            # 保存记录
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)
            output_path = output_dir / f"mock_interview_{timestamp}.md"
            
            content = f"""# 模拟面试记录

**日期**: {datetime.now().strftime("%Y-%m-%d %H:%M")}
**类型**: {args.type}
**JD**: {args.jd or "未指定"}
**简历**: {args.resume or "未指定"}

---

## 面试对话

{interviewer.get_transcript()}
"""
            output_path.write_text(content, encoding="utf-8")
            print(f"\n✅ 面试记录已保存: {output_path}")
            break
    
    print("\n🎉 感谢使用 JobHunter 模拟面试！祝你面试顺利！")


if __name__ == "__main__":
    main()
