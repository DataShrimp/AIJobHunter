# JobHunter Demo Platform

🎯 用于比赛展示的 Web Demo 界面

## 快速启动

```bash
cd /Users/xu/Workplace/JobHunter
python scripts/demo/app.py
```

然后访问：**http://localhost:5000**

## 功能模块

| 标签   | 功能     | 说明                |
| ------ | -------- | ------------------- |
| 🎯 评估 | 机会评估 | 粘贴 JD → 多维评分  |
| 🎙️ 面试 | 模拟面试 | AI 对话 + 语音播放  |
| 💬 沟通 | 回复辅助 | 意图分析 + 策略生成 |

## 环境要求

- Python 3.8+
- Flask
- `.env` 中配置 LLM 和 Coze API Key

## 文件结构

```
scripts/demo/
├── app.py          # Flask 主程序
├── agents.py       # LLM/API 封装
├── templates/
│   └── index.html  # 单页应用
└── static/
    └── style.css   # 深色主题样式
```
