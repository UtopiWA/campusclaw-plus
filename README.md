# CampusClaw-Plus

基于 CampusClaw 扩展的智能学习诊断与个性化辅导系统，面向班级教学中的教师与学生。在原有 CampusClaw 项目的基础上添加了作业、题库、AI 批改、学情展示、学习计划等功能。

**当前可用：** 师生首页、讲义与标签检索、助手对话与 MCP、异步作业及教师终评、私人AI题库、掌握度统计和学习计划。登录默认进入 `/home`：教师查看班级掌握与作业进展，学生查看待交作业、计划进度和最近成绩；首页不调用模型。

**当前状态：** 本阶段业务及Class09、Class10已归档；最终交付门禁补强已按用户指令同步归档，见[归档change](openspec/changes/archive/2026-12-08-harden-final-delivery-gates/proposal.md)和[本轮评审](reports/review-06.md)。本地检查与远端PR结果分别记录。讲义和题目使用平面标签，按标签选题，模型安排学习计划。

## 文档

- [项目范围与成员分工](docs/project-scope.md)：当前业务边界、模块分工与后续交付。
- [项目状态](docs/project-status.md)：当前实现与待办；验收记录：[Class07](docs/lesson-07/README.md)、[Class08](docs/lesson-08/README.md)、[Class09](docs/lesson-09/README.md)、[Class10](docs/lesson-10/README.md)；[Class08 评审](docs/lesson-08/review.md)。
- [项目报告](report.md)：第 11 课六节正式报告、仓库与演示入口；支撑记录见 `reports/`。
- [师生首页](docs/home/README.md)：图表、统计口径和验收步骤。
- [项目规则](AGENTS.md) 与 [主规格](openspec/specs/)：开发约束和已实现行为契约。
- 工程规范：[产品](docs/standards/01-product.md)、[后端](docs/standards/02-backend.md)、[安全](docs/standards/03-security.md)、[测试与评审](docs/standards/04-testing.md)、[运维](docs/standards/05-operations.md)。
- [接口回归说明](apitest/README.md)：测试环境、执行方式和报告。
- [学习诊断与辅导](docs/learning/README.md)：讲义标签、作业与私人题库、学习计划、掌握度统计和验收步骤。
- [Class08 安全自查](reports/security-precheck.md)：授权、并发/事务、密钥与依赖结果；[独立 Docker 复核](reports/review-01.md)已完成并归档。
- [Class09 记录](docs/lesson-09/README.md)：审计补齐、三条输入安全反例、SEC-08 和安全门禁；[修复台账](reports/security-fix-log.md)、[审计回查](reports/audit-recheck.md)、[门禁红绿](reports/gate-red-green.md)。
- [Class10 记录](docs/lesson-10/README.md)：测试收口、双门禁红绿、镜像追溯、CI、观测/告警和压测；证据包括[启动](reports/boot-reproduce.md)、[流水线](reports/pipeline.md)、[观测告警](reports/observe-alert.md)、[压测](reports/bench.md)、[AI 自审](reports/review-05.md)。

## 技术栈

Vue 3 / Vite、Java 17 / Spring Boot 4、MySQL 8、Qdrant、RabbitMQ、Python MCP 服务，使用 Docker Compose 部署。

## 快速启动

Windows 首次安装可按 [Docker Desktop 官方说明](https://docs.docker.com/desktop/setup/install/windows-install/)启用 WSL 2 / Linux 容器，并启动 Docker Desktop。用 `docker info` 确认 Engine 可连接，`docker compose version` 确认 Compose 可用。构建在容器内完成，只启动应用无需本机 Java/Node；运行下述验收脚本另需 Python 3.11+。

需要可用的 Chat 和 Embedding 模型服务，在仓库根目录执行：

```powershell
Copy-Item .env.example .env.team
```

首次创建后编辑私有 `.env.team`，填写所有空白凭据和模型字段。模板已明确团队项目名、`MYSQL_DATABASE=campusclaw_plus` 及三个宿主端口，供 Compose 和验收工具共同使用；已有私有配置无需重新复制或改库。模型地址包含 `/v1`，嵌入维度填实际输出维度；容器访问宿主机模型时使用 `host.docker.internal`，容器内 `localhost` 指向容器自身。首次构建需要网络下载基础镜像和 Maven/npm 依赖。

`AUTH_JWT_SECRET` 至少 32 字节；各口令、MCP Token 使用独立随机值。`MCP_TOKEN_ENCRYPTION_KEY` 为 Base64 编码的 32 字节随机密钥，可用 `python -c "import base64,secrets; print(base64.b64encode(secrets.token_bytes(32)).decode())"` 生成，填入私有配置，不写入文档或 Git。

空数据库首次演示时，将 `DEMO_SEED_ENABLED=true` 并设置 `DEMO_SEED_PASSWORD`，以创建演示账号；默认关闭种子时不会自动创建账号。演示账号为 `teacher-a`、`student-a1`、`student-b1`，口令由该环境变量提供。

```powershell
docker compose --env-file .env.team config --quiet
docker compose --env-file .env.team up -d --build --wait --wait-timeout 300
docker compose --env-file .env.team ps
```

- 应用：<http://localhost:18080>
- 健康检查：<http://localhost:18080/health>，返回版本、UTC 时间与数据库/Qdrant 状态；两者就绪返回 200，否则 503，模型与 MCP 标为 `not_checked`。
- API 文档：<http://localhost:18080/swagger-ui/index.html>

确认三个演示账号可登录后，将 `.env.team` 中 `DEMO_SEED_ENABLED` 改回 `false`，**保留原 `DEMO_SEED_PASSWORD`** 供登录和验收脚本使用。执行以下命令应用配置；单独 [restart](https://docs.docker.com/reference/cli/docker/compose/restart/) 不会载入修改后的环境变量：

```powershell
docker compose --env-file .env.team up -d --no-deps --wait backend
docker compose --env-file .env.team restart frontend
```

轮换演示口令须同步更新数据库中的账号密码哈希；只修改环境变量不会改变现有账号密码。不通过修改数据库口令、JWT 或 MCP 加密键来“重新初始化”。独立复现记录、Python 环境和验收后清理见 [Class08 交接](docs/lesson-08/handoff.md)与[复核记录](reports/review-01.md)。

默认项目名 `campusclaw-plus`，七个服务使用独立网络和具名数据卷，后端与 worker 共用一个镜像；不会复用旧 `campusclaw` 项目的容器或数据。网页/MySQL/RabbitMQ 管理端口为 `18080/13306/15673`，均只绑定本机；覆盖键分别为 `APP_PORT/MYSQL_HOST_PORT/RABBITMQ_MANAGEMENT_PORT`。每次启停均指定同一配置文件，不混用个人项目的 `.env`。镜像、卷与构建缓存随 Docker 引擎的数据盘存放，磁盘位置由 Docker Desktop 设置管理。

停止服务并保留数据：

```powershell
docker compose --env-file .env.team down
```

材料、数据库和向量保存在 Docker volumes 中；`docker compose down -v` 会删除这些数据。MCP 示例服务只在 Compose 内部网络提供，教师在助手配置页登记 `http://mcp-demo:8090`，使用与 `MCP_AUTH_TOKEN` 相同的 Token。

### 异步作业批改

Compose 同时启动 RabbitMQ 和独立 `grading-worker`。教师先在讲义页上传参考答案（`.txt/.md`），待解析完成后，在 `/assignments` 的“新建作业”弹窗填写标题、详细题目、总分并绑定文件。系统只保存参考答案快照，创建时不调用模型；学生每份作业只可提交一次，提交后展示本人作答及批改结果。后台 worker 让 AI 结合题目、总分、参考答案与作答综合给分并说明理由，服务端校验分数范围和输出结构；教师可在“改分”弹窗填写终评分数和评语，学生优先显示教师终评。

任务状态通过 `/api/grading/tasks/{taskId}` 只读查询，页面刷新可恢复结果；成功/失败操作提示统一从顶部弹出并自动关闭。

```powershell
docker compose --env-file .env.team stop grading-worker
docker compose --env-file .env.team start grading-worker
```

RabbitMQ management：<http://127.0.0.1:15673>，使用私有配置中的 RabbitMQ 账号。停 worker 后任务保持待处理，恢复后自动完成；三条核心判据、队列/死信观测和失败记录见 [Class08 验收记录](docs/lesson-08/README.md)。

`.env.example` 列出的 `GRADING_*` 参数由 Compose 同步传入 Web/worker；worker 不运行材料恢复或 Qdrant 初始化。仅重建后端后若前端出现 502，执行 `docker compose --env-file .env.team restart frontend` 刷新 Nginx 上游解析。

## 检查与测试

在仓库根目录执行，需要 Node.js 22.22.2+、Java 17、Python 3.11+ 和 OpenSpec CLI；容器检查另需 Docker Engine：

```powershell
npm.cmd --prefix frontend ci
python -m pip install -r apitest/requirements.txt -r scripts/requirements-quality.txt
python scripts/check.py
$env:TESTCONTAINERS_API_VERSION='1.44'
python scripts/check.py --mode integration
$env:APITEST_ENV_FILE='.env.team'
python scripts/check.py --mode api
python scripts/scan.py
```

Windows本机Testcontainers探测Docker返回400时，在运行Python的同一个PowerShell终端设置 `$env:TESTCONTAINERS_API_VERSION='1.44'`。此参数只影响测试客户端，不改Docker服务；仅写入`.env.team`不会被`check.py`自动读取。安全门禁的扫描阶段输出写入日志，结束后才打印阶段结果；历史扫描及依赖检查可能持续数分钟，暂无终端输出不等于卡死。

默认 `unit` 强制前后端覆盖率：前端行80%/分支70%/语句75%/函数65%，后端全生产类的非容器单测行55%/分支45%。`integration` 使用独立容器，包含三接口受控性能预算（P95≤500ms、QPS≥10、错误率0），不调用真实模型。范围及基线见[本轮评审](reports/review-06.md)。`api` 需按 [接口说明](apitest/README.md) 准备运行中应用、账号和材料；`all` 顺序执行三组，失败即停止。`scan.py` 执行代码规范、依赖漏洞和静态检查，Java 依赖默认使用 OSV，OWASP 为可选补充。退出码：0 通过、1 检查失败、2 参数/环境缺失。原始输出在 `backend/target/check-logs/`，后端报告在 `backend/target/surefire-reports/`，接口报告在 `apitest/reports/`。

Class08 验收入口为 `python scripts/lesson08_acceptance.py basic --env-file .env.team`，支持 `pending/wait/duplicate/report`；默认从所选文件读取网页、数据库和 RabbitMQ 管理端口，地址也可用 `--base-url/--management-url` 覆盖。扫描另需 Ruff/pip-audit，建议安装在独立虚拟环境；实际结果与未执行项见 [Class08 评审](docs/lesson-08/review.md)。

安全自查入口为 `python scripts/security_precheck.py --env-file .env.team`，可用 `--checks access` 只检查授权、`--checks audit` 检查技能审计和拒绝回查；全项会暂时停启本团队 worker 并调用模型，应在无人工提交时执行。密钥与依赖合并入口为 `python scripts/check_security.py --env-file .env.team`，需先构建前端、准备 Gitleaks 镜像，范围及退出码见[扫描说明](reports/security-baseline.md)。

Class09 安全门禁为：

```powershell
make check-security
# Windows 无 GNU make 时使用等价入口：
python scripts/security_gate.py --env-file .env.team
# 确有已批准例外时显式指定：
# make check-security SECURITY_EXCEPTIONS=security-exceptions.json
```

门禁依次执行密钥/依赖扫描、SEC-01～04 访问检查、SEC-07 审计检查、常驻安全反例和脚本测试，任一步骤失败或未完成即非零退出；退出码 0 通过、1 检查失败、2 环境/范围未完成。受控红绿证据使用 `--fault-stage <stage>` 的合成故障，不使用真实密钥；每次摘要写入 `backend/target/security-gate/`。`make check` 等价于 `python scripts/check.py --mode all`。审计查询 `GET /api/audit/events` 仅教师本班可用，支持技能、操作人和时间窗过滤。

历史 `security-exceptions.json` 保留2026-11-18的批准及2026-12-18到期日；当前定向升级后的npm审计已为0，默认门禁不再携带该例外。需要例外时须显式指定，错误响应、未知公告和不完整传播链均拒绝；例外通过不等于零告警。

Class10 的压测、观测和镜像入口：

```powershell
make bench          # python scripts/bench.py --env-file .env.team
make observe        # python scripts/observe.py --env-file .env.team
make build-images   # GIT_COMMIT/IMAGE_TAG 传入三个镜像
make pipeline       # 功能门禁 -> 安全门禁 -> 镜像构建（本机等价流水线）
```

`scripts/bench.py` 需要可读且初始为空的队列，默认保留 worker，在任务终态后清理；不传预算时仅测量，显式加 `--budgets scripts/quality-gates.json` 才执行性能阈值判定，预算超标返回1。`scripts/observe.py` 从已有消息、JSON 日志和 RabbitMQ 管理 API 生成技能面板，使用 `--alert-webhook` 发送告警。查询向量缓存由 `EMBEDDING_CACHE_SIZE` 控制，默认 256，设为 0 可关闭。

GitHub Actions配置在原必需job内加入覆盖率、受控性能、静态/依赖与仓库密钥扫描，检查名称保持不变。仓库密钥入口是 `python scripts/check_security.py --only repository`，检查完整历史、公开文件和构建产物，不读私有配置或现有服务日志；完整运行态安全门禁仍在独立环境执行。用户已确认本轮PR检查通过，并按一次性调整完成发起方人工复核，详见本轮评审；该PR已由用户确认合入，后续变更按项目评审规则执行。运行结果见[流水线记录](reports/pipeline.md)及[Class10 记录](docs/lesson-10/README.md)。 最终功能分项与完整运行态安全门禁通过记录见[review-06第10节](reports/review-06.md#10-最终候选验收与报告2026-12-09)，[项目报告](report.md)已附录屏链接。

## 开发与安全

项目继承 CampusClaw 的代码与功能，Git 历史从团队项目启动提交开始保留。新增业务通过 OpenSpec change 评审、实现与验收。运行基线实现与验收进度见[项目状态](docs/project-status.md)，日志字段、版本覆盖和回滚流程见[运维规范](docs/standards/05-operations.md)。

`.env`、`.env.team` 等私有配置、真实凭据与个人学习数据不得提交。演示种子仅用于本地或课堂环境，公开部署应关闭演示初始化。项目采用 [MIT 许可证](LICENSE)。
