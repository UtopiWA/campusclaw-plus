# 项目报告 · CampusClaw-Plus

- 项目：CampusClaw-Plus——基于学习标签的智能学习诊断与个性化辅导系统
- 仓库地址：`https://github.com/UtopiWA/campusclaw-plus`
- 演示视频下载地址：待录制上传后填写（百度网盘/北大网盘分享链接）
- 成员与分工（以提交历史与 `reports/` 记录为准，两人均参与对方模块的交叉评审）：
  - 王培鑫（后端业务与数据）：学习证据与知识诊断，包括题库、作业、提交、批改与教师终评、标签继承和掌握度画像；提交集中在 `backend/src/main/java/com/campusclaw/grading/`、`.../learning/`、`frontend/src/`、`apitest/cases/`、`openspec/changes/`。
  - 王家兴（工程门禁与交付、安全审计）：检查入口、脚本测试、安全审计与门禁、部署/观测/压测记录；提交集中在 `Makefile`、`scripts/`、`.github/workflows/`、`backend/src/main/java/com/campusclaw/audit/`、`reports/`、`docs/lesson-09/`、`docs/lesson-10/`。
- 使用的 Harness：Claude Code（VS Code 扩展）；历史独立复核 `reports/review-04.md` 由 Codex 代理执行。
- 支撑记录目录：`reports/`；证据索引见 `docs/lesson-10/README.md` 第 9 节。
- 提交日期：2026-12-08

## 1. 一句话介绍（10 分）

CampusClaw-Plus 面向同一教学班的教师与学生，解决“学生不知道哪里薄弱、下一步练什么，教师看不清全班各知识标签掌握情况”的问题：作业与私人题库的有效作答由规则汇总为标签掌握度，模型只在受约束范围内选材并安排学习计划，教师查看本班统计，学生查看本人画像与计划。

## 2. AI 写了什么（20 分）

本组全部代码、规约与文档均由 AI 生成，这是课程默认做法，一句带过。代码与规约之外的 AI 产出逐项如下，均可在仓库打开：

- 规则与规范：`AGENTS.md`、`docs/standards/01-product.md`～`05-operations.md`、`.agents/skills/team-baseline-check/SKILL.md`——内容为七类核查、授权边界、测试与交付规则。
- 接口与安全用例：`apitest/cases/api/`（含 `retrieval/search-injection/`、`materials/xss/`、`materials/csrf/` 反例）、`apitest/run_all.py`——内容为 400/401/403/404 断言、跨班与注入反例、资源清理。
- 评审与三查记录：`reports/review-01.md`～`review-05.md`、`reports/risk-concurrency.md`、`risk-transaction.md`、`risk-authz.md`——内容为 AI 自审/脚本/成员复核的问题清单与判据，以及并发、事务、权限检查结果。
- 压测与观测：`scripts/bench.py`、`scripts/observe.py`、`scripts/alert_receiver.py`、`scripts/seed_observability.py`；记录 `reports/bench.md`、`reports/observe-alert.md`、`reports/observe-dashboard.html`——内容为三接口分档压测、Embedding 缓存前后对比、三技能面板与告警送达。
- 验证命令编排：`Makefile`（`check`、`check-security`、`pipeline`）、`scripts/check.py`、`scripts/security_gate.py`、`.github/workflows/ci.yml`——内容为规约/前后端/MCP/脚本测试、安全五阶段、CI 单元与集成门禁和镜像构建。
- README 与验收文档：`README.md`、`docs/project-status.md`、`docs/lesson-09/README.md`、`docs/lesson-10/README.md`——内容为启动、验证命令、验收边界和证据入口。

七类核查清单落在 `docs/standards/04-testing.md` §6.1（核查问题）与 `AGENTS.md`“AI 代码审核与合入”（流程要求）；逐类检查记录见 `reports/review-04.md` 第 5 节与 `reports/review-05.md` 第 2～3 节。七类及检查手段：

| 核查类 | 核查问题 | 检查手段与判据 | 仓库落点 |
| --- | --- | --- | --- |
| 接口入口 | 参数校验、本人/本班边界、多余字段？ | **脚本**：`apitest/cases/api/` + `security_precheck.py --checks access`；非法参数 400、未登录 401、越权 403、跨班 404 | `apitest/cases/`、`scripts/security_precheck.py` |
| 业务逻辑 | 状态流转与复核规则是否对应规约场景？ | **AI 自审**对照 `openspec/specs/**/spec.md`；**脚本**：单元/容器集成/接口套件，场景均有绿用例 | `openspec/specs/`、`backend/src/test/java/` |
| 数据库操作 | 作答、任务、发件箱同事务？认领原子？结果唯一？ | **脚本**：`CampusClawIntegrationTest` 回滚/并发用例、V13→V14 迁移测试；`scripts/scan.py` 提示 `EXPLAIN` 复核；无孤儿数据 | `backend/src/test/java/com/campusclaw/`、`backend/src/main/resources/db/migration/` |
| 公共函数 | 空值、边界、异常、重复实现？ | **脚本**：后端单元、前端 Vitest、MCP 与脚本测试；空值/边界有显式用例，失败数为 0 | `backend/src/test/java/`、`frontend/src/**/*.test.js`、`scripts/tests/` |
| 错误处理 | 超时、重投、降级、重试耗尽有无出口？ | **脚本**：发件箱异常、迟到完成、停 worker、重复消息、`security_gate.py --fault-stage`；断言回滚、终态与稳定错误码 | `reports/rework-01.md`、`reports/risk-*.md`、`scripts/tests/test_security_gate.py` |
| 安全 | 越权、注入、密钥与依赖？ | **脚本**：`make check-security`（Gitleaks/OSV/pip-audit/npm audit/Ruff/Checkstyle/SpotBugs + SEC-01～08 + 反例）；告警按例外文件处置 | `scripts/security_gate.py`、`security-exceptions.json`、`reports/gate-red-green.md` |
| 性能 | 循环查询、无分页扫表、外部调用占长事务？ | **脚本**：`bench.py` 记录 QPS/P95/在途峰值，`observe.py` 看队列与错误率；查询风险用 `EXPLAIN` 人工复核。未接入固定 P95 阈值门禁 | `scripts/bench.py`、`reports/bench.md`、`reports/observe-alert.md` |

## 3. 审核记录（25 分）

至少 3 份，逐份放在 `reports/`；`review-02`、`review-03`、`review-05` 由 AI 自审或脚本产生，满足“至少 2 份由 AI 自审或脚本发现”。

| # | 手段 | 查了什么 | 判据 | 结果 |
| --- | --- | --- | --- | --- |
| 1 | **人工确认**：成员在独立 Docker 环境复核，命令由协作代理按成员指令执行（`review-01.md`） | 空库启动、登录、材料索引、作业批改与终评、MCP SSE、停启 worker、重复消息、SEC-01/02 | 页面、接口返回码与数据库计数逐项核对；跨班 404、匿名 401、重复消息结果不变 | 通过；页面断言文案与实际标签不一致，非功能失败；无阻塞缺陷 |
| 2 | **AI 自审**：代码阅读 + 聚焦测试（`review-02.md`） | V14 迁移、审计实体/仓库/服务/查询、SEC-03/07/08 | 七类审计字段齐全；学生 403、跨班空集合、未知用量 NULL；19/19 聚焦测试通过 | 通过；另记录前端宿主 runner 异常、Java 8 基线失败，未写成通过 |
| 3 | **脚本**：Gitleaks/OSV/pip-audit/npm audit/Ruff/Checkstyle/SpotBugs、`security_precheck`、`apitest/run_all.py`、`sec08_experiment.py`（`review-03.md`） | 密钥、依赖、静态检查、访问控制、审计字段、注入反例、SEC-08 四步 | 0 命中/0 高危；401/403/404 与数据库计数一致；反例为绿 | 发现 SEC-07 字段缺失、SEC-08 拒绝审计缺失、材料标题被索引覆盖；修复后复跑通过 |
| 4 | **独立技术复核**：Codex 代理执行 + 接收成员确认（`review-04.md`） | 六次提交、V13→V14 迁移、审计独立事务、跨班配置、API 套件、EXPLAIN | 新用例修前失败、修后通过；`REQUIRES_NEW` 独立事务；366/367 天边界；API 套件 11 用例通过 | 修复 9 项问题；成员 2026-11-16 确认结论及 CSRF 等价口径；未执行项保留 |

`review-05.md` 是 Class10 的 AI 自审，覆盖缓存、压测、观测和 CI 配置，逐文件给出“可用/待修改”结论；未验证项（真实模型质量、多实例缓存、供应商性能）如实保留。

## 4. 高风险三查（25 分）

三条都由脚本复跑，人工只在设计判据时确认“要断言什么”。记录分别在 `reports/risk-concurrency.md`、`risk-transaction.md`、`risk-authz.md`。

| 风险 | 手段与命令 | 查了什么 | 判据 | 结果 |
| --- | --- | --- | --- | --- |
| **并发** | **脚本**：`python scripts/security_precheck.py --env-file .env.team --checks tasks`；Testcontainers 跑 `CampusClawIntegrationTest#gradingConcurrentDifferentAnswersOnlyAllowOneSubmission` | 同学生同作业相同答案 4 请求并发；不同答案同时提交；同一任务重复投递 3 条消息 | 只产生 1 条 submission、1 条 task、1 份结果；不同答案一个 409；重复消息不覆盖结果；跨班 404 | 4 个 202 返回同一 taskId，数据库各 1 条；重复消息后整行不变；用例已常驻 |
| **事务** | **脚本**：`CampusClawIntegrationTest#gradingOutboxFailureRollsBackSubmissionAndTask`；配合停/恢复 worker | 作答、任务、发件箱是否同事务；worker 停止时提交是否丢失；恢复后是否自动消费 | 发件箱失败时三者全部回滚、无孤儿；停止时 PENDING，恢复后 SUCCEEDED，无需重复提交 | 集成用例通过；停启与重复消息符合判据；未重放 DLQ/超时回收，未写成已覆盖 |
| **权限** | **脚本**：`python scripts/security_precheck.py --env-file .env.team --checks access` | 匿名六接口、跨班材料、本班/跨班检索、学生写技能/助手、建作业/终评 | 匿名 401；跨班读 404；本班检索命中、跨班 0；学生写入 403 且计数与配置哈希不变 | Class09 run `ac98e1bc125d` exit 0；403/403、404、检索 1/0；完整门禁 access 复跑仍为 0 |

## 5. 门禁与演示（20 分）

- **功能门禁**：`make check` 对应 `python scripts/check.py --mode all`。实际按模式执行：unit 退出 0（后端 256、前端 158、MCP 8、脚本 47），integration 退出 0（44 项），api 退出 0（首次模型波动后同条件重跑通过）。本机无 GNU make，使用 Makefile 同一命令的 Python 入口；未把未执行的 `make` 写成已执行。
- **安全门禁**：`make check-security` 对应 `python scripts/security_gate.py --env-file .env.team --exceptions security-exceptions.json`；run `20261117T181025Z-73908` 五阶段 scan/access/audit/api/unit 全 0，总退出 0。原始 5 个 high 开发依赖告警保留，属 2026-11-18 用户确认的有期限例外，**不写成“高危 0”**。
- **先红后绿**：功能门禁把 `GradingTaskCompletionServiceTest.java:48` 期望从 `SUCCEEDED` 改为 `FAILED`，`check.py --mode unit` 退出 1，还原后退出 0（`backend/target/class10-red/`、`reports/gate-red-green.md`）。安全门禁 SEC-07 run `4760bfcb427e` 退出 1 → `365c1eb50877` 退出 0；SEC-08 run `a3a3fa25eeeb` 退出 1 → `fe5e50280004` 退出 0。
- **CI 与主干保护**：`.github/workflows/ci.yml` 在 GitHub 托管运行器执行 unit/integration 并构建三镜像；CI #3（run `44282282173`，提交 `c8e8abf`）通过，镜像 ID/OCI revision 见 `reports/pipeline.md`。用户 2026-11-20 确认 `master` 已启用 PR 与必需检查；首个受保护 PR 的实际拦截状态尚未核对，不写成已验证。
- **演示录屏**（≤3 分钟，开头带介绍、等待长的环节快进）：待录制上传后填写下载地址（见报告头部）。内容为按顺序执行 `python scripts/check.py --mode unit`、`python scripts/security_gate.py --env-file .env.team --exceptions security-exceptions.json`，展示退出码与关键结果；再登录走“教师建标签/作业 → 学生提交 → AI 批改与教师终评 → 学生看画像/计划 → 教师看班级掌握”主链路；等待长的环节快进。

## 6. 复盘（不计分 · 仍要写）

按对业务正确性的影响，代价最大的一次返工是**材料标题被后台索引任务覆盖**（`reports/rework-01.md`、`reports/review-03.md`）。2026-11-14 门禁 API 阶段首次跑 XSS 用例时，PATCH 响应已返回恶意标题，但 MySQL 仍是上传时的旧标题；定位为后台索引任务在并发事务中保存整行 `Material`，覆盖了 `MaterialService.update` 刚写入的标题。这是静默丢失更新：教师改名后，索引完成时可能被旧值改回，页面与数据库都“看起来正常”。修复是给 `Material` 增加 Hibernate `@DynamicUpdate`，索引任务只更新实际变化的状态字段；同条件重跑 API 套件通过，失败日志保留在 `backend/target/check-logs/api.log`。代价是一次真实接口套件的红→绿、对并发事务的专项复核，以及把该场景补进 `reports/review-02.md`/`review-04.md` 的逐文件结论；收益是这类“后台任务覆盖前台编辑”的问题此后由门禁常驻发现。
