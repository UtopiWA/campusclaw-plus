# 项目报告 · CampusClaw-Plus

- **项目**：基于学习标签的智能学习诊断与个性化辅导系统。
- **成员与分工**：王培鑫负责评分与终评、标签画像、题库、学习计划，并参与独立复核（`45b2f7a`、`8c57fff`、`9dfb52a`）；王家兴负责异步批改、安全审计、检查脚本、部署观测（`41fb5da`、`015ad6a`、`659bdf6`）。
- **仓库**：https://github.com/UtopiWA/campusclaw-plus
- **演示视频**：https://disk.pku.edu.cn/link/AAE99E84C2C0D24FC694A1CA5061BE8170
- **Harness**：Claude Code、Codex；**支撑材料**：`reports/`；**提交日期**：2026-12-09。

## 1. 一句话介绍

CampusClaw-Plus面向教学班的教师与学生，提供讲义检索、异步作业批改和教师终评，将有效作答汇总为标签掌握度，帮助教师了解班级情况、学生安排后续学习与练习。

## 2. AI写了什么

代码、规约和文档由AI生成；成员确定需求、检查结果并决定合入。代码、规约之外的产出包括：

- **规则与技能**：`AGENTS.md`、`docs/standards/`、`.agents/skills/team-baseline-check/SKILL.md`，规定权限、评审和验收要求。
- **测试与反例**：`backend/src/test/`、前端组件测试、`apitest/cases/`、`scripts/tests/`，核对响应、异常分支与数据库最终状态。
- **评审与专项记录**：`reports/review-01.md`至`review-06.md`、三份`risk-*.md`，记录发现、判据、修复与复核。
- **压测与观测**：`scripts/bench.py`、`scripts/observe.py`及`reports/bench.md`、`observe-alert.md`，记录负载、指标和告警。
- **检查编排**：`Makefile`、`scripts/check.py`、`scripts/security_gate.py`、`.github/workflows/ci.yml`，统一命令与失败判定。
- **使用说明**：`README.md`、`docs/project-status.md`及课程验收文档，说明启动、验证与证据入口。

七类清单位于`docs/standards/04-testing.md`第6.1节：接口查参数与归属，业务查状态流转，数据库查回滚与查询，公共函数查边界，错误处理查故障终态，安全查越权与泄露，性能查P95、吞吐与错误率；分别使用接口反例、场景自审、迁移/事务测试与EXPLAIN、单测、故障注入、扫描和压测核对。

## 3. 审核记录

前三份为机器检查；人工确认补充业务判定，并将结论写入规格。

| 来源与记录（均在`reports/`） | 检查对象、判据与结果 |
| --- | --- |
| AI自审＋聚焦测试：`review-02.md` | 审计字段与查询权限；学生403、跨班空集合、未知用量NULL，19项通过。 |
| 接口脚本＋数据库回读：`review-03.md` | 拒绝应入审计、改名响应应与最终值一致；发现审计遗漏和标题覆盖，修复后同条件复跑通过。 |
| 反例测试＋AI自审：`review-06.md` | 扫描错误与未知公告不能被例外机制放行；新增反例先失败，修正后10项通过。 |
| 成员人工确认：`review-04.md`第7节、`sec08-experiment.md` | 教师修改自有参考文件属于授权配置，不认定为学生越权；学生恶意输入另测。结论写入`openspec/specs/security-precheck/spec.md`“教师配置参考文件的实验边界”。 |

最终门禁补强因另一成员无法参与，由发起方人工复核替代独立交叉审阅，记录见`review-06.md`第8节。

## 4. 高风险三查

下列记录均含复跑命令和环境前提。本轮45项容器集成覆盖相关用例；表中并发请求、消息重投和停启worker为已有专项实测。

| 风险与记录（`reports/`） | 操作、判据与实测结果 |
| --- | --- |
| 并发：`risk-concurrency.md` | 同一作答4请求并发，返回同一任务；另重投3条消息，结果仍一份；不同答案竞争只接受一个。 |
| 事务：`risk-transaction.md` | 注入发件箱写入异常，提交、任务和发件箱共同回滚；停worker后保持PENDING，恢复后无需重交即完成。 |
| 权限：`risk-authz.md` | 匿名401、跨班读取404、跨班检索0命中、违规写入403；同时核对配置和成绩未被修改。 |

## 5. 门禁与演示

**实测结果**见`reports/review-06.md`：后端256、前端158、MCP 8、脚本67项通过；前端行/分支覆盖率86.01%/76.06%，后端非容器单测56.95%/48.66%，达到项目阈值。独立集成45项通过，三接口各40请求、4并发，最新P95约33/18/26ms，错误率0，满足500ms上限和10 QPS下限；负载使用MockMvc、独立MySQL及模型/向量替身。

静态检查通过；npm告警0、Python接口依赖无已知漏洞，Java OSV 124/124查询完成、0发现。完整安全门禁五阶段及总退出码均为0，未使用依赖例外；Git历史、公开文件、前端产物及七服务日志均0命中，未扫描镜像层。

**CI与拦截证据**：`master`已要求PR和两个必需检查；CI执行测试、覆盖率、受控性能及扫描，成功后构建镜像。本轮工程PR检查通过并合入，见`reports/pipeline.md`。曾临时要求100%覆盖率、将P95上限收紧至0.001ms，均退出1，恢复预算后通过，见`reports/gate-red-green.md`。

**录屏中的验证入口**如下，为`make check`、`make check-security`的Windows等价命令；功能分项日志通过，安全门禁run为`20261208T154751Z-45080`。视频另展示学生提交、教师终评与标签掌握情况。

```powershell
$env:TESTCONTAINERS_API_VERSION = '1.44'
$env:APITEST_ENV_FILE = '.env.team'
python scripts/check.py --mode all
Write-Output "functional exit=$LASTEXITCODE"
python scripts/security_gate.py --env-file .env.team
Write-Output "security exit=$LASTEXITCODE"
```

## 6. 复盘

一次具体返工是讲义标题被后台索引覆盖（`reports/rework-01.md`、修复`7a1d56b`）。教师改名后，PATCH已返回新标题，数据库回读仍为旧值：后台按旧实体保存整行，覆盖了前台更新。返工包括联查两个事务、复核更新范围和真实接口重跑；增加`@DynamicUpdate`后同条件回归通过。今后两个流程写同一记录时，先列共享字段，同时检查响应与异步结束后的最终值。
