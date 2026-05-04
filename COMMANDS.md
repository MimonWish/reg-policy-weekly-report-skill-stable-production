# COMMANDS

## 1. 基本调用
输入：`input.weekly_policies.json`
输出：正式版《监管政策周报》Markdown 或 Word 正文草稿

## 2. 推荐工作流
1. 读取 `SKILL.md`
2. 校验输入结构是否满足 `input.schema.json`
3. 按 `playbooks/scope_and_ranking.md` 做范围校准（过滤 include=false、去重、打状态标签）
4. 按 `playbooks/source_retrieval.md` 核验官网原文
5. 按 `playbooks/fact_extraction_and_summary.md` 抽取事实卡
6. 按 `playbooks/grouped_pair_rules.md` 判断合并
7. 按 `playbooks/scope_and_ranking.md` 做重点/非重点判断与排序
8. 按 `playbooks/pingan_impact_analysis.md` 做平安影响分析
9. 按 `playbooks/formatting_and_rendering.md` 生成终稿
10. 按 `playbooks/quality_self_check.md` 自检

## 3. Word 渲染步骤（Step 10，接在自检之后）

完成 Step 1-10 后，执行以下步骤输出 .docx：

1. 将生成的正文内容（标题行、每条标题、第一段、第二段）按结构化格式传入 `scripts/render_docx.py`
2. 脚本自动应用格式规则：
   - 周报标题居中加粗
   - 每条标题加粗
   - 文件名、生效时间、核心制度词 → 红色加粗
   - 受影响主体名称 → 红色加粗
   - 最关键动作 → 加粗
3. 输出文件命名：`监管政策周报_YYYY.MM.DD.docx`

调用方式：
```bash
python scripts/render_docx.py --input report.json --output 监管政策周报_2026.05.03.docx
```

`report.json` 结构见 `output.schema.json`，脚本从 `items` 字段读取内容。

格式标注约定（在 `items[].paragraph1` 和 `items[].paragraph2` 中使用）：
- `[[R:文字]]` → 红色加粗
- `[[B:文字]]` → 仅加粗
- 其余文字 → 普通样式

## 4. 最低读取集
如果执行器无法加载全部文件，最低必须读取：
- `SKILL.md`
- `input.schema.json`
- `output.schema.json`
- `playbooks/source_retrieval.md`
- `playbooks/grouped_pair_rules.md`
- `playbooks/pingan_impact_analysis.md`
- `knowledge/status_action_rules.md`
- `knowledge/mature_expression_library.md`
- `examples/output.bad_vs_good.md`

## 5. 自进化工作流（每周可选，用户上传专家终稿后触发）

### 触发时机
用户上传当周业务专家终稿后执行。

### Step A：存档本周材料
```
data/weekly_cases/{YYYY.MM.DD}/
├── skill_draft.md      # 将本周 skill 生成版正文存入
└── expert_final.md     # 将专家终稿正文存入
```

### Step B：落差分析
1. 读取 `gap_analysis_prompt.md`
2. 读取 `skill_draft.md` 和 `expert_final.md`
3. 按 7 个维度逐条对比，输出落差报告
4. 保存到 `data/weekly_cases/{YYYY.MM.DD}/gap_analysis.md`

### Step C：候选规则提炼
1. 读取 `evolution_rule_extraction_prompt.md`
2. 读取 `data/weekly_cases/{YYYY.MM.DD}/gap_analysis.md` + `knowledge/evolution_rules.yaml`（避免重复）
3. 按置信度分级处理：
   - `confidence: high`（同类落差历史出现≥2次）→ 自动设为 `apply_status: active`，直接追加到 `knowledge/evolution_rules.yaml`
   - `confidence: medium` / `low` → 设为 `apply_status: pending`，等待人工确认
4. 保存完整候选列表到 `data/weekly_cases/{YYYY.MM.DD}/candidate_rules.yaml`

### Step D：人工确认（仅 pending 规则需要）
- 向用户展示 `apply_status: pending` 的规则
- 用户确认后，将指定规则改为 `active` 并追加到 `knowledge/evolution_rules.yaml`
- `confidence: high` 的规则已在 Step C 自动写入，无需再次确认

### Step E：更新知识库（可选）
如果落差分析发现新的主体映射关系，可更新 `knowledge/business_mapping.yaml` 候选内容，同样需用户确认后生效。

### 下周生成时的加载规则
生成前自动读取：
1. `knowledge/evolution_rules.yaml` 中 `apply_status: active` 的规则
2. `knowledge/business_mapping.yaml` 中与本周政策类型相关的映射
3. `knowledge/good_examples.md` 中最相似的样例
4. `knowledge/negative_examples.md` 中相关负面样例

正式周报版式不变。
