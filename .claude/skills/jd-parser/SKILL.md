---
name: jd-parser
description: 解析职位描述(JD)，提取结构化信息。当需要分析JD内容、评估工作机会时使用。
allowed-tools: Read
---

# JD Parser Skill

## 功能

解析JD文本，提取结构化信息，包括关键要求、隐含偏好和潜在风险信号。

## 输入

JD原文文本（可以是纯文本或从链接复制的内容）

## 输出结构

```yaml
company: 公司名称
position: 职位名称
level: 职位级别（如：P6/P7、高级/资深、Manager等）
department: 所属部门（如有）
location: 工作地点
salary_range: 薪资范围（如有）

requirements:
  must_have:  # 必须满足的要求
    - requirement: 要求描述
      category: technical|soft_skill|experience|education
      keywords: [相关关键词]
  preferred:  # 优先/加分项
    - requirement: 要求描述
      category: technical|soft_skill|experience|education
      keywords: [相关关键词]

responsibilities:
  - 职责描述

benefits:
  - 福利描述

implied_preferences:
  - preference: 从措辞推断的隐含偏好
    evidence: 原文依据
    confidence: high|medium|low

potential_risks:
  - risk: 风险描述
    signal: 触发信号（原文关键词/表述）
    severity: high|medium|low
    explanation: 风险解读
```

## 解析规则

### 1. 要求分类规则

**必须要求识别关键词：**
- 明确词：必须、必备、要求、需要、需具备
- 强调词：精通、熟练掌握、X年以上经验
- 学历要求：本科及以上、硕士优先（作为必须）

**优先要求识别关键词：**
- 加分词：优先、加分、有...经验者优先、熟悉...者优先
- 弱化词：了解、接触过、有一定...经验

**类别判断：**
- `technical`: 技术栈、工具、框架、编程语言
- `soft_skill`: 沟通、协作、抗压、学习能力
- `experience`: 工作年限、行业经验、项目经验
- `education`: 学历、专业、证书

### 2. 隐含偏好识别规则

| 原文表述 | 隐含偏好 | 置信度 |
|---------|---------|--------|
| "快速迭代"、"敏捷开发" | 偏好适应快节奏、能快速交付的人 | high |
| "从0到1" | 偏好有创业精神、能独立开拓的人 | high |
| "技术驱动" | 偏好技术深度、对技术有追求的人 | medium |
| "业务导向" | 偏好理解业务、能权衡技术与业务的人 | medium |
| "扁平化" | 偏好主动沟通、不依赖层级推动的人 | medium |
| "年轻团队"、"活力" | 可能偏好年轻候选人 | low |
| "狼性"、"奋斗" | 偏好高强度工作意愿的人 | high |

### 3. 风险信号识别规则

| 信号关键词 | 风险类型 | 严重程度 | 解读 |
|-----------|---------|---------|------|
| "抗压能力强"、"能承受压力" | 工作强度 | medium | 可能加班较多或压力较大 |
| "弹性工作"（无明确说明） | 工作边界 | low | 可能意味着随时待命 |
| "快速发展"、"高速增长" | 稳定性 | medium | 业务可能不稳定，变化频繁 |
| "扁平化管理" | 职责边界 | low | 可能职责不清，需要承担额外工作 |
| "创业氛围"、"创业公司" | 稳定性 | medium | 可能资源有限，风险较高 |
| "996"、"大小周" | 工作时间 | high | 明确的加班制度 |
| "狼性文化"、"奋斗者" | 工作强度 | high | 高强度工作文化 |
| "能接受出差" | 工作方式 | medium | 可能频繁出差 |
| "服从安排"、"听从调配" | 自主性 | medium | 可能缺乏工作自主权 |
| 职位反复发布 | 团队稳定性 | high | 可能人员流动大 |
| 要求过于宽泛 | 职责不清 | medium | 可能什么都要做 |
| 薪资范围过大 | 薪资不确定 | medium | 实际薪资可能偏低 |

### 4. 职位级别推断规则

**技术岗位：**
- 初级/Junior：1-3年经验，基础技能要求
- 中级/Senior：3-5年经验，独立负责模块
- 高级/Staff：5-8年经验，技术方案设计
- 专家/Principal：8年以上，技术决策、架构设计
- 架构师：系统架构、技术规划

**管理岗位：**
- Team Lead：带小团队，仍有编码
- Manager：团队管理，少量编码
- Director：多团队管理，战略规划
- VP：部门负责人

## 使用示例

**输入：**
```
【职位】高级Java开发工程师
【公司】某互联网公司
【要求】
1. 本科及以上学历，计算机相关专业
2. 5年以上Java开发经验，精通Spring Boot
3. 熟悉分布式系统设计，有高并发经验者优先
4. 良好的沟通能力，抗压能力强
5. 有创业公司经验者优先
```

**输出：**
```yaml
company: 某互联网公司
position: 高级Java开发工程师
level: 高级/Senior
department: null
location: null
salary_range: null

requirements:
  must_have:
    - requirement: 本科及以上学历，计算机相关专业
      category: education
      keywords: [本科, 计算机]
    - requirement: 5年以上Java开发经验
      category: experience
      keywords: [5年, Java]
    - requirement: 精通Spring Boot
      category: technical
      keywords: [Spring Boot, 精通]
    - requirement: 良好的沟通能力
      category: soft_skill
      keywords: [沟通]
  preferred:
    - requirement: 熟悉分布式系统设计，有高并发经验
      category: technical
      keywords: [分布式, 高并发]
    - requirement: 有创业公司经验
      category: experience
      keywords: [创业公司]

responsibilities: []

benefits: []

implied_preferences:
  - preference: 偏好能承受工作压力的候选人
    evidence: "抗压能力强"
    confidence: high

potential_risks:
  - risk: 工作强度可能较大
    signal: "抗压能力强"
    severity: medium
    explanation: 明确要求抗压能力，暗示工作压力或加班可能较多
  - risk: 公司/业务稳定性存疑
    signal: "有创业公司经验者优先"
    severity: low
    explanation: 偏好创业经验可能意味着公司处于早期阶段或业务不稳定
```

## 注意事项

1. **信息缺失处理**：如果JD中缺少某些字段（如薪资、地点），输出中标记为 `null`，不要猜测
2. **保持客观**：风险信号是提醒而非定论，标注置信度和严重程度供用户判断
3. **保留原文**：在 `evidence` 和 `signal` 字段中保留原文表述，便于用户核实
4. **关键词提取**：提取的关键词用于后续匹配评分，应尽量精准
