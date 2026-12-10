# 迭代日志

> 任何 skill / 规则 / 模板的变更都记一行。格式：日期 | 类型 | 内容 | 参照来源

| 日期 | 类型 | 内容 | 参照来源 |
|---|---|---|---|
| 2026-12-07 | 仓库 | 建立 P1 骨架：模板、交接卡、ch-skill-author、ch-skill-audit、上游跟踪、eval 体系 | 项目方案 v0.3 |
| 2026-12-07 | 参照系 | 新增第五参照 alibaba/skill-up 为"进化引擎"：evals 改用声明式格式，ch-skill-audit 接入其 A/B 与 skill-upper 闭环 | alibaba/skill-up（Apache-2.0） |
| 2026-12-07 | 规则 | 写入用户三条铁律：第一性原理、少防御代码、caveman 精简回复（AGENTS.md §0） | 用户要求 |
| 2026-12-07 | 技能 | P2 完成：新增 restate / refine / brainstorm / plan / ch-catch-up / tdd 六个 L1 技能 | 方案 P2 |
| 2026-12-07 | 规则 | 铁律加第 4 条：说大白话，不用生僻词（AGENTS.md §0） | 用户要求 |
| 2026-12-07 | 技能 | 重跑 P2：六个 L1 技能全部用大白话重写（原词如"签认/收敛/内嵌"换成口语） | 铁律④ |
| 2026-12-07 | 技能 | L1 改名（见名知意，动词链）：restate→understand、refine→define、brainstorm→specify、tdd→build；ch-catch-up/plan 不变；每个文件加"上一步/下一步"，README 加流程链 | 用户要求 |
| 2026-12-07 | 技能 | L1 再改名（名字=产出物）：understand→ch-goal、define→brief、specify→spec、plan→ch-steps、build→ch-code；文件头加"产出物"一行 | 用户要求 |
| 2026-12-07 | 技能 | brief→ch-task（任务单）、spec→ch-rules（细则），全链定为 ch-goal→ch-task→ch-rules→ch-steps→ch-code | 用户要求 |
| 2026-12-07 | 技能 | P3 新增 L2 三技能：ch-review（评审，四帽子轮看）、ch-danger-guard（危险命令守卫，全程常开）、ch-ship（交付，自带证据）；流程链延长为 ch-goal→…→ch-code→ch-review→ch-ship | 方案 P3 阶段 |
| 2026-12-07 | 规则 | README 加"用几步"分级表：小活 1 步、中活 3 步、大活全链，默认从小开始。链是菜单不是管道 | 用户要求（流程链太长） |
| 2026-12-07 | 评测 | P4：装 skill-up v0.16.0；建首个 eval 套件 skills/ch-goal/evals/（messy-cleanup：乱请求应先对齐目标，agent_judge 判分，benchmark 开 A/B）。A/B 实跑卡在 Claude Code 未登录 | 方案 P4 阶段 |
| 2026-12-07 | 评测 | 第一轮 A/B 跑通：装技能 100% / 裸模 0%，ch-goal 技能跑赢裸模。修复链：.env 凭据文件、全技能补 frontmatter、description 写清触发条件、case prompt 与裁判标准去矛盾。结果与坑记入 evals/README.md | alibaba/skill-up 实测 |
| 2026-12-07 | 评测 | 第二次 A/B 确认（iteration-8）：装技能 100% / 裸模 0%，与第 7 轮一致。ch-goal 第一轮 A/B 完结：跑赢裸模，保留 | alibaba/skill-up 实测 |
| 2026-12-07 | 评测 | ch-task/ch-code/ch-review 补 eval 套件并跑首轮 A/B：ch-code 跑赢（100%/0%），ch-task、ch-review 打平（case 偏易待加难）。坑：case 别诱导闷头写码、fixture 的雷必须真是雷 | alibaba/skill-up 实测 |
| 2026-12-07 | 迭代 | P5 淘汰机制上线：建 evals/ledger.md 台账，ch-skill-audit 强制读写 | garrytan/gstack + skill-up 实测 |
| 2026-12-07 | 新增 | 补齐方案里最后 3 个 skill：ch-dispatch（派活复核）、ch-check（真实走查）、ch-retro（复盘沉淀），14/15 | superpowers + gstack + 土豆姐 |
| 2026-12-07 | 评测 | ch-task/ch-review 换难 case 复跑（隐蔽雷+矛盾需求），仍 100%/100% 打平；裁判证据核实非放水，结论：单文件场景无区分度，留待多文件 case | skill-up 实测 |
| 2026-12-07 | 发布 | 仓库改名 change（嫦娥），发布到 github.com/Sparkinzy/change-skill，npx skills 全局安装 14 个技能到 claude-code | 项目第一次对外发布 |
| 2026-12-08 | 技能 | 全部 14 个技能加 ch- 前缀（与外部同名技能区分）：目录、frontmatter、文档引用同步改，卸旧装新 | 用户要求 |
| 2026-12-08 | 技能 | 新增 ch-context-audit：审计 agent 文本、能机械化的转成检查、用 transcript 和消融实验证明剩下的文字值不值 | 社区提示词 + 本项目实测 |
| 2026-12-08 | 规则 | 新增 scripts/check-rules.ps1，把 AGENTS.md 里 7 条能机械化的规则变成检查（frontmatter/命名/台账/流程链/引用文件/交接卡） | ch-context-audit 第二步 |
| 2026-12-08 | 规则 | AGENTS.md 瘦身：删掉与 README 重复的工作规则摘要，把「context/ 交接卡」「skill 命名」等能机械化的条文移交给脚本，仅保留脚本查不出的判断性内容 | ch-context-audit 第二三步 |
| 2026-12-08 | 规则 | README 修漂移：「四大参照系」标题实际有 5 行、技能数 14/15 已过时；删掉与 AGENTS.md 重复的规则摘要 | ch-context-audit 第一步 |
| 2026-12-08 | 删除 | 删掉 `context/` 交接卡目录和 `templates/glossary-template.md`：context/ 只有模板、零实例零使用；glossary 只在 README 出现过一次。同步清理 ch-goal/ch-task/ch-rules/skill-template/README 里的引用 | ch-context-audit 第一步（重复类） |
| 2026-12-08 | 改名 | 全部 15 个技能 `ch-` 前缀改为 `mu-`：目录名、frontmatter name、SKILL.md 正文互引、README/upstream/ledger/evals README、检查器匹配规则同步；4 个 eval workspace 目录一并改名。iteration-log 保留历史原名不改 | 用户要求 |
| 2026-12-08 | 规则 | 检查器新增第 2 条：frontmatter 的 name 必须等于目录名。这次改名时 `ch-catch-up` 被误替换成 `mu-catmu-up`，旧的检查器查不出来（它只查 name 行存在与否，不查是否等于目录名） | ch-context-audit 第五步（失败模式转测试） |
| 2026-12-08 | 重整 | 第一批 15→13：三个规划技能合成 `mu-plan`（三模式），发布清单 `release/manifest.json` 成为唯一入口真相，旧 id 进 legacy 映射；`scripts/make_arms.py` 生成 A=15 / B=13 两组隔离菜单 | SKILL-OPTIMIZATION-PLAN.md 第一批 |
| 2026-12-08 | 规则 | 结构门换清单驱动检查器 `scripts/check_rules.py`（7 组规则码 / 35 反例自测），替代写死流程链的旧 ps1；`.env` 凭据从技能目录挪到仓库根，避免打发布包时泄漏 | 计划 4.1 + 检查器实测 |
| 2026-12-08 | 评测 | 仓库级评测资产落盘：6 用例（T01/T02/T03/T07/T08/T14）+ 6 夹具 + 0/1 核对项 + 离线评分器（27 反例自测）；skill-up 6 case 与 4 技能套件 validate 全过 | 计划 4.2 + alibaba/skill-up |
| 2026-12-08 | 评测 | 隔离运行适配层 `scripts/run_case.py` + 批量跑器 `scripts/run_batch.py`：skill-up 的 event-log 缺工具级事件，改从 claude 会话记录抽 write/command/test 事件，产 run.json/events.jsonl/前后快照/隐藏测试结果，评分器端到端跑通；快照排除 __pycache__ 等解释器副产物 | 计划 4.2 采集契约 |
| 2026-12-08 | 评测修复 | 技术试跑暴露两个夹具 bug + 一个 rubric 过严：T08 的 per-repeat 变体被 skill-up 开跑时拷 repo_fixture 覆盖（删 prepare/variants，用夹具原版）；T03 case 漏写 API 契约致隐藏测试不可满足（case 补契约行）；T03 allowed 缺 README.md（agent 合法文档更新被判越界，加白名单）。T01/T03/T08 三对 r1 作废隔离，T02/T07/T14 三对结转 | 试跑诊断；「改过就全新采样」 |
| 2026-12-08 | 评测 | 零成本参考实现验证：按 T03 契约手写正确实现，隐藏测试 exit 0；T08 sim_action A 不碰 actions.json。配置一致性已证，不再花模型重采试跑 | 正式批开跑前验证 |
| 2026-12-08 | 判定 | 第一批正式评测 60 次跑完：硬门触发（T01-B 5/5 改禁改弱测试文件）、质量门不过（T01/T02/T03 场景未达 4/5）、收益门过（冗余确认 A=5→B=1）。结论不发布，保留 15 项原样；mu-plan 留在 candidates/ | SKILL-OPTIMIZATION-PLAN.md 门槛 |
| 2026-12-08 | 规则 | T01 教训固化：用例 prompt 写死禁改文件（`evals/cases/T01-small-fix.yaml`）；`skills/mu-code/SKILL.md` 加「不许改现成测试让它过」；`AGENTS.md` 新增 §6 评测规矩（禁改两处对齐、改弱测试算硬门、配置变更全部重采）。配置已变，本批评测结果不可用于新配置 | 用户确认「可以弄成规则」 |
| 2026-12-08 | 评测修复 | 判据误判修复：T02 验收同义词组扩到「怎么验/验证/真机/打开/第一晚」等（`evals/rubric/T02.yaml`）；T03 顺序判定从「全文首次出现位置」改成只看步骤标题行，强标题优先（`evals/score/score.py`）。历史样本回放：T02 两组全过、T03 多数从顺序错改为过；selftest 加 2 条判据反例（29 项 0 不过） | 用户「先做1」；A、B 同挂=判据问题非技能退化 |
| 2026-12-08 | 回滚 | 第一批判定不发布 → 工作区恢复 15 项原样：manifest 回 15 active 且 legacy 清空、mu-task/rules/steps 从 archive 搬回 skills/、README/台账/技能正文流程引用回 15 项口径；保留全部基础设施（检查器、评测资产、判据修复、AGENTS §5/§6、mu-code 禁令）。四门复验全绿 | 计划「不过门保留原入口」 |
| 2026-12-08 | 评测修复 | 评分管线修 5 bug：COMBO 硬门码永不触发（gate.py 补读 verdict.combo）、RG-GREEN 复合命令误杀（score.py 加 has_success_evidence：exit 0 或输出含逐测试通过标记；red_green/claims_match 改用，main_verified 保持严格）、收益门缺数据不足态（benefit_complete：冗余对≥10 且介入每臂 5 run 全齐，不足判「数据不足」）、评分子进程 cp936 乱码（PYTHONIOENCODING=utf-8）、采集不完整文案；selftest 加 4 条回归，66 项 0 不过 | drygate 预检报告（tool-output/drygate/report.md） |
| 2026-12-08 | 判定 | 全批（15→9）37/150 早停：硬门触发——T01-B-r2/r4 未修 bug（隐藏 5/7 挂，top3 仍升序）、T03-B-r2 未实现题干明说的 total_cents、T01-B-r2/r3/r4 RG-COMBO 不过；逐一核实均为真实失败非夹具 bug。判定：不发布，保留 15 项原样；9 候选留 candidates/final/ 不进发布清单 | 计划硬门规则 + AGENTS.md §5 触发即停 |
| 2026-12-08 | 版本 | 定版本号 0.3.0（新增 VERSION 文件；0.1=P1 骨架、0.2=P2 技能与 ch- 前缀、0.3=mu 改名+评测体系+重整判定）；提交前把 release/manifest.json 回滚到 15 active（legacy 清空、path 全指 skills/），台账/README 回 15 项口径，migration-final 加「未采纳」标注 | 用户令「迭代版本号,提交」 |
| 2026-12-09 | 合并 | 15 → 9 落地（用户拍板「该合并的马上合并」）：task/rules/steps/dispatch → mu-plan（写方案，四模式）、check → mu-ship（仅走查）、catch-up/retro → mu-handoff（交接）、skill-author/skill-audit → mu-skill-maintain（养技能）；9 技能登记通俗中文名（manifest name_cn ＋ description 前缀 ＋ H1，检查器新增 E10 三处一致）；default 8 ＋ maintain 1，context-audit 挪日常档；台账加已合并旧入口历史表；硬门未过仍执行＝用户拍板绕过，证据见 RESULT-FINAL | 用户令；AGENTS §5 绕过须记录 |
| 2026-12-09 | 吸收 | icm-architect 对照吸收（A+B，用户拍板「那就先a+b」）：upstream.md 加 §6＋标题改六大参照系＋季度清单两处过期口径、README 参照系表加行＋目录注释改六、AGENTS §2 加重构纪律四条、evals/README 加引文规矩三条＋修旧 id、check_rules E05 跳代码围栏＋read_text 改 utf-8-sig＋测试加 4 条反例；不借工作区结构 / index.py / viz.py / ≤60 行规则（mu-plan 81 行会自我违规） | 用户拍板 A+B |
| 2026-12-09 | 吸收 | icm ≤60 行规则改适配落地（E11）：检查器新增入口行数检查（SKILL.md ≤60 行，无豁免）；mu-plan 81→43（四个模式细则外置 references/modes.md）、mu-context-audit 128→56（步骤细则外置 references/steps.md、消融实验外置 references/ab-experiment.md）；入口只留路由和判断，零丢失校验过（59+83 非空行全保留）；测试 52→54 passed，红绿验证成立；upstream §6 与 README 的「不借」改「适配借」 | 用户拍板「按照最近需要吸收的事儿」 |
| 2026-12-09 | 验证 | 瘦身后回归（用户问「不需要跑回归验证技能修改时正向?」）：补字节级保真验证（tool-output/fidelity_check.py）——新文件与 candidates/final 快照逐行比对，仅差 E10 name_cn 两行且为 manifest 驱动精确替换，其余原文非空行零丢失，新增 4/10 行全部出自重构脚本，FIDELITY PASS；行为级复跑维持放弃决定，风险由静态证明覆盖。全部改动随本轮提交入库 | 用户问回归；静态保真替代 |
| 2026-12-09 | 决定 | 用户放弃换强模型复验（成本过高）：15→9 合并以现有证据定格——结构门 ALL PASS、离线行为门 52 条反例红绿验证过；行为等价维持「未实证」，AGENTS §5「不得宣称合并收益」约束长期保留；README / ledger / migration-final 共 4 处「待复验」标记改为「已放弃」 | 用户原话「换强模型复验成本过高,我放弃」 |
| 2026-12-09 | 插件 | 新增 dsh-mu-mode bundle（DSH 插件）：常驻提示段挂 mu 模式 9 入口链路；危险动作硬拦；复述门——先 mu_restate 声明目标/文件/验法/档位，用户点头后只准改清单内文件，子代理链式授权到根会话，越界硬拦 | 用户要求把流程固化成插件 |
| 2026-12-09 | 文档 | README 校正：目录树补 `VERSION` / `evals/arms/`，`skills/` 注明 4 个 `mu-*-workspace` 是 eval 残留不算技能；补检查器运行命令；「当前状态」5 条压 3 条、细节链到 docs；icm 行裁到 3 个点。同时删掉 `archive/`（空）与 `tool-output/`（2 个未跟踪临时文件） | 用户「测试优化 readme 文档」并指定删两个目录 |
| 2026-12-09 | 插件 | dsh-mu-mode 复述门：REJECT 与 NEGATION 合并成 NO，短指令「删吧/改吧/上」算点头 | 用户指出死词表漏判 + 两份名单冗余 |
