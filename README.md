# reg_policy_weekly_report_weekly_briefing

用于稳定生成《监管政策周报》的 instruction-style Skill，版本 1.1.0。

## 项目目标
输入”本周已确认纳入范围的监管政策清单”，输出接近业务终稿风格的《监管政策周报》（Markdown + .docx）。核心解决：
- 范围校准与去重
- 官网原文检索与校正
- 事实卡抽取
- grouped pair 识别与合并
- 重点/非重点分层与排序
- 平安影响分析
- 终稿版式收口与 Word 渲染
- 自进化：基于专家终稿落差分析，自动或人工确认后更新知识库

## 适用执行器
- Claude Code / Claude Projects
- 通用 agent / workflow 执行器

## 目录说明
- `SKILL.md`：主执行指令（含 YAML front matter）
- `COMMANDS.md`：完整工作流与 Word 渲染调用说明
- `input.schema.json`：输入协议
- `output.schema.json`：输出协议
- `playbooks/`：各步骤执行规则
- `knowledge/`：判断依据、主体映射、成熟表达库、自进化规则
- `examples/`：正例、反例、输入输出样例
- `scripts/render_docx.py`：Word 渲染脚本
- `gap_analysis_prompt.md`：落差分析提示词
- `evolution_rule_extraction_prompt.md`：规则提炼提示词
- `data/weekly_cases/`：每周存档（skill 草稿、专家终稿、落差报告、候选规则）

## 推荐使用方式

完整加载顺序：
1. `SKILL.md`
2. `input.schema.json` / `output.schema.json`
3. `playbooks/`（全部）
4. `knowledge/`（全部）
5. `examples/output.bad_vs_good.md`

自进化知识库（有文件时加载，无则跳过）：
- `knowledge/evolution_rules.yaml` — 只加载 `apply_status: active` 条目
- `knowledge/business_mapping.yaml` — 与本周政策类型相关的映射
- `knowledge/good_examples.md` / `knowledge/negative_examples.md`

上下文有限时最低必读：
- `playbooks/source_retrieval.md`
- `playbooks/pingan_impact_analysis.md`
- `playbooks/grouped_pair_rules.md`
- `knowledge/status_action_rules.md`
- `knowledge/mature_expression_library.md`
- `examples/output.bad_vs_good.md`

## 执行步骤概览
1. 范围校准（`playbooks/scope_and_ranking.md`）
2. 官网原文检索与校正（`playbooks/source_retrieval.md`）
3. 构造事实卡（`playbooks/fact_extraction_and_summary.md`）
4. grouped pair 识别与合并（`playbooks/grouped_pair_rules.md`）
5. 重点/非重点判断与排序（`playbooks/scope_and_ranking.md`）
6. 平安影响分析（`playbooks/pingan_impact_analysis.md`）
7. 写正文（`playbooks/formatting_and_rendering.md`）
8. 输出前自检（`playbooks/quality_self_check.md`）
9. 输出 Word 文档（`scripts/render_docx.py`）

## Word 渲染
```bash
python scripts/render_docx.py --input report.json --output 监管政策周报_YYYY.MM.DD.docx
```
格式标注约定（在 `paragraph1`/`paragraph2` 中使用）：
- `[[R:文字]]` → 红色加粗
- `[[B:文字]]` → 仅加粗

## 自进化工作流（每周可选）
用户上传专家终稿后触发：
1. 存档本周材料到 `data/weekly_cases/{YYYY.MM.DD}/`
2. 落差分析（`gap_analysis_prompt.md`）→ `gap_analysis.md`
3. 规则提炼（`evolution_rule_extraction_prompt.md`）：
   - `confidence: high`（历史同类落差≥2次）→ 自动写入 `knowledge/evolution_rules.yaml`（`apply_status: active`）
   - `confidence: medium/low` → `apply_status: pending`，等待人工确认
4. 人工确认 pending 规则后追加到 `knowledge/evolution_rules.yaml`

## Metadata
- 版本：1.1.0
- 主指令：`SKILL.md`（含 YAML front matter）
- 独立元数据：`skill.yaml`
