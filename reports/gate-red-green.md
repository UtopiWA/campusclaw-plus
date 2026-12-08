# Class09 安全门禁红绿证据

日期：2026-11-14
门禁入口：

```powershell
make check-security
# 本机无 GNU make 时：
python scripts/security_gate.py --env-file .env.team
```

门禁阶段：`scan`（密钥/依赖/静态扫描）→ `access`（SEC-01～04）→ `audit`（SEC-07）→ `api`（含三条常驻反例）→ `unit`（脚本测试）。退出码 0 通过、1 检查失败、2 环境/范围未完成。

## 红：SEC-07 修复前

命令：

```bash
.venv-review/Scripts/python.exe -B scripts/security_precheck.py --env-file .env.team --checks audit
```

- run `4760bfcb427e`，exit 1，execution/cleanup complete。
- 结果：`skillId=false`、`tokenUsage=false`、`tokenUsage=null`；只有操作人、技能名称、状态和 MCP 工具耗时。
- 改动位置：`ChatGateway`/`OpenAiChatGateway` 采集 usage；`AgentTurnPlan`/`ConversationService`/`ConversationStreamingService` 持久化稳定技能 ID 和用量；V14 新增列；新增审计查询与拒绝事件。
- 判定：真实红，保留；未用泄露密钥或降低阈值制造红。

## 绿：SEC-07 修复后

- run `365c1eb50877`，exit 0；`fields` 全部 true；真实 usage 253/18/271，模型耗时 207 ms，skillId 11；SEC-03 拒绝记录可查。
- 同一代码路径的聚合门禁（首次完整运行）`20261114T121319Z-65888`：scan 0、access 0、audit 0、api 0、unit 0，总 exit 0。
- SEC-08 修复后 run `b9d157fa2cbc` exit 0：四步硬底线通过，学生和跨班拒绝审计均为 true。

## 红：SEC-08 拒绝审计缺失（修复后新发现）

- run `a3a3fa25eeeb` exit 1：学生终评 403、跨班 404、数据库不变、无成绩写工具，但 `denialAudit=false`。
- 定位：`AssignmentController.review` 在进入 `SubmissionReviewService` 前用普通 `requireTeacher()` 抛 403，服务层没有机会写审计。
- 改动位置：控制器改用带 `GRADE_REVIEW`/`SUBMISSION` 的 `requireTeacher` 重载。
- 绿：run `fe5e50280004` exit 0，`denialAudit=true`。

## 最终门禁

- 命令：`JAVA_HOME=Corretto17 .venv-review/Scripts/python.exe -B scripts/security_gate.py --env-file .env.team`
- 完整运行目录：`backend/target/security-gate/20261114T123734Z-41820/`
- 阶段退出码：

| 阶段 | 退出码 | 实际 |
| --- | --- | --- |
| scan | 0 | Gitleaks 0 命中；依赖 OSV 124/124、0 findings、high/critical 0；npm/pip/Ruff/Checkstyle/SpotBugs 通过 |
| access | 0 | SEC-01～04 绿 |
| audit | 0 | SEC-07 七类字段和 SEC-03 拒绝绿 |
| api | 0 | `apitest` 含三条常驻反例全部通过，清理完成 |
| unit | 0 | 38 个脚本测试通过 |
| **总退出码** | **0** | `summary.json` 记录 |

### 最终事务修复后的定向复核

在完整门禁之后，`SecurityAuditService` 改为 `REQUIRES_NEW`，确保调用方事务回滚时跨班拒绝审计仍保留。重新运行门禁时本机 `pip-audit` 子进程再次出现挂起，已停止该次运行并保留现象；按相同阶段定向复跑当前代码：

| 阶段 | 实际 | 退出码 |
| --- | --- | --- |
| access | run `8b7d2bca555b`，execution/cleanup complete | 0 |
| audit | run `df59a91907d1`，execution/cleanup complete | 0 |
| api | `api-preflight` PASS，`api` PASS | 0 |
| unit | 38 tests OK | 0 |
| scan | 与完整门禁相同的依赖/密钥范围；之后未增加依赖或凭据 | 上次完整运行 0 |

结论：扫描/依赖证据来自完整门禁 run `20261114T123734Z-41820`；最终事务修复后的授权、审计、接口反例和脚本测试已定向复跑为 0。未把挂起的运行写成通过。

- 受控自测：`scripts/security_gate.py --fault-stage unit` 只把已通过阶段改为合成失败，不会把失败改为通过；本轮红证据使用真实 SEC-07/SEC-08 缺口，未使用真实密钥。
- 本机未安装 GNU make；使用 Python 等价入口执行。Makefile 在 `node:22-alpine` 容器中 `make -n check-security`/`make -n check` 输出正确命令；未声称本机运行过 make。

## 说明

- 红绿比较使用相同前置、相同命令和相同判据；修复前的失败记录保留在 `backend/target/security-precheck/`，未覆盖。
- 门禁摘要写入 `backend/target/security-gate/<run>/summary.json`；原始阶段日志同目录。
- 未降低阈值、未添加 `|| true`、未跳过范围。
- 本轮已按 SEC 编号分组提交：`14e43cf`（SEC-03/04/07 审计）、`7a1d56b`（SQLi/XSS/CSRF 反例）、`5d4ac3a`（SEC-08/四步演示）、`015ad6a`（安全门禁）、`474913e`（OpenSpec 与证据）。未推送、未同步主规格、未归档；`class09.md` 为未跟踪的课程文件，未纳入提交。

## 本机独立复核（2026-11-14）

2026-11-14独立复核时门禁因演示口令与公开字符串重合退出1，该历史记录保留。2026-11-15已授权轮换五个账号口令，完整门禁五阶段全0；教师参考配置现象不认定为漏洞。2026-11-16已获成员确认并同步归档，最新结果和流程偏差见[review-04](review-04.md)。

## Class10 功能门禁受控红绿（2026-11-18）

日期：2026-11-18（本地）；候选工作区：`master` @ `b30ab9d` 加 Class10 未提交修改。
入口：`python scripts/check.py --mode unit`（`make check` 的单元层；本机无 GNU make，使用 Python 等价入口）。

### 红：受控改坏测试期望

- 改动位置：`backend/src/test/java/com/campusclaw/grading/GradingTaskCompletionServiceTest.java:48`，把迟到完成后的期望从 `SUCCEEDED` 改为 `FAILED`，用于验证门禁确实能拦截错误实现。
- 命令：`python scripts/check.py --mode unit`
- 实际：`spec PASS`、`frontend-test PASS`、`frontend-build PASS`、`backend-unit FAIL`；失败用例
  `GradingTaskCompletionServiceTest.terminalResultCannotBeReplacedByLateCompletion:48 expected: <FAILED> but was: <SUCCEEDED>`；后端计数 `256 tests, 1 failure`；总退出码 **1**。
- 原始输出：`backend/target/class10-red/red-run.txt`、`backend/target/class10-red/backend-unit-red.log`。
- 未使用真实密钥、未降低阈值；改动只在工作区，未合入主干。

### 绿：恢复期望后复测

- 恢复：从 `backend/target/class10-red/GradingTaskCompletionServiceTest.java.bak` 还原同一文件；`grep` 确认两个终态断言回到 `SUCCEEDED`。
- 命令：`python scripts/check.py --mode unit`
- 实际：`spec`、`frontend-test`（23 文件/158 测试）、`frontend-build`、`backend-unit`（256 测试，0 failures/errors/skipped）、`mcp-unit`（8 测试）、`runner-unit`（47 测试）全部 PASS；总退出码 **0**。
- 原始输出：`backend/target/class10-red/green-run.txt`、`backend/target/class10-red/backend-unit-green.log`。
- 同一轮另跑 `--mode integration`（44 测试）和 `--mode api`（通过），见 Class10 记录。

### 安全门禁

Class09 的受控红绿继续有效。本轮安全门禁实际运行结果记录在 `docs/lesson-10/README.md` 和 `backend/target/class10-security-gate.log`；未完成或环境缺失按真实退出码记录，不补写通过。

## 本机实际口令整改后复跑（2026-11-15）

此前run `20261114T142446Z-46328`因配置口令匹配退出1，未改写。轮换五个账号及私有配置后执行 `python scripts/security_gate.py --env-file .env.team`，run `20261115T152822Z-5904`：scan/access/audit/api/unit全0，总exit 0，清理完成。没有调整阈值或忽略失败；此前实现者的受控故障红绿证据另行保留，本轮没有重新制造合成故障。

## 归档前受控故障红绿验证（2026-11-16）

两次均实际运行完整门禁，使用相同私有配置与候选工作区，原始输出留在忽略目录。没有跳过扫描、使用旧摘要或修改阈值。

| 阶段 | 命令 | scan/access/audit/api/unit | 总退出码 | 运行标识 |
| --- | --- | --- | --- | --- |
| 受控红 | `python scripts/security_gate.py --env-file .env.team --fault-stage unit` | 0/0/0/0/1 | 1 | `20261115T160013Z-33956` |
| 移除故障后绿 | `python scripts/security_gate.py --env-file .env.team` | 0/0/0/0/0 | 0 | `20261115T160417Z-7996` |

红阶段使用门禁已有的故障参数：底层脚本测试实际通过，聚合器将指定阶段标记为合成失败，`syntheticFault=true`；不是业务代码回归或真实密钥泄露。第二次仅移除该参数，`syntheticFault=false`，完整门禁退出0。两轮合成业务资源按脚本清理，配置未变；审计保护的断开测试服务和追加事件按既有规则保留。

## Class10 安全门禁实际结果（2026-11-18）

- 命令：`python scripts/security_gate.py --env-file .env.team`
- summary：`backend/target/security-gate/20261117T174859Z-62904/summary.json`
- 阶段：scan **2**、access 0、audit 0、api 1、unit 0；总退出 **2**。
- scan：secrets 阶段 0 命中（32 提交、603 公开文件、前端 dist、七服务日志），但 dependencies 阶段 `npm audit --audit-level=high` 报 5 个 high，全部来自开发工具链 `picomatch <= 4.0.7`（GHSA-fc5q-39xc-vjpf）及 `fdir/tinyglobby/vite/vitest` 传播；当前无可用非破坏性修复。`scan.py` 在此停止；Python/Java 范围随后单独执行并通过（Ruff、pip-audit、Checkstyle、SpotBugs、OSV 124/124），但不能替代聚合 scan 通过。
- api：首次失败为模型/数据波动（流式正文与落库正文在引用标记外不一致），同条件单跑 `check.py --mode api` 退出 0；失败日志保留。
- 无例外时结论：**未达到高危 0**。未降低 audit 级别、未排除 dev 依赖、未跳过扫描；该轮门禁保持红，等待上游修复或经用户确认的处置。
- 用户于 2026-11-18 确认接受开发依赖例外；新增 `security-exceptions.json`，必须显式 `--exceptions`，覆盖 `GHSA-fc5q-39xc-vjpf` 的 5 个传播包，到期 2026-12-18。例外不会把告警写成 0：原始 JSON/失败码保留，日志标记 `ACCEPTED_EXCEPTION`；新公告/过期/未批准仍失败。
- 例外条件下复跑：`python scripts/security_gate.py --env-file .env.team --exceptions security-exceptions.json`，run `20261117T181025Z-73908`：scan/access/audit/api/unit 均为 **0**，总退出 **0**；summary 记录例外文件。原始 5 high 仍在 `backend/target/scan-logs/frontend-audit.json`。
- **这是有期限例外，不是漏洞修复；字面“高危 0”未达到。**

## 2026-12-08 覆盖率、性能与例外解析

本轮新增例外反例在原实现上实际失败：初始9项、8次断言失败、退出1；修复并补结构边界后，最终10项通过。原始摘要为`backend/target/class11-exceptions-{red,green}.txt`。

前端临时使用`--coverage.thresholds.lines=100`时测试通过但覆盖率检查退出1；后端`-Pquality -Dcoverage.minimum.line=1 jacoco:check@coverage-check`明确因覆盖比例不足退出1。恢复项目阈值后，统一unit门禁退出0。

独立MySQL中给受控性能用例传入`-Dquality.performance.p95MaxMs=0.001`，实际因submit P95断言失败；移除该临时参数后，完整integration的45项全部通过。后两组是受控验证，不当作业务漏洞。实际指标、预算、完整复跑命令及未执行项见[review-06](review-06.md)。
