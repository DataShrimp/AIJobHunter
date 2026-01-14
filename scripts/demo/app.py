#!/usr/bin/env python3
"""
🎯 JobHunter Demo Platform
用于比赛展示的 Web 界面，整合所有核心功能

启动方式：
  python scripts/demo/app.py

访问地址：
  http://localhost:5000
"""

import os
import sys
from pathlib import Path

# 添加当前目录到路径
DEMO_DIR = Path(__file__).parent
sys.path.insert(0, str(DEMO_DIR))

# 添加项目根目录到路径
PROJECT_ROOT = DEMO_DIR.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass

from flask import Flask, render_template, request, jsonify, Response
from agents import (
    get_llm_client,
    evaluate_opportunity,
    interview_chat,
    profile_chat,
    reply_analysis,
    synthesize_speech
)

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

# 全局 LLM 客户端
llm_client = None

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/api/profile', methods=['POST'])
def api_profile():
    """画像构建 API"""
    data = request.json
    message = data.get('message', '')
    history = data.get('history', [])
    
    try:
        response = profile_chat(llm_client, message, history)
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/evaluate', methods=['POST'])
def api_evaluate():
    """机会评估 API"""
    data = request.json
    jd_text = data.get('jd', '')
    
    if not jd_text.strip():
        return jsonify({'error': '请输入 JD 内容'}), 400
    
    try:
        result = evaluate_opportunity(llm_client, jd_text)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interview', methods=['POST'])
def api_interview():
    """模拟面试 API"""
    data = request.json
    message = data.get('message', '')
    history = data.get('history', [])
    
    try:
        response = interview_chat(llm_client, message, history)
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reply', methods=['POST'])
def api_reply():
    """沟通辅助 API"""
    data = request.json
    message = data.get('message', '')
    
    if not message.strip():
        return jsonify({'error': '请输入消息内容'}), 400
    
    try:
        result = reply_analysis(llm_client, message)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/speech', methods=['POST'])
def api_speech():
    """语音合成 API"""
    data = request.json
    text = data.get('text', '')
    
    if not text.strip():
        return jsonify({'error': '文本为空'}), 400
    
    try:
        audio_data = synthesize_speech(text)
        if audio_data:
            return Response(audio_data, mimetype='audio/mpeg')
        # 语音合成失败时返回 204 No Content，前端会静默处理
        print(f"⚠️ 语音合成返回空数据，可能是 COZE_API_KEY 未配置")
        return '', 204
    except Exception as e:
        print(f"❌ 语音合成异常: {e}")
        return '', 204

def main():
    global llm_client
    
    print("""
╔═══════════════════════════════════════════════════════════════╗
║         🎯 JobHunter Demo Platform                            ║
║                                                               ║
║   访问地址: http://localhost:5000                              ║
║   按 Ctrl+C 停止服务                                           ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    
    # 初始化 LLM 客户端
    llm_client = get_llm_client()
    
    # 启动服务
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == '__main__':
    main()
