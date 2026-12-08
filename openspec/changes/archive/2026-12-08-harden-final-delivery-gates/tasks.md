## 1. 安全修正

- [x] 1.1 增加审计错误、未知公告和传播链反例，记录修前失败并修复解析；verify：python -m unittest discover -s scripts/tests -p test_security_exceptions.py。
- [x] 1.2 定向更新前端开发依赖及锁文件；verify：npm audit --audit-level=high、前端测试/构建，保留实际严重性。
- [x] 1.3 修复两处 Linux Maven wrapper 调用并增加仓库密钥扫描模式；verify：聚焦脚本测试、独立 Docker 扫描，不读取私有配置。

## 2. 覆盖率与性能

- [x] 2.1 增加前后端覆盖率报告，先记录基线再固定阈值并接入 unit；verify：unit 实际通过及强制更高阈值的受控失败，检查新报告。
- [x] 2.2 为 bench 增加 P95/QPS/错误率预算失败判定，补边界与非法参数测试；verify：test_bench.py 正反例。
- [x] 2.3 增加独立 MySQL 受控接口性能测试；verify：integration 实际运行，输出三接口负载/指标及预算，超标判据测试可红。

## 3. CI 与交付

- [x] 3.1 在现有必需 job 接入扫描、覆盖率和受控性能，保留 job 名称；verify：检查工作流依赖/失败传播，并在可用环境运行等价入口。
- [x] 3.2 运行受影响测试、静态/依赖/密钥扫描及规格校验；verify：记录命令、退出码、范围和未完成项，不以旧报告替代。
- [x] 3.3 更新 README、状态与 reports 索引；verify：相对链接、git diff --check、报告事实与实测一致。
- [ ] 3.4 最终成员审阅和远端 PR 检查；verify：由实际成员确认并提供远端结果，本地代理不代签、不自行推送或归档。

归档备注（2026-12-08）：用户明确要求同步、归档并本地提交；3.4保留未完成，后续成员审阅与远端检查单独跟进，不记为通过。
