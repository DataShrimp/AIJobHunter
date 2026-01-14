---
name: index-sync
description: 同步 data/index.md 索引与机会/沟通文件的状态。当创建新机会、更新状态、添加沟通记录或生成输出时自动调用。
allowed-tools: Read, Write, Glob
---

# Index Sync Skill

## 功能

自动同步 `data/index.md` 索引文件，确保与 Opportunity 和 Communication 文件保持一致。

## 触发时机

1. **创建新机会**：`/evaluate` 完成后
2. **状态更新**：机会状态变更时（待评估→已评估→面试中等）
3. **生成输出**：`/resume` 生成定制简历后
4. **添加沟通**：`/reply` 创建沟通记录后

## 同步规则

### 1. 从 Opportunity 同步到 index.md

读取 Opportunity 文件的元信息字段，更新 index.md 对应行：

| index.md 字段 | 来源                                  |
| ------------- | ------------------------------------- |
| ID            | 文件名（不含 .md）                    |
| 公司          | `- 公司:` 或 YAML `company`           |
| 职位          | `- 职位:` 或 YAML `position`          |
| 状态          | `- 状态:` 或 YAML `status` → 转为图标 |
| 机会文件      | 生成 Markdown 链接                    |

### 2. 状态图标映射

```yaml
待评估: ⏳待评估
已评估: 📋已评估
已投递: ✅已投递
面试中: 🎯面试中
Offer: 🎉Offer
已拒绝: ❌已拒绝
已接受: 🎉已接受
```

### 3. 输出目录关联

扫描 `output/` 目录，匹配公司名称，添加输出链接：
- 匹配规则：`output/{公司名}_*` 或 `output/{公司名}_{职位}_*`
- 如无匹配：显示 `-`

## 执行流程

```
1. 读取 data/index.md 当前内容
2. 扫描 data/opportunities/*.md 获取所有机会
3. 扫描 output/ 获取所有输出目录
4. 对比并更新：
   - 新增机会 → 添加到"活跃机会"表
   - 状态变更 → 更新状态列
   - 新增输出 → 添加输出目录链接
5. 写回 data/index.md
```

## 调用方式

### 手动调用

```
请同步 index.md 索引
```

### 自动调用（建议配置 Hook）

在以下命令完成后自动调用：
- `/evaluate` → PostToolUse: Write
- `/reply` → PostToolUse: Write
- `/resume` → PostToolUse: Write

## 输出格式

更新后的 index.md 表格行格式：

```markdown
| {ID} | {公司} | {职位} | {状态图标} | [机会](./opportunities/{ID}.md) | [输出](../output/{目录}/) |
```

## 注意事项

1. **不删除手动添加的行**：只更新/新增，不自动删除
2. **保留归档区**：只更新"活跃机会"表，不修改"已归档"区域
3. **冲突处理**：如检测到 index.md 被手动修改，提示用户确认后再更新
4. **备份机制**：更新前备份为 `index.md.backup`
