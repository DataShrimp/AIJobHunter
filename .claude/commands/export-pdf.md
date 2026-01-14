---
description: 简历转PDF
argument-hint: <简历文件路径>
allowed-tools: Read, Bash
---

# /export-pdf 命令

将 Markdown 格式的简历美化并导出为专业 PDF 文件。

## 功能特点

- **专业排版**：采用思源字体，深蓝配色方案
- **重点突出**：核心能力、关键成果用视觉样式强调
- **打印友好**：A4 纸张适配，适合直接打印

## 使用方法

```
/export-pdf output/<目标目录>/resume.md
```

## 参数

- `$ARGUMENTS` - 简历 Markdown 文件路径（必需）

## 工作流程

1. **验证文件**
   - 检查输入文件是否存在
   - 确认为 Markdown 格式

2. **执行转换**
   ```bash
   python3 .claude/skills/resume-pdf-exporter/scripts/resume_to_pdf.py <文件路径>
   ```

3. **返回结果**
   - 报告生成的 PDF 文件位置
   - 如有问题，提供 HTML 预览方案

## 输出

- PDF 文件：与输入文件同目录，同名 `.pdf` 后缀
- 备选：HTML 文件（可用于手动打印）

## 示例

```
/export-pdf output/<公司名>_<职位>/resume.md

# 输出：
# ✅ PDF 已生成：output/<公司名>_<职位>/resume.pdf
```

## 依赖

- Python 3.8+
- Google Chrome（推荐，自动检测）
- 或 WeasyPrint（备选：`pip install weasyprint`）

## 相关 Skill

- `resume-pdf-exporter`：完整的样式规范和技术细节

