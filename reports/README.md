# 验证与评审记录

先看[本轮门禁补强评审](review-06.md)。历史记录按各自日期和候选版本有效，不把早期“待确认”或旧依赖例外作为当前结论。

| 内容 | 主要记录 |
| --- | --- |
| 本轮依赖、覆盖率、性能、扫描与CI配置 | [review-06](review-06.md)；成员审阅、远端PR和最终录屏待完成。 |
| AI/脚本及成员复核 | [Class08独立复现](review-01.md)、[Class09自审](review-02.md)、[脚本发现](review-03.md)、[独立技术复核及11月16日归档结论](review-04.md)、[Class10原候选自审](review-05.md)。 |
| 并发、事务、权限 | [并发](risk-concurrency.md)、[事务](risk-transaction.md)、[权限](risk-authz.md)。 |
| 门禁失败、修复与CI | [红绿记录](gate-red-green.md)、[流水线](pipeline.md)、[启动与干净副本复现](boot-reproduce.md)。 |
| 依赖和安全 | [扫描基线及最新补充](security-baseline.md)、[修复历史](security-fix-log.md)、[自查](security-precheck.md)、[审计回查](audit-recheck.md)、[输入反例](injection-cases.md)。 |
| 性能与观测 | [压测及受控预算](bench.md)、[观测告警](observe-alert.md)、[技能快照](observe-dashboard.html)、[告警快照](observe-alert-window.html)。 |
| 返工和质量样本 | [具体返工](rework-01.md)、[检索问题集（不是执行结果）](retrieval-questions.md)、[教师参考配置历史实验及威胁模型更正](sec08-experiment.md)。 |

原始日志、机器报告与合成数据登记保存在既有忽略目录。公开记录保留范围、命令、版本、判据和结果，不上传私有配置、真实作答或敏感日志。CI日志保留14天、制品记录30天；关键结论在这些文本中保留，不能只依赖临时下载链接。
