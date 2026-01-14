---
name: message-analyzer
description: 分析求职沟通消息，识别发送者类型和真实意图，生成回复建议。当需要分析HR、猎头或面试官消息时使用。
allowed-tools: Read
---

# Message Analyzer Skill

## 功能

分析求职过程中的沟通消息，识别发送者类型，解读表面意图和真实意图，提取关键信息，并在涉及谈判时提供上下文分析。

## 输入

- **message**: 消息文本（必需）
- **context**: 沟通上下文（可选）
  - opportunity_id: 关联的机会ID
  - previous_messages: 之前的沟通记录
  - stage: 当前求职阶段（initial_contact|screening|interview|offer|negotiation）

## 输出结构

```yaml
sender_type: hr|recruiter|tech_interviewer|business_interviewer|unknown
sender_confidence: high|medium|low

surface_intent: 表面意图描述
real_intent: 真实意图解读
intent_confidence: high|medium|low

tone_analysis:
  formality: formal|semi_formal|casual
  urgency: high|medium|low
  warmth: warm|neutral|cold
  power_dynamic: sender_dominant|balanced|receiver_favorable

key_points:
  - point: 关键信息点
    category: requirement|timeline|compensation|process|team|culture|other
    importance: high|medium|low

new_info:
  # 可更新到Opportunity的新信息
  salary_range: 薪资范围（如有）
  interview_rounds: 面试轮次（如有）
  team_size: 团队规模（如有）
  tech_stack: 技术栈（如有）
  timeline: 时间安排（如有）
  other: 其他重要信息

negotiation_context:  # 如果涉及谈判
  stage: initial|counter|final|closed
  topic: salary|benefits|start_date|role|other
  leverage_points:
    - point: 谈判筹码
      strength: strong|moderate|weak
  risk_factors:
    - factor: 风险因素
      severity: high|medium|low
  recommended_stance: aggressive|balanced|conservative

reply_suggestions:
  - strategy: 策略名称
    tone: 建议语气
    key_points: [回复要点]
    sample: 示例回复
    risk: 该策略的风险
    suitable_for: 适用场景
```

## 分析规则

### 1. 发送者类型识别规则

根据消息内容、措辞风格和关注点判断发送者类型。

#### HR（人力资源）

**识别特征：**
- 关注流程性问题：入职时间、薪资期望、离职原因
- 使用标准化话术：「请问您方便的面试时间」「您的期望薪资是多少」
- 涉及福利待遇：五险一金、年假、补贴
- 背景调查相关：前公司信息、证明人
- 签名/落款包含：HR、人事、招聘专员、HRBP

**典型话题：**
| 话题 | 示例表述 |
|------|---------|
| 薪资 | 「您目前的薪资结构是怎样的」「期望薪资范围」 |
| 入职 | 「最快什么时候可以入职」「需要多长时间交接」 |
| 流程 | 「接下来会安排技术面试」「面试流程大概是...」 |
| 福利 | 「我们的福利包括...」「年终奖一般是...」 |

#### 猎头（Recruiter）

**识别特征：**
- 主动推荐机会：「有个机会想和您聊聊」「觉得您很匹配」
- 提及多家公司或对比：「这家公司相比您现在的...」
- 市场信息分享：「目前市场上这个级别的薪资...」
- 强调保密性：「方便电话聊吗」「这个机会暂时保密」
- 签名包含：猎头、顾问、Consultant、猎头公司名

**典型话题：**
| 话题 | 示例表述 |
|------|---------|
| 机会推荐 | 「有个很匹配您背景的机会」「客户是一家...」 |
| 市场行情 | 「目前市场上...」「这个级别一般...」 |
| 职业建议 | 「从职业发展角度...」「建议您可以考虑...」 |
| 流程协调 | 「我来帮您协调面试时间」「客户那边的反馈是...」 |

#### 技术面试官（Tech Interviewer）

**识别特征：**
- 技术问题讨论：具体技术栈、架构设计、代码实现
- 项目细节追问：「这个项目中您具体负责哪部分」
- 技术深度探讨：「为什么选择这个方案」「有没有考虑过...」
- 技术术语密集：框架名、设计模式、算法名词
- 可能没有正式签名，或签名为技术职位

**典型话题：**
| 话题 | 示例表述 |
|------|---------|
| 技术栈 | 「你们用的是什么技术栈」「对XX框架熟悉吗」 |
| 架构 | 「系统架构是怎么设计的」「如何处理高并发」 |
| 项目 | 「这个项目最大的挑战是什么」「您在其中的角色」 |
| 问题解决 | 「遇到XX问题怎么处理」「有没有更好的方案」 |

#### 业务面试官（Business Interviewer）

**识别特征：**
- 关注业务理解：「对我们业务怎么看」「行业趋势」
- 团队协作问题：「如何与产品经理配合」「跨部门沟通」
- 管理风格相关：「您的管理理念」「如何带团队」
- 战略层面讨论：「部门规划」「业务方向」
- 职位较高：总监、VP、业务负责人

**典型话题：**
| 话题 | 示例表述 |
|------|---------|
| 业务理解 | 「对我们产品有什么看法」「行业竞争格局」 |
| 团队协作 | 「如何推动跨部门项目」「与非技术人员沟通」 |
| 管理 | 「带过多大的团队」「如何处理团队冲突」 |
| 规划 | 「未来3年的职业规划」「对部门发展的建议」 |

### 2. 意图解读规则

#### 表面意图 vs 真实意图映射

| 表面表述 | 可能的真实意图 | 置信度 |
|---------|---------------|--------|
| 「您的期望薪资是多少」 | 试探薪资底线，为后续谈判做准备 | high |
| 「方便电话聊一下吗」 | 有敏感信息不便文字沟通，或想更深入了解 | medium |
| 「我们还在看其他候选人」 | 施压/降低期望，或确实在对比 | medium |
| 「领导很认可您」 | 释放积极信号，可能进入offer阶段 | high |
| 「薪资可以再谈」 | 有谈判空间，但可能有限 | medium |
| 「这个职位要求比较高」 | 可能在压价，或确实有顾虑 | medium |
| 「您还有其他offer吗」 | 评估紧迫性和竞争情况 | high |
| 「需要和领导再确认」 | 可能是拖延，或确实需要审批 | low |
| 「我们的预算有限」 | 压价信号，但可能有弹性 | medium |
| 「您什么时候能入职」 | 对您有兴趣，在评估时间匹配度 | high |

#### 隐含信号识别

**积极信号：**
- 主动介绍团队/项目细节
- 询问入职时间
- 提及「领导认可」「团队期待」
- 快速安排下一轮面试
- 主动提供公司/团队信息

**消极信号：**
- 回复延迟明显变长
- 措辞变得模糊或官方
- 反复强调「还在流程中」
- 不再主动提供信息
- 开始强调职位要求高

**中性但需注意：**
- 询问其他offer情况
- 反复确认某个技能点
- 提及「内部讨论」

### 3. 谈判上下文分析规则

#### 谈判阶段判断

| 阶段 | 特征 |
|------|------|
| **initial** | 首次提及薪资/条件，试探性询问 |
| **counter** | 双方已交换初始立场，正在协商 |
| **final** | 明确表示「最终offer」「最后的方案」 |
| **closed** | 已达成一致或明确拒绝 |

#### 谈判筹码评估

**强筹码（strong）：**
- 手握其他offer
- 稀缺技能/经验
- 对方明确表示急需
- 当前薪资已较高

**中等筹码（moderate）：**
- 经验匹配度高
- 面试表现获认可
- 市场行情支撑
- 有一定时间灵活性

**弱筹码（weak）：**
- 急需工作
- 经验有明显gap
- 无其他选择
- 薪资期望高于市场

#### 风险因素识别

| 风险因素 | 严重程度 | 说明 |
|---------|---------|------|
| 对方明确表示预算有限 | medium | 可能真的没空间 |
| 流程拖延超过2周 | medium | 可能在等其他候选人 |
| 反复压价 | high | 可能不尊重候选人价值 |
| 口头承诺但不落实 | high | 入职后可能有风险 |
| 要求立即决定 | medium | 施压策略，需谨慎 |

#### 谈判立场建议

| 立场 | 适用场景 |
|------|---------|
| **aggressive** | 筹码强、不急需这份工作、有明确底线 |
| **balanced** | 筹码中等、对机会有兴趣但有底线 |
| **conservative** | 筹码弱、非常想要这个机会、愿意妥协 |

### 4. 回复建议生成规则

每次分析必须生成 2-3 个不同策略的回复建议。

#### 回复策略类型

| 策略 | 特点 | 适用场景 |
|------|------|---------|
| **专业稳重** | 正式、礼貌、不卑不亢 | 大多数正式沟通 |
| **积极主动** | 展示热情、主动提供信息 | 对机会很感兴趣时 |
| **策略性模糊** | 不直接回答、保留空间 | 需要时间考虑或谈判时 |
| **坦诚直接** | 直接表达想法和顾虑 | 建立信任、澄清问题 |
| **委婉拒绝** | 礼貌但明确表示不合适 | 不想继续但保持关系 |

#### 回复原则

1. **保持专业**：避免过度热情或卑微
2. **体现价值**：展示专业能力和独特价值
3. **留有余地**：除非必要，不把话说死
4. **信息对等**：不要单方面透露太多信息
5. **推进目标**：每次回复都应推动求职进程

### 5. 特殊场景处理

#### 薪资谈判场景

**输入信号：** 涉及薪资、待遇、package等话题

**额外输出：**
```yaml
salary_negotiation:
  current_offer: 对方提出的薪资（如有）
  market_reference: 市场参考范围
  negotiation_room: 预估谈判空间
  tactics:
    - tactic: 谈判策略
      script: 话术模板
      risk: 风险说明
```

#### 面试准备场景

**输入信号：** 即将进行面试、电话沟通

**额外输出：**
```yaml
interview_prep:
  likely_topics: [可能的话题]
  questions_to_ask: [建议反问的问题]
  points_to_emphasize: [需要强调的点]
  potential_concerns: [对方可能的顾虑]
```

#### 反向面试问题生成

当用户准备进行电话或视频沟通时，生成反向面试问题清单。

**必须覆盖的维度：**

| 维度 | 问题示例 |
|------|---------|
| **团队技术实践** | 「团队的技术栈是怎样的？」「代码review流程是怎样的？」「如何处理技术债务？」 |
| **管理风格** | 「团队的决策方式是怎样的？」「如何评估绩效？」「1on1的频率？」 |
| **业务发展** | 「这个产品/业务的发展规划是什么？」「团队未来一年的重点是什么？」 |
| **团队文化** | 「团队的工作节奏是怎样的？」「如何平衡工作和生活？」 |
| **成长空间** | 「这个职位的晋升路径是怎样的？」「有哪些学习和成长机会？」 |

## 使用示例

**输入：**
```
消息：您好，我是XX公司的HR小王。看了您的简历，觉得和我们高级后端工程师的职位很匹配。
方便的话，想先电话简单聊一下，了解您的求职意向和期望薪资。您明天下午有时间吗？
```

**输出：**
```yaml
sender_type: hr
sender_confidence: high

surface_intent: 邀请电话沟通，了解求职意向和薪资期望
real_intent: 初步筛选候选人，评估薪资匹配度，为后续流程做准备
intent_confidence: high

tone_analysis:
  formality: semi_formal
  urgency: medium
  warmth: warm
  power_dynamic: balanced

key_points:
  - point: 职位匹配度认可
    category: process
    importance: high
  - point: 希望电话沟通
    category: process
    importance: medium
  - point: 关注薪资期望
    category: compensation
    importance: high
  - point: 时间安排明天下午
    category: timeline
    importance: medium

new_info:
  contact_person: HR小王
  position: 高级后端工程师
  next_step: 电话初筛

negotiation_context:
  stage: initial
  topic: salary
  leverage_points:
    - point: 对方主动联系，表示匹配度高
      strength: moderate
  risk_factors:
    - factor: 电话中可能被追问具体薪资数字
      severity: medium
  recommended_stance: balanced

reply_suggestions:
  - strategy: 专业稳重
    tone: 正式、礼貌
    key_points:
      - 感谢关注
      - 确认时间
      - 不主动提薪资
    sample: |
      王老师您好，感谢您的关注。明天下午可以，请问几点方便？
      我对这个职位很感兴趣，期待和您进一步沟通。
    risk: 较为保守，可能显得不够热情
    suitable_for: 大多数情况

  - strategy: 积极主动
    tone: 热情、开放
    key_points:
      - 表达兴趣
      - 主动提供信息
      - 确认时间
    sample: |
      王老师您好！非常感谢您的联系，我对贵司的这个职位很感兴趣。
      明天下午2点后都可以，您看哪个时间方便？
      期待和您详细聊聊这个机会。
    risk: 可能在薪资谈判中处于被动
    suitable_for: 对机会非常感兴趣时

  - strategy: 策略性准备
    tone: 专业、有准备
    key_points:
      - 确认时间
      - 提前了解信息
      - 为薪资问题做准备
    sample: |
      王老师您好，感谢您的关注。明天下午3点可以吗？
      方便的话，能否先发一下职位的详细JD？
      我想提前了解一下，这样沟通会更高效。
    risk: 可能显得过于谨慎
    suitable_for: 想要更多信息再决定时
```

## 注意事项

1. **上下文重要**：如果有之前的沟通记录，需要结合上下文分析
2. **不要过度解读**：意图解读标注置信度，低置信度的解读仅供参考
3. **回复多样性**：提供的回复建议应该有明显的策略差异
4. **保持专业**：回复建议避免卑微或过度热情的表达
5. **信息提取**：new_info 字段用于更新 Opportunity，确保提取准确
