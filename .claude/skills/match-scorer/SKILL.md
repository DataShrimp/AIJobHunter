---
name: match-scorer
description: 计算机会与用户画像的匹配度评分。当需要评估机会匹配度、判断职位是否值得投入时使用。
allowed-tools: Read
---

# Match Scorer Skill

## 功能

基于用户画像（UserProfile）和解析后的JD（ParsedJD）计算机会匹配度，输出四维评分、红线检查结果和推荐程度。

## 输入

- **UserProfile**: 用户画像（来自 `data/user_profile.md`）
  - 成长维度优先级（1-5分）
  - 红线条件列表
  - 偏好设置
- **ParsedJD**: 解析后的JD（来自 jd-parser skill 输出）
  - 职位要求（must_have / preferred）
  - 潜在风险（potential_risks）
  - 隐含偏好（implied_preferences）

## 输出结构

```yaml
overall_score: 0-100        # 综合评分
growth_score: 0-100         # 成长潜力评分
risk_score: 0-100           # 风险评分（越低越好）
match_score: 0-100          # 技能匹配度评分

red_line_violations:        # 红线触碰列表
  - red_line: 用户定义的红线条件
    trigger: JD中触发该红线的内容
    severity: critical      # 红线触碰始终为 critical

score_breakdown:            # 评分明细
  growth:
    - dimension: 维度名称
      user_priority: 用户优先级(1-5)
      weight: 计算权重(%)
      opportunity_score: 该机会在此维度的得分(0-100)
      weighted_score: 加权后得分
      reason: 评分理由
  risk:
    - risk_type: 风险类型
      penalty: 扣分值
      source: 风险来源
  match:
    - requirement: 要求描述
      type: must_have|preferred
      matched: true|false
      score: 得分
      evidence: 匹配依据

recommendation: 强烈推荐|推荐|谨慎考虑|不推荐
reasoning: 综合评分理由
```

## 评分规则

### 1. 成长潜力评分 (growth_score)

按用户的 Growth_Dimension 优先级进行加权评分。

**权重分配规则：**

| 用户优先级 | 权重 |
|-----------|------|
| 5 (最高) | 30% |
| 4 | 25% |
| 3 | 20% |
| 2 | 15% |
| 1 (最低) | 10% |

**各维度评估标准：**

#### 技术深度
| 得分区间 | 判断依据 |
|---------|---------|
| 80-100 | 明确要求技术攻坚、架构设计、技术创新；有技术挑战性项目 |
| 60-79 | 有一定技术深度要求，但非核心职责 |
| 40-59 | 技术要求常规，以业务开发为主 |
| 20-39 | 技术要求较低，偏维护或简单开发 |
| 0-19 | 几乎无技术深度要求 |

#### 管理幅度
| 得分区间 | 判断依据 |
|---------|---------|
| 80-100 | 明确带团队职责，管理5人以上；或有明确晋升管理路径 |
| 60-79 | 有带人机会或项目负责人角色 |
| 40-59 | 可能有mentor职责，但非正式管理 |
| 20-39 | 纯IC角色，无管理相关 |
| 0-19 | 明确排斥管理职责 |

#### 业务复杂度
| 得分区间 | 判断依据 |
|---------|---------|
| 80-100 | 核心业务线、复杂业务场景、跨部门协作 |
| 60-79 | 重要业务模块，有一定复杂度 |
| 40-59 | 常规业务开发 |
| 20-39 | 边缘业务或工具类项目 |
| 0-19 | 业务简单或与业务脱节 |

#### 行业影响力
| 得分区间 | 判断依据 |
|---------|---------|
| 80-100 | 行业头部公司、明星产品、技术输出机会 |
| 60-79 | 知名公司或有一定行业地位 |
| 40-59 | 普通公司，行业影响力一般 |
| 20-39 | 小公司或行业边缘 |
| 0-19 | 无行业影响力可言 |

**计算公式：**
```
growth_score = Σ(dimension_score × weight)
```

### 2. 风险评分 (risk_score)

风险评分从0开始累加，越低越好。

**风险扣分规则：**

| 风险严重程度 | 扣分值 | 示例 |
|-------------|--------|------|
| high | +20分 | 996、狼性文化、明确高强度 |
| medium | +12分 | 抗压能力强、快速发展、频繁出差 |
| low | +5分 | 扁平化管理、弹性工作（无明确说明） |

**风险类型映射：**

| 风险信号 | 风险类型 | 默认严重程度 |
|---------|---------|-------------|
| 996、大小周 | 工作时间 | high |
| 狼性文化、奋斗者 | 工作强度 | high |
| 抗压能力强 | 工作强度 | medium |
| 快速发展、高速增长 | 稳定性 | medium |
| 创业公司、创业氛围 | 稳定性 | medium |
| 能接受出差 | 工作方式 | medium |
| 扁平化管理 | 职责边界 | low |
| 弹性工作 | 工作边界 | low |

**计算公式：**
```
risk_score = min(100, Σ(risk_penalty))
```

### 3. 匹配度评分 (match_score)

基于用户能力与JD要求的匹配程度。

**匹配得分规则：**

| 匹配类型 | 得分 |
|---------|------|
| must_have 要求完全匹配 | +10分/项 |
| must_have 要求部分匹配 | +5分/项 |
| must_have 要求不匹配 | +0分/项 |
| preferred 要求匹配 | +5分/项 |
| 经验年限匹配 | +20分 |
| 经验年限接近（±2年） | +10分 |
| 学历匹配 | +10分 |

**计算公式：**
```
match_score = min(100, total_match_points)
```

**注意：** 如果 must_have 要求有超过50%不匹配，match_score 上限为60分。

### 4. 综合评分 (overall_score)

**计算公式：**
```
overall_score = growth_score × 0.4 + (100 - risk_score) × 0.3 + match_score × 0.3
```

**红线触碰处理：**
- 如果存在任何 red_line_violations，overall_score 直接设为 0
- 但仍需输出各维度评分供参考

### 5. 红线检测逻辑

红线检测是最高优先级的判断，任何红线触碰都会导致机会被标记为"不推荐"。

**检测流程：**

1. 遍历用户定义的每条红线条件
2. 在 ParsedJD 的以下字段中搜索匹配：
   - `requirements.must_have`
   - `requirements.preferred`
   - `responsibilities`
   - `potential_risks`
   - `implied_preferences`
3. 使用语义匹配（非精确字符串匹配）判断是否触碰

**常见红线类型及检测规则：**

| 红线类型 | 检测关键词/信号 |
|---------|----------------|
| 加班相关 | 996、大小周、弹性工作时间、随时待命 |
| 出差相关 | 频繁出差、长期驻场、异地工作 |
| 薪资相关 | 薪资低于期望、无明确薪资范围 |
| 地点相关 | 工作地点不符、需要relocate |
| 行业相关 | 特定行业排除（如博彩、P2P） |
| 公司规模 | 小于N人的公司 |
| 稳定性 | 创业早期、融资阶段不明 |

**输出格式：**
```yaml
red_line_violations:
  - red_line: "不接受996工作制"
    trigger: "JD中提到'弹性工作时间，能适应项目紧急情况'"
    severity: critical
```

### 6. 推荐程度判断标准

基于 overall_score 和 red_line_violations 综合判断：

| 推荐程度 | 条件 |
|---------|------|
| **不推荐** | 存在 red_line_violations，或 overall_score < 40 |
| **谨慎考虑** | overall_score 40-59，或 risk_score > 50 |
| **推荐** | overall_score 60-79，且 risk_score ≤ 50 |
| **强烈推荐** | overall_score ≥ 80，且 risk_score ≤ 30，且无 red_line_violations |

## 使用示例

**输入：**

UserProfile（摘要）:
```yaml
growth_dimensions:
  技术深度: 5
  管理幅度: 2
  业务复杂度: 4
  行业影响力: 3
red_lines:
  - 不接受996工作制
  - 不接受频繁出差
```

ParsedJD（摘要）:
```yaml
company: 某科技公司
position: 高级后端工程师
level: P7
requirements:
  must_have:
    - requirement: 5年以上Java开发经验
      category: experience
    - requirement: 精通分布式系统设计
      category: technical
  preferred:
    - requirement: 有大规模系统架构经验
      category: technical
potential_risks:
  - risk: 工作强度可能较大
    signal: "抗压能力强"
    severity: medium
```

**输出：**

```yaml
overall_score: 72
growth_score: 78
risk_score: 12
match_score: 75

red_line_violations: []

score_breakdown:
  growth:
    - dimension: 技术深度
      user_priority: 5
      weight: 30%
      opportunity_score: 85
      weighted_score: 25.5
      reason: JD强调分布式系统设计和架构能力，技术深度要求高
    - dimension: 业务复杂度
      user_priority: 4
      weight: 25%
      opportunity_score: 70
      weighted_score: 17.5
      reason: 后端核心系统，业务复杂度中等偏上
    - dimension: 行业影响力
      user_priority: 3
      weight: 20%
      opportunity_score: 75
      weighted_score: 15
      reason: 科技公司，有一定行业地位
    - dimension: 管理幅度
      user_priority: 2
      weight: 15%
      opportunity_score: 30
      weighted_score: 4.5
      reason: IC角色，无明确管理职责
  risk:
    - risk_type: 工作强度
      penalty: 12
      source: "抗压能力强"
  match:
    - requirement: 5年以上Java开发经验
      type: must_have
      matched: true
      score: 10
      evidence: 用户有6年Java经验
    - requirement: 精通分布式系统设计
      type: must_have
      matched: true
      score: 10
      evidence: 用户有相关项目经验

recommendation: 推荐
reasoning: |
  该机会在技术深度方面契合度高（用户最看重的维度），
  业务复杂度也符合期望。风险较低，仅有轻微的工作强度担忧。
  技能匹配度良好，建议进一步了解团队和项目细节。
```

## 注意事项

1. **红线优先**：红线检测必须在所有评分之前完成，任何红线触碰都应立即标记
2. **权重归一化**：如果用户的成长维度优先级不完整，需要重新归一化权重
3. **保守评估**：在信息不足时，风险评分应偏保守（宁可高估风险）
4. **理由透明**：每个评分都必须给出明确理由，便于用户理解和质疑
5. **动态调整**：如果用户反馈评分不准确，应记录并调整评分规则
