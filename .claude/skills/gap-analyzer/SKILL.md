---
name: gap-analyzer
description: 分析用户能力与职位要求的差距，识别真实缺口并提供补救建议。当需要进行差距分析、评估能力匹配度时使用。
allowed-tools: Read
---

# Gap Analyzer Skill

## 功能

分析用户当前能力与目标职位要求之间的差距，识别真实缺口，提供表达优化建议和补救方案。

**核心原则：诚实为本**
- 必须如实指出用户确实不具备的能力（honest_gaps）
- 严禁为了"包装"而编造不存在的经历
- 表达优化仅限于对已有经验的更好描述

## 输入

- **UserProfile**: 用户画像（来自 `data/user_profile.md`）
- **ParsedJD**: 解析后的JD（来自 jd-parser skill 输出）
- **MasterResume**: 完整简历（来自 `data/master_resume.md`，可选但推荐）

## 输出结构

```yaml
summary:
  total_requirements: 要求总数
  fully_matched: 完全匹配数
  partially_matched: 部分匹配数
  not_matched: 不匹配数
  critical_gaps: 关键缺口数

gaps:
  - requirement: 要求描述
    category: technical|soft_skill|experience|education
    type: must_have|preferred
    current_level: 当前水平描述
    required_level: 要求水平描述
    match_status: full|partial|none
    severity: critical|moderate|minor
    evidence: 判断依据（引用简历或画像中的具体内容）

suggestions:
  - gap: 对应的差距描述
    priority: high|medium|low
    action: 建议行动
    timeline: 建议时间（如：1周、1个月、3个月）
    resources: 推荐资源（课程、书籍、项目等）
    effort: 预估投入（如：每周5小时）

packaging_advice:
  - original: 简历中的原始表述
    optimized: 优化后的表述
    reason: 优化理由
    keywords_added: [新增的JD关键词]

honest_gaps:
  - gap: 真实缺口描述
    requirement: 对应的JD要求
    severity: critical|moderate
    mitigation: 面试时如何应对（如实说明 + 学习计划）
    learning_path: 如果想补足，需要的学习路径
```

## 分析规则

### 1. 差距识别流程

```
1. 遍历 ParsedJD 中的所有要求（must_have + preferred）
2. 对每个要求，在 MasterResume 和 UserProfile 中搜索匹配证据
3. 根据匹配程度判断 match_status
4. 根据要求类型和匹配程度判断 severity
5. 生成对应的建议和优化方案
```

### 2. 匹配状态判断规则

| match_status | 判断标准 |
|--------------|---------|
| **full** | 简历中有明确的相关经验，且水平达到或超过要求 |
| **partial** | 有相关经验但水平不足，或有类似但不完全匹配的经验 |
| **none** | 简历中无任何相关经验或技能 |

### 3. 严重程度判断规则

| severity | 条件 | 说明 |
|----------|------|------|
| **critical** | must_have + none | 核心要求完全不匹配，可能直接被筛掉 |
| **critical** | must_have + partial（关键技术） | 核心技术要求明显不足 |
| **moderate** | must_have + partial | 有基础但需要加强 |
| **moderate** | preferred + none | 加分项缺失，影响竞争力 |
| **minor** | preferred + partial | 有相关经验，可优化表达 |
| **minor** | full（但表达不佳） | 匹配但简历表述可改进 |

### 4. 表达优化规则

**优化原则：**
- 只能基于真实经历进行重新表述
- 使用JD中的关键词替换同义词
- 量化成果（如果有数据支撑）
- 突出与JD相关的部分

**常见优化模式：**

| 原始表述 | 优化方向 | 示例 |
|---------|---------|------|
| 泛泛描述 | 具体化 + 量化 | "负责后端开发" → "负责核心交易系统后端开发，日均处理100万+订单" |
| 技术罗列 | 场景化 | "熟悉Redis" → "使用Redis实现分布式缓存，QPS提升3倍" |
| 职责描述 | 成果导向 | "参与系统优化" → "主导性能优化，接口响应时间从500ms降至50ms" |
| 缺少关键词 | 添加JD关键词 | 根据JD要求添加匹配的技术术语 |

### 5. 诚实缺口处理规则

**必须列入 honest_gaps 的情况：**
- 核心技术栈完全没有经验（如要求Go但只会Java）
- 经验年限明显不足（如要求5年但只有2年）
- 特定领域经验缺失（如要求金融行业但无相关背景）
- 学历/证书硬性要求不满足

**honest_gaps 的应对建议：**

| 缺口类型 | 面试应对策略 |
|---------|-------------|
| 技术栈不匹配 | 强调学习能力 + 展示快速上手的案例 + 说明学习计划 |
| 经验年限不足 | 强调项目复杂度和成长速度 + 展示超出年限的能力 |
| 行业经验缺失 | 强调可迁移的通用能力 + 展示快速理解业务的能力 |
| 学历不符 | 如果是硬性要求，建议慎重投递；如果是优先项，强调实际能力 |

### 6. 建议优先级规则

| priority | 条件 |
|----------|------|
| **high** | critical severity 的差距，或面试前必须准备的内容 |
| **medium** | moderate severity 的差距，或能显著提升竞争力的改进 |
| **low** | minor severity 的差距，或锦上添花的优化 |

## 使用示例

**输入：**

ParsedJD（摘要）:
```yaml
requirements:
  must_have:
    - requirement: 5年以上Java开发经验
      category: experience
    - requirement: 精通Spring Boot和微服务架构
      category: technical
    - requirement: 有高并发系统设计经验
      category: technical
  preferred:
    - requirement: 有Kubernetes容器化部署经验
      category: technical
    - requirement: 有团队管理经验
      category: experience
```

MasterResume（摘要）:
```yaml
experience: 4年Java开发
skills:
  - Spring Boot（3年项目经验）
  - 微服务架构（参与过2个微服务项目）
  - MySQL、Redis
projects:
  - 电商订单系统（日订单10万+）
```

**输出：**

```yaml
summary:
  total_requirements: 5
  fully_matched: 1
  partially_matched: 3
  not_matched: 1
  critical_gaps: 1

gaps:
  - requirement: 5年以上Java开发经验
    category: experience
    type: must_have
    current_level: 4年Java开发经验
    required_level: 5年以上
    match_status: partial
    severity: moderate
    evidence: 简历显示4年Java开发经验，差1年

  - requirement: 精通Spring Boot和微服务架构
    category: technical
    type: must_have
    current_level: 3年Spring Boot经验，参与过微服务项目
    required_level: 精通级别
    match_status: partial
    severity: moderate
    evidence: 有实际项目经验，但"精通"需要更深入的架构设计能力

  - requirement: 有高并发系统设计经验
    category: technical
    type: must_have
    current_level: 日订单10万+系统经验
    required_level: 高并发系统设计
    match_status: partial
    severity: moderate
    evidence: 有一定并发处理经验，但10万订单/日的并发量相对有限

  - requirement: 有Kubernetes容器化部署经验
    category: technical
    type: preferred
    current_level: 无相关经验
    required_level: 有实际使用经验
    match_status: none
    severity: moderate
    evidence: 简历中未提及容器化相关技术

  - requirement: 有团队管理经验
    category: experience
    type: preferred
    current_level: 无管理经验
    required_level: 有团队管理经验
    match_status: none
    severity: minor
    evidence: 简历中未提及管理相关经历

suggestions:
  - gap: 经验年限差1年
    priority: medium
    action: 在简历中强调项目复杂度和成长速度，弱化年限
    timeline: 面试前
    resources: 准备2-3个能体现快速成长的案例
    effort: 2小时准备

  - gap: Spring Boot和微服务深度不足
    priority: high
    action: 复习微服务架构设计原则，准备架构相关问题的回答
    timeline: 1周内
    resources: 《微服务架构设计模式》、Spring Cloud官方文档
    effort: 每天2小时，持续1周

  - gap: 高并发经验有限
    priority: high
    action: 深入学习高并发设计，准备相关技术问题
    timeline: 1周内
    resources: 《高并发系统设计》、缓存/消息队列/分库分表专题
    effort: 每天2小时，持续1周

  - gap: 无Kubernetes经验
    priority: medium
    action: 快速学习K8s基础概念和常用命令
    timeline: 2周内
    resources: Kubernetes官方教程、Minikube本地实践
    effort: 每周5小时

packaging_advice:
  - original: 负责电商订单系统后端开发
    optimized: 负责电商核心订单系统后端架构设计与开发，支撑日均10万+订单处理，系统可用性99.9%
    reason: 添加"架构设计"关键词，量化业务规模和系统指标
    keywords_added: [架构设计, 高可用]

  - original: 熟悉Spring Boot
    optimized: 基于Spring Boot构建微服务架构，实现服务注册发现、配置中心、链路追踪等核心能力
    reason: 展示微服务架构的具体实践，呼应JD要求
    keywords_added: [微服务架构, 服务注册发现]

honest_gaps:
  - gap: 经验年限差1年（4年 vs 5年要求）
    requirement: 5年以上Java开发经验
    severity: moderate
    mitigation: |
      面试时如实说明4年经验，但强调：
      1. 项目复杂度高，成长速度快
      2. 独立负责过核心模块
      3. 技术深度不亚于5年经验者
    learning_path: 继续积累项目经验，1年后自然满足

  - gap: 无Kubernetes实际生产经验
    requirement: 有Kubernetes容器化部署经验（优先）
    severity: moderate
    mitigation: |
      面试时可以说：
      1. 了解K8s基本概念和架构
      2. 有Docker使用经验（如果有）
      3. 正在学习中，有本地实践经验
    learning_path: |
      1. 完成K8s官方教程（1周）
      2. 本地Minikube实践（1周）
      3. 尝试部署个人项目到K8s（2周）
```

## 注意事项

1. **诚实第一**：honest_gaps 是本 Skill 的核心价值，必须如实列出真实缺口
2. **证据支撑**：每个判断都需要引用简历或画像中的具体内容作为依据
3. **可操作性**：建议必须具体、可执行，包含时间和资源
4. **优化边界**：packaging_advice 只能优化表达，不能编造内容
5. **优先级清晰**：帮助用户聚焦最重要的改进点，避免信息过载

