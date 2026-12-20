# 广州印刷供应链市场研究 V1

[结论与三项核验](reports/FINAL_REPORT.md) · [Excel](outputs/market_analysis.xlsx) · [统一询价卡](research/suppliers/RFQ.md)

## 怎么使用

先看决策页，C5 切换基准、乐观、悲观。输入表 C 至 L 对应十个方案，第10行改商品价，第15行改整单印费，第20行跨境运，第24行获客费，第31行月单，第32行分钟，第34行机会时薪。内地金额人民币，境外收入用标注原币。切情景会按倍数进一步调整，若录入实际值请先用基准。评分表 M8 至 M17 改权重，名次列会刷新，行序保留方便追踪。试算前另存副本。

[市场](reports/01_market_overview.md) · [供应](reports/02_supply_chain.md) · [国家](reports/03_country_analysis.md) · [客户](reports/04_product_analysis.md) · [渠道](reports/05_platform_analysis.md) · [竞品](reports/06_competitor_analysis.md) · [成本](reports/07_cost_analysis.md) · [利润](reports/08_profit_model.md) · [排名](reports/09_opportunity_ranking.md) · [风险](reports/10_risk_analysis.md)

## 复算

在项目子目录下执行以下命令。PSV 是竖线分隔的 UTF-8 文本。配置用兼容 YAML 的 JSON，Python 只用标准库。网页为人工读取的公开事实摘录，未保存网页全文。下次先更新来源、原币汇率、报价、模型输入与评分。数量与报价的对应关系须人工确认，禁止把不匹配的报价自动导入。

```powershell
python scripts/sensitivity_analysis.py
python scripts/reports.py
```

以上会重新生成 CSV、模型 JSON、报告和图。财务表和排名由配置生成。报告正文为本次解读，改动配置后需重审文中静态阈值、结论与来源日期。网页不会自动更新。若需从配置重建 Excel，先备份手改的工作簿，在本机已配好 Artifact Tool 的环境下运行以下命令。

```powershell
Copy-Item scripts/build.mjs .build/build.mjs -Force
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe" .build/build.mjs
```

.build 是本地临时复算目录，node_modules 为指向已装依赖的目录联接，不随交付包分发。异机需在临时工作目录提供 @oai/artifact-tool。scripts/verify.py 对照原件与 LibreOffice 复算副本，后者位于 .build/check。Excel 修改不会反写 CSV。数据单位、时点和来源映射见 [登记表](outputs/source_registry.csv)，报价只作采集日参考。

