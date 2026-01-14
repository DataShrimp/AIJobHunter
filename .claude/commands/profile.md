---
description: 构建或更新个人画像和简历
allowed-tools: Read, Write, Edit, Agent
---

# /profile 命令

构建或更新你的个人职业画像（user_profile.md）和完整简历（master_resume.md）。

## 上下文

- 用户画像位置: @data/user_profile.md
- 完整简历位置: @data/master_resume.md
- 画像模板: @data/templates/user_profile.template.md
- 简历模板: @data/templates/master_resume.template.md
- CLAUDE.md位置: @.claude/CLAUDE.md

## 子命令

| 子命令            | 说明                             |
| ----------------- | -------------------------------- |
| `/profile`        | 智能路由，根据当前状态推荐下一步 |
| `/profile career` | 直接进入职业画像构建/更新        |
| `/profile resume` | 直接进入简历构建/更新            |
| `/profile status` | 查看当前画像和简历的完成状态     |

## 任务

使用 `profile-builder` agent 帮助用户构建或更新个人画像和简历。

### 智能路由逻辑

```
解析用户输入的参数: $ARGUMENTS

如果参数为空:
  1. 检查 user_profile.md 和 master_resume.md 状态
  2. 根据状态智能推荐:
     - 两者都不存在 → "建议先创建职业画像，再创建简历。要开始吗？"
     - 画像存在，简历不存在 → "你已有职业画像，接下来创建简历吧？"
     - 简历存在，画像不存在 → "你已有简历，建议创建职业画像来明确求职方向"
     - 两者都存在 → "你想更新哪个？1.职业画像 2.完整简历"

如果参数是 "career":
  → 进入画像构建/更新流程

如果参数是 "resume":
  → 进入简历构建/更新流程

如果参数是 "status":
  → 展示当前状态摘要
```

### 画像构建流程

1. **检查现有画像**
   - 读取 `data/user_profile.md`
   - 判断是首次创建还是增量更新

2. **执行画像构建/更新**
   - 首次创建：启动引导式提问流程
   - 增量更新：询问要更新的部分，保留未更新字段


### 简历构建流程

1. **检查现有简历**
   - 读取 `data/master_resume.md`
   - 判断是首次创建还是增量更新

2. **执行简历构建/更新**
   - 首次创建：分阶段引导（基本信息→教育→工作经历→技能→亮点）
   - 增量更新：询问要更新的部分（添加经历/修改经历/其他）

3. **保存简历**
   - 保存到 `data/master_resume.md`
   - 更新修改记录

## 使用示例

```
/profile              # 智能路由
/profile career       # 直接构建/更新画像
/profile resume       # 直接构建/更新简历
/profile status       # 查看状态
```

## 状态展示格式

```markdown
## 📊 个人资料状态

### 职业画像 (user_profile.md)
- 状态: ✅ 已创建 / ❌ 未创建
- 最后更新: YYYY-MM-DD
- 完整度: 基本信息✅ 职业目标✅ 成长维度✅ 红线条件✅ 偏好设置✅

### 完整简历 (master_resume.md)  
- 状态: ✅ 已创建 / ❌ 未创建
- 最后更新: YYYY-MM-DD
- 工作经历: X 段
- 项目经历: X 个
```
