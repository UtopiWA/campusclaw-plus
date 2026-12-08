# 密钥、依赖与静态扫描

2026-11-06；候选 `45b2f7a` 加本轮工具/文档。执行者为协作代理。原始日志位于本机忽略目录 `backend/target/security-check/`、`backend/target/scan-logs/`。

## 入口和范围

准备当前前端构建、运行中的团队七服务，以及包含 Ruff/pip-audit 的 Python 环境：

```powershell
npm.cmd --prefix frontend run build
docker pull ghcr.io/gitleaks/gitleaks:v8.24.3
python scripts/check_security.py --env-file .env.team
```

入口串行执行 SEC-05 与已有 `scan.py` 的 SEC-06；前一项未完成也会记录后一项的实际结果。`--only secrets` / `--only dependencies` 可单独执行，分别保存摘要。退出 0 为选定范围未发现问题，1 为存在候选/告警，2 为工具、范围或环境未完成。退出 1 必须看命中原因，不能自动当作误报或改成 0。

| 密钥扫描范围 | 实际范围/结果 |
| --- | --- |
| Git 历史 | 非浅克隆，全部本地 ref 可达的 17 个提交，Gitleaks 0 命中 |
| 当前公开文件 | 跟踪文件和未跟踪但未忽略文件；本轮完成后 466 个，Gitleaks 0 命中 |
| 前端构建 | 当前 `frontend/dist`，Gitleaks 0 命中 |
| 运行日志 | 当前团队 backend/frontend/worker/mysql/qdrant/rabbitmq/mcp-demo 的全部可取得日志，不使用 tail 截断；Gitleaks 0 命中 |

扫描器固定 Gitleaks v8.24.3，使用 `git --log-opts=--all` 和 `dir`，`--redact=100`；容器无网络，只读挂载公开副本和 `.git`，不挂载私有 `.env.team`。摘要只保留规则、位置、提交等元数据。缺构建、浅历史、任一服务日志不可用、扫描失败或报告缺失均记未完成；不会拿旧文件当新结果。工具语义见 [Gitleaks 官方说明](https://github.com/gitleaks/gitleaks/blob/v8.24.3/README.md)。

范围不包含已删除/不可达提交、远程未获取的分支、Docker 镜像层、过期日志或其他项目；本报告不宣称这些范围已扫。

## 精确比对候选处置

除 Gitleaks 规则外，还将所选私有配置的当前密钥/口令值与公开文件、产物和日志作精确比对，不输出原值。实际有 **1 个候选**：`configured-DEMO_SEED_PASSWORD`，`mcp-server/server.py` 的 `serverInfo.name`（当前第 138 行）。

核查发现配置的演示口令与公开演示服务名称中的文本重合，该位置是 MCP 服务身份名称，不是凭据赋值、认证校验或配置注入。SEC-05 人工核查判绿，范围仅本报告；原始候选与入口退出 1 均保留，没有加白名单、删报告或改阈值。此判断不意味着演示口令适合公开部署；生产环境须独立凭据并关闭种子。报告不披露实际口令。

## 依赖与静态检查

本轮默认扫描实际完成，退出 0：

| 项目 | 结果 |
| --- | --- |
| 前端 ESLint / npm audit | 通过 / 零告警 |
| Python Ruff / pip-audit | 通过 / 零告警 |
| Java Checkstyle / SpotBugs | 通过 / 通过 |
| Java OSV | 124/124 查询完成，所有严重级别零告警（high/critical 各 0） |
| OWASP/NVD 补充 | 未执行，不是默认入口必选项 |

后续首次部署检查补齐了 `PyMySQL[rsa]` 验收依赖；独立安装/RSA能力检查和更新后的4项Python依赖审计均通过、零告警，记录见[验收第13节](../docs/lesson-08/README.md#13-首次-docker-复现准备2026-11-06)。该次只重查受影响的Python范围，没有把上表的默认全量扫描冒称重新执行。

新增脚本自身测试与 Ruff 另见[课程验收第 12 节](../docs/lesson-08/README.md#12-安全自查与文档补齐2026-11-06)。未降低漏洞门槛，也未将早期 Spring 告警接受方案改写为已接受；它们已由此前升级整改。

## 审计红项

全项自查 `72756d460899` 的真实计算器调用：操作人 `student-a1`、状态 `ok`、耗时 14 ms；会话消息保留技能名称。工具审计没有技能 ID，模型用量没有采集，`tokenUsage=null`，不得记为 0。本轮安全基线 **SEC-07 红**，与上述同文候选分开处理。

合成审计已随本轮资源清理，不能按旧编号查询后误判缺日志。用户已决定暂时搁置技能 ID 和 Token 用量，不纳入本次复核、修复任务或归档前置条件；原始红项保留。后续若启动改进，再明确技能关联和模型 usage 的采集/保存契约；当前没有增加业务字段。总表及其他证据见[安全自查](security-precheck.md)。

## Class09 当日扫描（2026-11-14）

候选：`master` @ `5d9d765` 加本轮工作区修改；环境为团队七服务 Docker 栈（`campusclaw-plus` / `campusclaw_plus`），私有 `.env.team`，Gitleaks v8.24.3。原始摘要：`backend/target/security-check/summary.json`。

| 范围 | 实际结果 |
| --- | --- |
| Git 历史 | 本地可达到 25 个提交，Gitleaks 0 命中 |
| 当前公开文件 | 552 个跟踪/未跟踪未忽略文件，0 命中 |
| 前端构建 | 当前 `frontend/dist`，0 命中 |
| 七服务日志 | backend/frontend/grading-worker/mcp-demo/mysql/qdrant/rabbitmq，0 命中 |
| 私有配置精确比对 | 0 个候选；演示口令和 MCP/JWT/数据库口令均为独立随机值 |
| 依赖/静态检查 | 前端 ESLint、npm audit、Python Ruff、pip-audit、Java Checkstyle、SpotBugs 通过；Java OSV 124/124 查询完成，0 findings，high/critical 0；`scan.py` exit 0 |

密钥阶段 exit 0，依赖阶段 `complete=true`、exit 0。最终门禁 run `20261114T123734Z-41820` 的 scan 阶段同样 exit 0。首次基线曾因 `JAVA_HOME` 指向 Java 8 使依赖阶段 exit 2，该未完成记录保留；门禁在 Corretto 17 环境重跑后完成。工具版本、计数和退出码以 `backend/target/security-check/summary.json` 和 `backend/target/scan-logs/` 为准。

处置：未发现需要保留的密钥候选，也未添加白名单或降低规则；没有用临时泄露制造扫描结果。

## 本机独立复核（2026-11-14）

2026-11-14独立复核时门禁因演示口令与公开字符串重合退出1，该历史记录保留。2026-11-15已授权轮换五个账号口令，完整门禁五阶段全0；教师参考配置现象不认定为漏洞。2026-11-16已获成员确认并同步归档，最新结果和流程偏差见[review-04](review-04.md)。

## Class10 扫描与门禁（2026-11-18）

候选：`master` @ `b30ab9d` 加 Class10 未提交修改；环境同上，Gitleaks v8.24.3，本地可达 32 个提交、603 个公开文件，七服务日志。原始摘要：`backend/target/security-check/summary.json`；完整门禁：`backend/target/security-gate/20261117T174859Z-62904/summary.json`。

| 范围 | 实际结果 |
| --- | --- |
| 密钥：Git 历史/公开文件/前端 dist/七服务日志 | 均 0 命中，secrets exit 0 |
| 配置精确比对 | 0 个候选 |
| 前端依赖 `npm audit --audit-level=high` | **5 high**，全部来自开发工具链 `picomatch <= 4.0.7`（GHSA-fc5q-39xc-vjpf）及其传播 `fdir/tinyglobby/vite/vitest`；当前 registry 无修复版本，`npm audit fix` 无变化。exit 1 |
| 前端 ESLint | 通过 |
| Python Ruff / pip-audit | 通过 / 无已知漏洞（单独执行） |
| Java Checkstyle / SpotBugs / OSV | 0 violations / 0 BugInstance / 124/124 查询、0 漏洞（单独执行；`scan.py` 在 npm audit 失败后未继续，不能算作聚合 scan 通过） |
| 安全门禁（无例外旧红） | scan 2、access 0、audit 0、api 1、unit 0，总退出 2 |

API 阶段首次失败为已知模型波动：流式正文与落库正文在引用标记外不一致（模型实际返回“资料中未找到相关内容”）；同条件重跑 `check.py --mode api` 退出 0。该失败保留在 `backend/target/check-logs/api.log` 和 `backend/target/security-gate/20261117T174859Z-62904/api.log`，未删除或改写。

处置（用户确认例外前）：**未达到“高危 0”**。`picomatch` 告警是开发依赖、不进入生产运行镜像，但没有经用户/团队确认的例外准入，也没有可用的非破坏性修复，因此保持红项，不通过降低 `--audit-level`、`npm audit --omit=dev` 或跳过扫描来变绿。后续需等待上游修复或评审后升级/替换测试工具链。Python/Java 范围已单独执行并通过，但不能替代聚合 `scan` 阶段的红项。

### 用户确认的开发依赖例外（2026-11-18）

用户于 2026-11-18 明确选择接受开发依赖例外。新增 [security-exceptions.json](../security-exceptions.json)，记录公告 `GHSA-fc5q-39xc-vjpf`、受影响包 `picomatch/fdir/tinyglobby/vite/vitest`、批准人/日期、到期日 `2026-12-18` 和补偿措施。例外只在显式 `--exceptions` 时生效；`scan.py` 要求每个 high/critical 包和 `via` 公告都被覆盖，新增公告、过期或未批准都会失败。

- 原始 5 high 仍保留在 `backend/target/scan-logs/frontend-audit.json` 和 `.log`；门禁输出 `ACCEPTED_EXCEPTION GHSA-fc5q-39xc-vjpf`，**不把例外写成 0 告警**。
- 例外条件下重新执行 `scan.py --exceptions security-exceptions.json`：frontend-lint、Ruff、pip-audit、Checkstyle、SpotBugs、OSV 全部通过；`check_security.py --only dependencies --exceptions` 为 `complete=true`、exit 0。
- 完整门禁最终运行：`20261117T181025Z-73908`，scan/access/audit/api/unit 均为 0，总退出 0；secrets 扫描 32 提交、616 公开文件、前端 dist、七服务日志均 0 命中。summary 在 `backend/target/security-gate/20261117T181025Z-73908/summary.json`，终端记录 `backend/target/class10-security-gate-final.log`。
- 剩余事实：**“高危 0”字面目标未达到**；这是经用户确认的开发依赖例外，不是漏洞已修复。到期前必须复查，上游有修复版本时升级/替换。

## 2026-12-08 交付门禁复查

候选为`e1d6ac1`加本次未提交改动。定向更新cross-spawn、minimatch、ws、glob等后，`python scripts/scan.py`退出0：npm包括dev依赖总告警0，Python接口依赖无已知漏洞，Java运行时OSV查询124/124、0发现，lint/Ruff/Checkstyle/SpotBugs通过。没有使用例外或降低审计级别。

`python scripts/check_security.py --only repository`退出0，完整历史、公开文件和前端产物均0命中；不包含本轮运行态日志、私有配置精确比对或镜像层。例外评估器的错误响应、未知公告和传播链错误已通过新反例修正。历史例外及当时红项保留，默认门禁不再携带旧例外。当前范围、原始路径和未执行项见[review-06](review-06.md)。
