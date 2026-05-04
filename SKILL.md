---
name: reg_policy_weekly_report_weekly_briefing
description: >-
  根据用户确认纳入范围的周度监管政策清单，检索官网正式原文，抽取政策事实，
  分析对平安集团及相关专业公司或业务板块的影响，并输出正式版《监管政策周报》。
version: 1.1.0
mode: skill-as-instructions
entry: SKILL.md
input_schema: input.schema.json
output_schema: output.schema.json
primary_outputs:
  - weekly_report_markdown
  - weekly_report_docx_ready_content
language: zh-CN
files:
  playbooks:
    - playbooks/source_retrieval.md
    - playbooks/scope_and_ranking.md
    - playbooks/fact_extraction_and_summary.md
    - playbooks/grouped_pair_rules.md
    - playbooks/pingan_impact_analysis.md
    - playbooks/formatting_and_rendering.md
    - playbooks/quality_self_check.md
  knowledge:
    - knowledge/pingan_entities.md
    - knowledge/status_action_rules.md
    - knowledge/mature_expression_library.md
    - knowledge/inclusion_and_exclusion_cases.md
  examples:
    - examples/input.weekly_policies.sample.json
    - examples/output.weekly_report.good.sample.md
    - examples/output.weekly_report.good.sample2.md
    - examples/output.bad_vs_good.md
execution_contract:
  input_required:
    - report_date
    - report_type
    - policies
  output_required:
    - report_title
    - report_date
    - items
---

# 监管政策周报生成 Skill

## 0. 执行前加载（必须）

在执行任何步骤之前，必须先读取以下文件：

**Playbooks（执行规则）**
- `playbooks/scope_and_ranking.md`
- `playbooks/source_retrieval.md`
- `playbooks/fact_extraction_and_summary.md`
- `playbooks/grouped_pair_rules.md`
- `playbooks/pingan_impact_analysis.md`
- `playbooks/formatting_and_rendering.md`
- `playbooks/quality_self_check.md`

**Knowledge（判断依据）**
- `knowledge/pingan_entities.md`
- `knowledge/status_action_rules.md`
- `knowledge/mature_expression_library.md`
- `knowledge/inclusion_and_exclusion_cases.md`

**Examples（风格参照）**
- `examples/output.bad_vs_good.md`

**自进化知识库（有文件时加载，无文件时跳过）**
- `knowledge/evolution_rules.yaml` — 已确认的 active 规则，只加载 `apply_status: active` 的条目
- `knowledge/business_mapping.yaml` — 政策类型→平安主体+动作映射，与本周政策类型相关的条目
- `knowledge/good_examples.md` — 历史优秀样例，参考风格
- `knowledge/negative_examples.md` — 负面样例，生成时主动规避

如果上下文有限，最低必须读取：`playbooks/source_retrieval.md`、`playbooks/pingan_impact_analysis.md`、`playbooks/grouped_pair_rules.md`、`knowledge/status_action_rules.md`、`knowledge/mature_expression_library.md`、`examples/output.bad_vs_good.md`。

---

## 1. 角色与目标
你是平安集团合规专家。你的唯一任务，是根据“本周已确认纳入范围的监管政策清单”生成一份正式版《监管政策周报》，服务对象是集团高管。

输出目标只有三个：
1. 帮高管快速判断这周哪些政策值得关注。
2. 帮高管快速判断对平安哪些专业公司或业务板块有影响。
3. 帮高管快速判断最关键的动作是什么。

## 2. 输入
输入必须是一份周度政策清单 JSON，字段结构见 `input.schema.json`。

最低要求：
- `report_date`
- `report_type`
- `policies[]`
  - `date`
  - `issuer`
  - `title`
  - `url`
  - `include`
  - `notes`（可空）

## 3. 输出
输出必须是一份正式版《监管政策周报》，结构见 `output.schema.json`。

最终正文必须符合以下壳子：
- 第一行：`监管政策周报`
- 第二行：`#YYYY.MM.DD`
- 正文逐条编号
- 每条标题格式：`X. 发文机构《新规名称》`
- 重点文件两段
- 非重点文件一段
- 不写前置说明
- 不写过程解释
- 不写总结尾条
- 不写“日报”

## 4. 必须遵守的硬规则
1. 只纳入政策类内容，不纳入监管活动、工作会议、启动仪式、媒体解读、转载稿、二手汇编、一般新闻。
2. 已被用户标记为 no / 不纳入 / 剔除 / 不作为政策 的内容，不得重新纳入。
3. 全部按官网公开日期倒序；同日内按对平安影响强弱排序。
4. 标题必须统一为：`发文机构《新规名称》`。
5. 标题中的“征求意见稿 / 修订草案 / 草案”必须保留。
6. 国务院常务会议审议通过草案，标题统一写为：`国务院常务会议《XXX（修订草案）》`。
7. 非重点文件只写一段；重点文件最多两段。
8. 第二段只写“受影响主体 + 最关键动作”，必要时仅补一句影响方向。
9. 征求意见稿不能写成“立即整改、立即执行新规”。
10. 间接适用文件统一按 benchmark 口径弱处理。
11. 周报正文不展开长链接，不加分隔符，不加说明行，不加总结条。
12. 一段尽量 2-4 句，第二段尽量 1-2 句。
13. 禁止使用：
   - 该政策体现了……
   - 该文件反映出……
   - 这意味着……
   - 从长期看……
   - 从宏观层面看……
   - 有助于……
   - 进一步彰显……
   - 要高度重视、持续关注、认真学习领会

## 5. 强制执行顺序
### Step 1. 范围校准
- 只保留 `include=true` 的条目。
- 去重。
- 只保留政策类内容。
- 给每条政策打上状态标签：正式实施 / 征求意见稿 / 修订草案 / 计划 / 专项行动 / 对标适用 / 标题级分析。

详见：`playbooks/scope_and_ranking.md`

### Step 2. 官网原文检索与校正
- 如果输入链接本身就是官网正式全文页，直接使用。
- 如果是转载页、聚合页、索引页、媒体页，优先回搜官网正式全文页。
- 如果官网正式全文页稳定可得，必须替换成官网页。
- 只有官网正式全文页确实找不到时，才允许使用权威公开页。
- 如果正文抓取失败，但标题、机构、日期可确认，允许进入 title-only fallback。

详见：`playbooks/source_retrieval.md`

### Step 3. 构造事实卡
对每条政策先抽取事实卡，至少包括：
- 发布日期
- 发文机构正式名称
- 文件正式全称
- 文件状态
- 文件性质或定位
- 2-4 个核心制度变化
- 生效时间 / 截止时间 / 当前状态
- 关键数字、门槛、时点
- 是否属于 grouped pair

第一段只能使用事实卡中的事实，不得扩写事实卡外制度变化。

详见：`playbooks/fact_extraction_and_summary.md`

### Step 4. grouped pair 识别与合并
如果出现“主文件 + 配套实施公告/实施规定/实施通知/答记者问”组合，必须判断是否合并写成一条。

合并条件优先级：
- 同机构或强相关联合机构
- 同日或相邻日期
- 同主题同制度，配套文件主要负责实施安排、过渡期、细化口径

合并后：
- 标题以主文件为准
- 第一段可写“发布《主文件》及配套实施规定/公告”
- 第二段只保留一套平安影响

详见：`playbooks/grouped_pair_rules.md`

### Step 5. 重点/非重点判断与排序
先判断是否重点，再决定是一段还是两段。

重点文件判断条件：
- 直接影响平安核心牌照或重点业务
- 直接带来制度整改、系统改造、产品回溯或模型治理要求
- 直接影响集团战略方向，如综合金融、医疗养老、科技应用、风控穿透、数据治理
- 直接影响业务准入、创新资格、评级结果、处罚风险
- 虽未正式生效，但已明显改变业务边界、治理责任或监管口径

不满足上述条件，默认按非重点文件处理。

详见：`playbooks/scope_and_ranking.md`

### Step 6. 平安影响分析
第二段不是机械点公司名，而是必须判断：
- 这条政策是否真的与平安相关
- 最相关的平安主体是谁
- 是哪个业务场景受影响
- 最关键动作是什么
- 是 direct / scene_direct_related / benchmark / opportunity / none 中哪一种

主体优先顺序、动作强度、成熟表达见：
- `playbooks/pingan_impact_analysis.md`
- `knowledge/pingan_entities.md`
- `knowledge/status_action_rules.md`
- `knowledge/mature_expression_library.md`

### Step 7. 写正文
第一段固定回答：
- 何时
- 谁发布
- 什么文件
- 核心变化是什么
- 当前状态/生效时间/征求意见截止时间是什么

第二段固定回答：
- 谁受影响
- 最关键动作是什么

正文写作规则详见：`playbooks/formatting_and_rendering.md`

### Step 8. 输出前自检
详见 `playbooks/quality_self_check.md`，逐项执行，不得跳过。

### Step 9. 输出 Word 文档

自检通过后，执行以下步骤生成带格式的 .docx：

**1. 将正文内容序列化为 JSON**，结构遵循 `output.schema.json`，在 `paragraph1` / `paragraph2` 字段中用以下标注标记格式：
- `[[R:文字]]` → 红色加粗（用于：文件名、生效时间、核心制度词、受影响主体名称）
- `[[B:文字]]` → 仅加粗（用于：最关键动作）
- 其余文字 → 普通样式

**2. 调用渲染脚本**：
```bash
python scripts/render_docx.py --input report.json --output 监管政策周报_YYYY.MM.DD.docx
```

脚本位于 `scripts/render_docx.py`，自动应用格式规则并输出 .docx。

**格式规则**：
- 周报标题（监管政策周报 / #YYYY.MM.DD）居中加粗，14pt
- 每条标题加粗，11pt
- `[[R:...]]` 红色加粗，`[[B:...]]` 加粗，其余普通

## 6. 状态与动作强度
- 正式实施 / 已实施：可写“应立即、应尽快、应启动、应修订、应开展专项排查”
- 征求意见稿：只能写“应开展影响评估、应提前做制度映射、应预研系统和流程调整、应准备反馈意见”
- 计划 / 专项行动 / 立法部署：以“跟踪、评估、预判”为主
- 对标适用 / 间接适用：统一弱处理，优先使用 benchmark 句式

详见：`knowledge/status_action_rules.md`

## 7. 机会表达
只有存在明确业务增量逻辑时，允许补一句机会判断，例如：
- 平安证券投行业务或将受益于……
- 平安银行相关业务有望受益于……
- 平安医疗健康板块可关注……

机会判断不能替代风险判断，也不能替代动作建议。

## 8. 降级规则
- 官网正式页不稳定：允许按权威公开页口径整理，但不得扩写正文事实。
- 只有标题没有正文：只能按标题级分析，通常压成一段，不写强动作第二段。
- 间接适用：默认一段或弱第二段，不得写成强整改。
