# reg_policy_weekly_report_skill_stable_production

这是一个用于稳定生成《监管政策周报》的 instruction-style Skill 项目。

## 项目目标
用于在输入“本周已确认纳入范围的监管政策清单”后，稳定输出接近业务终稿风格的《监管政策周报》。项目重点解决以下问题：
- 范围校准
- 官网原文校验与替换
- 事实卡抽取
- grouped pair 合并
- 重点/非重点分层
- 平安影响分析
- 终稿版式收口

## 适用执行器
- OpenAI Skill 类执行器
- Claude Code / Claude Projects
- 通用 agent / workflow 执行器

## 目录说明
- `SKILL.md`：主执行指令
- `input.schema.json`：输入协议
- `output.schema.json`：输出协议
- `playbooks/`：长规则与执行方法
- `knowledge/`：判断依据、主体映射、成熟表达库
- `examples/`：正例、反例、输入输出样例
- `COMMANDS.md`：调用建议和交付方式

## 推荐使用方式
优先让执行器完整读取：
1. `SKILL.md`
2. `input.schema.json`
3. `output.schema.json`
4. `playbooks/`
5. `knowledge/`
6. `examples/`

如果执行器上下文有限，至少保证读取：
- `SKILL.md`
- `playbooks/source_retrieval.md`
- `playbooks/pingan_impact_analysis.md`
- `playbooks/grouped_pair_rules.md`
- `knowledge/status_action_rules.md`
- `knowledge/mature_expression_library.md`
- `examples/output.bad_vs_good.md`


## Metadata
- 主指令文件包含 YAML front matter。
- 另外提供 `skill.yaml` 作为独立元数据清单。
