# 🎯 Job Hunter - AI 求职助手

> 从"被动求职"到"主动狩猎"，让 AI 成为你的首席职业策略官

Job Hunter 是一个基于 Claude Code 的 AI 求职助手框架，帮助你系统化地管理求职过程：评估机会价值、优化沟通策略、定制简历材料。

## ✨ 核心特性

- **🔍 机会评估** - 智能解析 JD，多维度评分，识别红线风险
- **💬 沟通辅助** - 分析消息意图，提供多种回复策略
- **📝 简历定制** - 基于真实经历，针对性包装
- **📊 全程追踪** - 机会管理、沟通记录、状态追踪
- **🔒 隐私优先** - 所有数据本地存储，你完全掌控

## 🚀 快速开始

### 前提条件

- 已安装 [Claude Code](https://claude.ai/code)（Claude 官方 IDE 插件）
- 购买 Anthropic Pro或以上套餐；或者使用 DeepSeek、智谱、Kimi等国内接入替代方案并完成环境变量配置
- 熟悉基本的 Markdown 语法

### 安装

```bash
# 克隆仓库
git clone https://github.com/DataShrimp/AIJobHunter.git
cd AIJobHunter
```

### 初始化个人数据

在 Claude Code 中打开项目，运行 `/profile` 命令开始：

AI 会以对话方式引导你完成：

- **职业画像**：目标职位、成长维度优先级、红线条件、偏好设置
- **完整简历**：教育背景、工作经历（用 STAR 格式引导）、技能清单

> 💡 也可以从 `data/templates/` 复制模板手动填写，或参考 `data/examples/` 示例

## 📖 使用指南

### 四阶段求职狩猎

| 阶段        | 命令         | 说明           |
| ----------- | ------------ | -------------- |
| 1. 画像构建 | `/profile` | 构建职业画像和完整简历 |
| 2. 机会评估 | `/evaluate <JD>`    | 评估机会价值与匹配度（自动调研）   |
| 3. 沟通辅助 | `/reply <消息>`     | 回复策略与谈判建议                 |
| 4. 应战准备 | `/prepare [机会ID]` | 定制简历 + 面试准备 + 求职信       |

### 示例：评估一个机会

```
/evaluate

职位：高级后端工程师
公司：某科技公司
薪资：50-80万

职责：
1. 负责核心系统架构设计
2. 带领5人团队
...
```

### 示例：沟通辅助

```
/reply

HR消息：
"您好，看了您的简历很感兴趣。方便聊聊吗？
我们这边薪资范围是40-60万，可以谈。"
```

## 📁 目录结构

```
job-hunter/
├── .claude/                    # Claude 配置
│   ├── CLAUDE.md               # 项目上下文
│   ├── commands/               # 斜杠命令
│   ├── agents/                 # 子代理
│   └── skills/                 # 技能模块
├── data/
│   ├── templates/              # 数据模板
│   ├── examples/               # 示例数据
│   ├── user_profile.md         # 👤 你的个人画像
│   ├── master_resume.md        # 📋 你的完整简历
│   ├── opportunities/          # 📂 机会记录
│   └── communications/         # 💬 沟通记录
└── output/                     # 📤 生成的定制材料
```

## 🛠 演示与工具 (Demo & Tools)

### 1. JobHunter Web Demo Platform

已上线功能完备的 Web 演示平台，整合所有核心求职辅助功能（部分本地文件操作功能受限）：

- **📋 画像构建**：AI 对话引导，自动化生成职业画像与简历
- **🎯 机会评估**：一键解析 JD，输出多维评分与红线风险报告
- **💬 沟通辅助**：智能分析猎头/HR 消息意图，生成多种回复策略
- **🎙️ 模拟面试**：沉浸式面试练习，支持浏览器原生语音输入与 AI 语音播报

**启动方式**：

```bash
python scripts/demo/app.py
```

*访问地址：http://localhost:5000*

### 2. CLI 辅助工具

- `scripts/mock_interview_cli.py`: 高可靠终端模拟面试工具，支持 Markdown 实时渲染。
- `scripts/mock_interview_text.py`: 轻量级文本交互模式。

---

## 🔐 隐私说明

**你的数据完全由你掌控**：

- ✅ 所有个人数据存储在本地（`data/` 目录）
- ✅ `.gitignore` 已配置排除所有敏感文件
- ✅ 绝不会将个人数据上传到任何服务器
- ✅ 框架代码和个人数据完全分离

以下文件包含隐私数据，**请勿提交到公开仓库**：

- `data/user_profile.md`
- `data/master_resume.md`
- `data/opportunities/`
- `data/communications/`
- `output/`

## 🎨 自定义

### 添加自定义命令

在 `.claude/commands/` 目录下创建 `.md` 文件：

```markdown
---
description: 我的自定义命令
---

你的提示词内容...
```

### 调整评估维度

编辑 `.claude/CLAUDE.md` 中的成长维度权重和红线条件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

- 🐛 Bug 反馈
- 💡 功能建议
- 📝 文档改进
- 🌍 国际化翻译

## 📜 License

[Apache License 2.0](LICENSE) © 2026 Data Shrimp. 随意使用，但请保留原作者信息。

## 🙏 致谢

- [Claude Code](https://claude.ai/code) - AI开发和工作流工具

---

**祝你求职顺利，找到理想工作！** 🎉
