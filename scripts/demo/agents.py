"""
LLM 和 API 封装
"""

import os
import requests
from typing import Optional, List, Dict

def get_llm_client():
    """获取 LLM 客户端"""
    configured_base = os.environ.get("OPENAI_BASE_URL", "")
    configured_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    
    # 智谱 BigModel Anthropic 兼容
    if "bigmodel.cn/api/anthropic" in configured_base:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=configured_key, base_url=configured_base)
            return {"type": "anthropic", "client": client, "model": "claude-3-5-sonnet-20241022"}
        except ImportError:
            pass
    
    # 官方 Anthropic
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    if anthropic_key:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=anthropic_key)
            return {"type": "anthropic", "client": client, "model": "claude-sonnet-4-20250514"}
        except ImportError:
            pass
    
    # OpenAI 兼容
    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key:
        try:
            import openai
            client = openai.OpenAI(
                api_key=openai_key,
                base_url=configured_base if configured_base else None
            )
            model = "deepseek-chat" if "deepseek" in configured_base.lower() else "gpt-4o"
            return {"type": "openai", "client": client, "model": model}
        except ImportError:
            pass
    
    raise RuntimeError("未找到可用的 LLM API 配置")


def chat_completion(llm: dict, system: str, messages: List[Dict]) -> str:
    """调用 LLM 对话"""
    if llm["type"] == "anthropic":
        response = llm["client"].messages.create(
            model=llm["model"],
            max_tokens=1000,
            system=system,
            messages=messages
        )
        return response.content[0].text
    
    elif llm["type"] == "openai":
        full_messages = [{"role": "system", "content": system}] + messages
        response = llm["client"].chat.completions.create(
            model=llm["model"],
            max_tokens=1000,
            messages=full_messages
        )
        return response.choices[0].message.content
    
    raise RuntimeError("Unknown LLM type")


def evaluate_opportunity(llm: dict, jd_text: str) -> str:
    """评估机会"""
    system = """你是一位资深职业顾问，请评估这个工作机会。

请按以下格式输出：

## 📊 评估总分：X/10

## 🎯 成长价值评估
- 技术深度：X/5 — 简评
- 管理幅度：X/5 — 简评
- 业务复杂度：X/5 — 简评
- 行业影响力：X/5 — 简评

## ⚠️ 风险检查
列出可能的红线或风险

## 💡 建议
给出是否推荐及原因

请用口语化、易读的风格。"""
    
    messages = [{"role": "user", "content": f"请评估这个职位：\n\n{jd_text}"}]
    return chat_completion(llm, system, messages)


def interview_chat(llm: dict, message: str, history: List[Dict]) -> str:
    """模拟面试对话"""
    system = """你是一位专业的技术面试官，正在进行模拟面试。

规则：
- 使用口语化表达，适合朗读
- 每次只问一个问题
- 先简短点评上一个回答，再问下个问题
- 如果候选人说"结束面试"，给出整体评估和改进建议"""
    
    if not history:
        # 开场白
        messages = [{"role": "user", "content": "面试开始，请问候候选人并让他们自我介绍"}]
    else:
        messages = history + [{"role": "user", "content": message}]
    
    return chat_completion(llm, system, messages)


def profile_chat(llm: dict, message: str, history: List[Dict]) -> str:
    """画像构建对话"""
    system = """你是一位专业的职业顾问，正在帮助用户构建职业画像。

你的任务是通过对话引导用户完成以下信息收集：
1. 基本信息：当前职位、工作年限、所在城市、在职/离职状态
2. 职业目标：期望职位、期望行业、期望薪资范围
3. 核心能力：技术栈、管理经验、项目亮点
4. 成长维度偏好：技术深度、管理幅度、业务广度、行业影响力的权重
5. 红线条件：不能接受的工作条件

规则：
- 每次只问 1-2 个问题
- 使用友好、引导式的口吻
- 在收集到足够信息后，生成画像总结

开场时，先自我介绍并询问用户的基本情况。"""
    
    if not history:
        messages = [{"role": "user", "content": "开始画像构建对话"}]
    else:
        messages = history + [{"role": "user", "content": message}]
    
    return chat_completion(llm, system, messages)


def reply_analysis(llm: dict, message: str) -> str:
    """分析消息并生成回复策略"""
    system = """你是一位求职沟通专家，帮助候选人分析猎头/HR 消息并制定回复策略。

请按以下格式输出：

## 📧 来信分析
- 发送者身份：
- 表面意图：
- 真实意图：

## 💬 回复策略

### 策略 A：积极探索
[回复示例]

### 策略 B：保持距离
[回复示例]

### 策略 C：委婉拒绝
[回复示例]

## 💡 建议
推荐使用哪个策略及原因"""
    
    messages = [{"role": "user", "content": f"请分析这条消息并给出回复建议：\n\n{message}"}]
    return chat_completion(llm, system, messages)


def synthesize_speech(text: str) -> Optional[bytes]:
    """调用 Coze TTS 合成语音"""
    api_key = os.environ.get("COZE_API_KEY")
    if not api_key:
        return None
    
    voice_id = os.environ.get("COZE_VOICE_ID", "7426720361733160969")
    
    try:
        response = requests.post(
            "https://api.coze.cn/v1/audio/speech",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "input": text,
                "voice_id": voice_id,
                "emotion": "neutral",
                "speed": 1.3
            },
            timeout=30
        )
        
        if response.status_code == 200:
            content_type = response.headers.get("Content-Type", "")
            if "audio" in content_type or "octet-stream" in content_type:
                return response.content
        return None
    except:
        return None
