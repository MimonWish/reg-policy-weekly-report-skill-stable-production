# Evolution Rule Extraction Prompt

## 用途
从 gap_analysis.md 中提炼候选规则，输出到 `data/weekly_cases/{YYYY.MM.DD}/candidate_rules.yaml`。
所有规则默认 `apply_status: pending`，需用户确认后才可改为 `active`。

## 输入
- `data/weekly_cases/{week}/gap_analysis.md`（当周落差）
- `knowledge/evolution_rules.yaml`（已有规则，避免重复）

## 提炼原则
1. 单周偶然写法不固化为规则，confidence 设为 low
2. 同类落差在历史中重复出现（≥2次），且有明确 bad/good 对照 → confidence 升为 high
3. 介于两者之间（有一定规律但历史仅出现1次）→ confidence 设为 medium
4. 每条规则必须有 bad_example 和 good_example
5. rule_type 必须是以下之一：
   - `style`：表达风格
   - `business_mapping`：主体映射
   - `ordering`：排序
   - `inclusion`：纳入判断
   - `exclusion`：排除判断
   - `action_granularity`：动作颗粒度
   - `forbidden_phrase`：禁止表达

## 置信度分级处理
- `confidence: high` → 提炼完成后**自动**将 `apply_status` 设为 `active`，直接写入 `knowledge/evolution_rules.yaml`
- `confidence: medium` → `apply_status: pending`，展示给用户等待确认
- `confidence: low` → `apply_status: pending`，展示给用户等待确认

## 输出格式

```yaml
# candidate_rules.yaml — {YYYY.MM.DD}
rules:
  - id: R20260503_001
    rule_type: action_granularity
    description: "opportunity类文件第二段不得只写'可关注'，必须接具体业务场景和检视动作"
    trigger: "文件为宏观政策/产业政策，平安无直接合规义务"
    bad_example: "集团科技条线可对标其核心思路，关注产业数字化场景中的数据治理机会。"
    good_example: "集团科技条线可参照该指引完善工业数据、智能体相关项目的治理要求，重点检视数据来源、授权边界、模型训练和安全评估等环节。"
    source_week: "2026.05.03"
    confidence: medium
    apply_status: pending
```

## 执行步骤
1. 读取 gap_analysis.md 中每个维度的差距
2. 判断是否已在 evolution_rules.yaml 中存在相同规则（避免重复）
3. 为每个新发现的落差生成一条候选规则
4. 如果同类落差在历史 gap_analysis 中出现过，confidence 升为 high
5. 输出 candidate_rules.yaml
