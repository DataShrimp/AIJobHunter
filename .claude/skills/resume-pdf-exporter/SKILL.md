---
name: resume-pdf-exporter
description: 将 Markdown 简历美化并导出为专业 PDF 文件。当需要美化简历格式、生成 PDF 简历时使用。
allowed-tools: Read, Edit, Bash
---

# Resume PDF Exporter Skill

## 功能

将 Markdown 格式的简历转换为精美专业的 PDF 文件：

- **简洁大方的设计**：专业的排版布局和配色方案
- **重点信息突出**：关键信息使用视觉强调
- **适合打印**：A4 纸张适配，打印友好
- **中文优化**：使用思源字体，完美支持中文排版

## 输入

- **InputFile**: Markdown 简历文件路径
- **OutputPath**: 可选，输出 PDF 路径（默认同目录同名 .pdf）

## 设计规范

### 整体风格

| 属性 | 规范                                             |
| ---- | ------------------------------------------------ |
| 色调 | 专业蓝（#1e3a5f）为主色，强调蓝（#2563eb）为点缀 |
| 字体 | 思源黑体（正文）+ 思源宋体（标题）               |
| 布局 | A4 纸张，上下 12mm 左右 15mm 边距                |
| 行距 | 1.65 倍行高，段落间距适中                        |

### 分区设计

- **头部**：标题 26pt 宋体居中，联系方式 10.5pt，底部 3px 分隔线
- **章节标题（h2）**：左侧 4px 强调色边条，渐变背景
- **子标题（h3）**：前缀 ▸ 箭头，16px 左缩进
- **内容区域**：时间标签样式，列表圆点强调色

## 使用方法

### 命令行

```bash
# 生成 PDF
python .claude/skills/resume-pdf-exporter/scripts/resume_to_pdf.py <input.md>

# 仅生成 HTML 预览
python .claude/skills/resume-pdf-exporter/scripts/resume_to_pdf.py <input.md> --html-only

# 保留中间 HTML 文件
python .claude/skills/resume-pdf-exporter/scripts/resume_to_pdf.py <input.md> --keep-html
```

### Claude 对话

```
请将 output/<目标目录>/resume.md 转换为 PDF
```

## 工作流程

1. **读取 Markdown 简历** - 解析输入文件，读取内容
2. **应用美化模板** - Markdown → HTML，注入 CSS 样式
3. **生成 PDF** - Chrome Headless 渲染（或 WeasyPrint 备选）
4. **输出结果** - 生成 PDF 到指定位置

## 脚本

脚本位置: `.claude/skills/resume-pdf-exporter/scripts/resume_to_pdf.py`

### 依赖

- Python 3.8+
- markdown 库（自动安装）
- Chrome 浏览器（推荐）或 WeasyPrint

## 示例

### 输入（Markdown）

```markdown
<center style="font-size: 28px;">个人简历</center>

<center>姓名 | 性别 | 📞 手机号码 | 📧 邮箱地址 </center>

---

## 求职意向

**目标职位** | 方向A / 方向B

---

## 核心能力

- **能力一**：相关描述
- **能力二**：相关描述
```

### 输出效果

```
┌─────────────────────────────────────────────┐
│                  个 人 简 历                  │
│     📞 手机号码 | 📧 邮箱地址                   │
├─────────────────────────────────────────────┤
│ ▎求职意向                                     │
│ ─────────────────────────────                │
│   目标职位 | 方向A / 方向B                    │
│                                              │
│ ▎核心能力                                     │
│ ─────────────────────────────                │
│   ┌─────────┐ ┌─────────┐                   │
│   │ 能力一  │ │ 能力二  │                    │
│   └─────────┘ └─────────┘                   │
└─────────────────────────────────────────────┘
```

## 故障排除

### PDF 生成失败

1. 检查 Chrome：`/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version`
2. 使用 HTML 预览：添加 `--html-only` 参数
3. 手动打印：在 Chrome 中打开 HTML，Cmd+P 另存为 PDF

### 字体显示异常

确保网络可访问 Google Fonts，或本地安装 Noto Sans SC 字体。

## 注意事项

1. **简历结构**：h2 用于章节标题，h3 用于公司/学校名称
2. **最佳实践**：简历控制在 1-2 页，使用数字量化成就
3. **PDF 尺寸**：输出 A4 格式，建议先预览 HTML 版本
