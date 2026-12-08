# 最终交付门禁补强评审

日期：2026-12-08。验证候选：`e1d6ac1`加本次工程修改；测试时为未提交工作区，本次按用户指令同步、归档并纳入一次本地提交。初次执行与自审由Codex代理完成；后续发起方人工复核和PR检查确认见第8节，不将其记为另一成员独立审阅。

范围：[归档change](../openspec/changes/archive/2026-12-08-harden-final-delivery-gates/proposal.md)。本轮修改测试、扫描、依赖与CI，不改业务API、迁移、账号、私有配置或已有部署。

## 1. 实际检查

Windows；JDK17、Python3.11.2、Node22.21.1、npm10.9.4、Docker29.8.2。当前部分开发依赖要求Node22.22.2+，本机有engine警告但测试及构建通过；README已要求22.22.2+，托管CI继续使用Node22最新补丁。没有将警告隐去或改变engine限制。

| 检查／命令 | 实际结果 |
| --- | --- |
| `python scripts/check.py --mode unit` | 已通过：后端256、前端158、MCP8；新增脚本测试最终67项通过。前后端覆盖率达到下述阈值，规格与构建通过。 |
| `python scripts/check.py --mode integration` | 45项通过，0失败/错误/跳过，四个独立容器测试类；新性能报告通过新鲜度和预算复核。 |
| `python scripts/scan.py` | 退出0。前端audit/lint、Ruff、pip-audit、Checkstyle、SpotBugs、OSV均通过，无例外参数。 |
| npm正式审计（包括dev依赖） | 0 critical/high/moderate/low，总计0；原始JSON为`backend/target/scan-logs/frontend-audit.json`。 |
| Python接口依赖审计 | `apitest/requirements.txt`解析审计未发现已知漏洞；没有宣称审计了所有系统安装包。 |
| Java运行时OSV | 124/124查询完成，findings和queryFailures均为空；报告`backend/target/scan-logs/java-osv.json`。 |
| `python scripts/check_security.py --only repository` | 退出0，完整Git历史、公开文件、前端产物均0命中；该模式不读私有配置或运行服务日志。 |
| 脚本与例外反例 | 最终67项脚本通过；例外错误输入修前红、修后绿，详见下节。 |

完整`check.py --mode all`、真实API、真实模型与完整运行态安全门禁本轮未执行。本轮容器检查不复用业务库，Testcontainers自动撤除独立资源。托管CI的既有PR检查已由用户确认通过，来源见第8节；代理本轮未独立查询GitHub。原始日志均在`backend/target/`。

## 2. 三组可展示的失败证据

| 检查手段 | 对象与判据 | 实际失败与恢复 |
| --- | --- | --- |
| 新反例＋原实现 | npm错误响应不得当零风险，未知公告与循环传播不得套用旧例外 | 新增反例首次9个测试、8次断言失败，退出1；修复后增加结构边界，最终10个例外测试通过。保存`class11-exceptions-red.txt`和`class11-exceptions-green.txt`。 |
| 临时提高覆盖率要求 | 测试通过仍须达到覆盖率，要求100%时应拒绝 | 前端`--coverage.thresholds.lines=100`退出1；后端`-Pquality -Dcoverage.minimum.line=1 jacoco:check@coverage-check`退出1，明确报covered ratio不足。恢复项目阈值后unit通过。 |
| 临时收紧性能预算 | 在同一受控接口负载下，上限0.001ms必须失败 | `-Dtest=CampusClawIntegrationTest#controlledInterfacesMeetPerformanceBudgets -Dquality.performance.p95MaxMs=0.001`实际因submit P95断言失败；去掉临时参数后完整integration退出0。 |

后两组是受控验证门禁，不冒充真实业务漏洞。第一组修复的是新确认的门禁缺陷。历史审计遗漏、讲义标题覆盖仍见[脚本发现](review-03.md)，不改写旧失败。

## 3. 覆盖率和性能范围

前端覆盖`src/**/*.{js,vue}`，仅排除测试和启动`main.js`。基线：行86.01%、分支76.06%、语句78.98%、函数71.66%；阈值分别80%、70%、75%、65%。

后端quality profile覆盖全部264个生产类，统计非容器单测；无业务类排除。基线：行56.95%、分支48.66%；阈值55%、45%。容器集成不混进这一单测数字。覆盖率是回归预算，不能证明未覆盖路径正确，也不能代替反例和业务判据。

性能使用独立MySQL、MockMvc和模型/向量替身，预热5次，每接口40请求、4并发。三个接口分别测新作业提交、已有任务查询和keyword检索；新提交使用独立作业，测试后按本轮ID清理。预算：[quality-gates.json](../scripts/quality-gates.json)，P95≤500ms、QPS≥10、错误率0。

| 接口 | P95（ms） | QPS | 实际在途峰值／错误率 |
| --- | ---: | ---: | --- |
| submit | 37.20 | 119.81 | 4／0 |
| taskQuery | 19.38 | 217.76 | 4／0 |
| retrieval | 48.70 | 145.63 | 4／0 |

预算相对本轮数十毫秒基线留出CI虚拟机波动余量，防止明显退化；不是系统容量或生产SLA。指标不包含真实网络、模型推理、向量服务或RabbitMQ消费吞吐。JSON为`backend/target/controlled-performance.json`。

现有真实HTTP压测另支持`--budgets scripts/quality-gates.json`；不传预算时只测量并明确NOT_CONFIGURED。不要把受控预算未经评估直接当供应商环境承诺。

## 4. 七类复核

| 类别 | 复核内容及结论 |
| --- | --- |
| 接口入口 | 复用容器集成中的登录、权限、归属及参数断言；本轮不改Controller或公开字段。 |
| 业务逻辑 | 原提交幂等、终评优先与最新练习规则未变；256项非容器和45项容器检查通过。 |
| 数据库 | 无迁移。受控测试仅使用独立MySQL，提交按真实事务入库，测试后按创建ID清理；既有并发和回滚用例继续执行。 |
| 公共函数 | 审计响应结构、未知公告、传播链、预算边界、NaN和缺失/陈旧报告有失败反例；Linux wrapper使用sh，不依赖执行位。 |
| 错误处理 | 工具、环境、异常审计及缺报告不写通过；覆盖率与性能超标实际非零。外部扫描网络仍是执行前提，不使用历史结果洗绿。 |
| 安全 | 定向依赖修复后正式审计0；例外逐包和公告匹配，扫描错误拒绝。CI仓库扫描不读取私有环境；运行态扫描仍单独执行。 |
| 性能 | 预算和样本范围明确；MockMvc＋MySQL只检测受控请求开销，不证明真实模型延迟。 |

## 5. 逐文件结论与配置变化

| 文件／范围 | 结论和依据 |
| --- | --- |
| `frontend/package.json`、`frontend/package-lock.json` | 可用；定向修复cross-spawn、minimatch、ws、glob等并增加匹配版本的coverage-v8，锁文件统一官方源，版本和完整性值未因地址调整改变；npm审计0，测试/构建通过。 |
| `frontend/vite.config.js` | 可用；统计范围明确，缺覆盖路径计入；100%受控要求真实失败。 |
| `backend/pom.xml` | 可用；quality profile添加JaCoCo和行/分支预算，默认打包不启用profile，每轮覆盖执行数据，避免累加历史覆盖；严格预算真实失败。 |
| `backend/src/test/java/com/campusclaw/CampusClawIntegrationTest.java` | 可用；新增三个受控接口负载，不调用真实模型；资源在专用容器内清理，报告先落盘再断言。 |
| `scripts/check.py`、`scripts/tests/test_check.py` | 可用；unit强制覆盖率，integration强制本轮完整性能报告；缺失、过期和超标反例通过。 |
| `scripts/security_exceptions.py`、`scripts/tests/test_security_exceptions.py` | 可用；拒绝错误响应、非对象/未知条目、未知公告及循环链，公告不得借其他包的批准。 |
| `scripts/check_security.py`、`scripts/tests/test_security_checks.py` | 可用；增加独立repository范围并复用公开文件复制，测试证明不调运行态或私有配置。 |
| `scripts/scan.py`、`scripts/osv_scan.py`、`scripts/tests/test_scan.py`、`scripts/tests/test_osv_scan.py` | 可用；Linux经sh执行wrapper；扫描工具实际运行通过，wrapper反例测试通过。 |
| `scripts/bench.py`、`scripts/tests/test_bench.py`、`scripts/quality-gates.json` | 可用；显式预算、边界/非有限数/缺样本拒绝，未配置预算时不宣称准入通过。 |
| `scripts/requirements-quality.txt` | 可用；固定当前已使用的Ruff和pip-audit版本，CI安装，不进入业务运行镜像。 |
| `.github/workflows/ci.yml` | 可用；用户确认既有PR检查通过（第8节）；保留必需job名称，完整历史、扫描、覆盖率与性能均在功能job成功之前。 |
| `Makefile` | 可用；默认不再自动传历史例外，可显式设置SECURITY_EXCEPTIONS；Python等价入口已验证，本机未直接执行GNU make。 |
| `README.md`、`docs/project-status.md`、测试与运维规范、相关reports | 可用；说明新范围、历史例外和未执行项；链接及差异检查在收尾执行。 |

并发/事务/一致性：新增性能提交各用独立作业；保留现有行锁、单次提交、发件箱及结果唯一约束。测试不启动worker消费，不改生产状态机。报告以本轮时间及独立容器结果为准，不借旧报告冒充新执行。

## 6. 交付状态

- 发起方已完成人工复核并确认无误，本轮一次性替代独立交叉审阅，详见第8节。
- 用户已创建PR并确认自动检查通过；合入前仍须确认最新提交的必需检查通过。
- 在最终录屏环境按报告命令执行完整功能和运行态安全检查；本轮未改现有团队栈，也未做真实模型验收。
- 报告和视频由成员审阅后定稿，补下载链接与汇报日期。历史流程偏差和失败保留。

## 7. 归档决定（2026-12-08）

用户在知悉本地验证及剩余事项后明确要求同步、归档并创建一次本地提交，不推送。已将三项delta要求同步delivery-gates，归档时工程任务9/10，任务3.4当时未完成，后续按第8节记录完成。

## 8. 发起方人工复核与PR确认（2026-12-08）

本轮由发起方本人复核替代。

| 项目 | 实际确认 |
| --- | --- |
| 审阅人、来源 | 发起方本人；本会话明确回复“我已完成上述检查和测试，结果无误。更新相关文件”。代理仅整理该确认，不代签或冒充执行者。 |
| 本地版本依据 | 工程提交`a904b8d`，本地当前基线`abd8a75`（后续reports索引文档提交）。PR结果按用户确认记录，未独立获取远端运行链接，不补写PR编号或运行号。 |
| 人工核对 | 用户确认已按前述步骤查看PR差异及本记录：错误审计/未知公告不得放行，覆盖率范围与阈值合理，受控性能不冒充真实模型性能，CI不依赖私有凭据。 |
| 用户实际执行 | `python -m unittest discover -s scripts/tests -p test_security_exceptions.py`，10项通过。来源为用户对前述检查和测试的完成确认，本轮代理没有重复执行。 |
| 远端检查 | 用户已明确确认既有PR自动检查通过；不是沿用历史CI结果，也不是代理本轮重新查询所得。 |
| 结论 | 按本轮一次性调整完成发起方人工复核及既有PR检查确认，任务3.4结项。没有新增功能或预算放宽，未完成另一成员独立审阅的事实保留。 |

完整all、真实API/模型、完整运行态安全门禁及最终报告/录屏仍按第6节待办执行。本次仅整理确认记录；这些文档提交后，合入前仍应等待最新必需检查通过。
