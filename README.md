# 淘宝用户行为与转化分析

基于公开电商用户行为数据，完成从数据清洗、SQLite 建模、SQL 指标计算、Python 分析到 Power BI 可视化的端到端项目。项目重点回答：用户从浏览到购买的转化效率如何、流失发生在哪一环、哪些时段和品类值得重点运营、不同用户群体应采用什么策略。

## 项目结论

- 清洗后保留 498,870 条行为记录，覆盖 4,931 名用户、9 个完整自然日。
- 严格用户漏斗为：浏览 4,906 人 → 收藏/加购 4,292 人 → 购买 2,670 人；整体转化率 54.42%。
- 收藏/加购至购买环节流失 1,622 人、流失率 37.79%，是最主要的转化瓶颈。
- 购买用户共 3,347 人，其中跨日复购用户占 55.03%，人均购买事件 2.98 次。
- 事件量在 12 月 3 日达到 70,141 次；购买事件的小时峰值出现在 20 点，适合作为营销触达重点时段。
- 用户分层识别出核心购买、高频较早购买、近期购买、普通购买、高意向未购买及低意向用户，可用于差异化召回和转化运营。

## 指标口径

- 严格漏斗：同一用户依次完成 `pv → fav/cart → buy`，按去重用户计数。
- 跨日复购率：至少在两个不同日期购买的用户数 ÷ 购买用户数。
- 品类转化率：购买用户数 ÷ 浏览用户数；仅对浏览用户数不少于 100 的品类进行稳定性比较。
- 数据时间统一转换为北京时间，分析窗口为 2017-11-25 至 2017-12-03。
- 数据是按 `user_id` 取模抽样并保留入选用户完整行为，结论用于作品集方法展示，不外推至全站经营结果。

## 技术栈

Python（Pandas、Matplotlib、Seaborn）、SQL、SQLite、Jupyter Notebook、Power BI、Git。

## 项目结构

```text
ecommerce-funnel-analysis/
├─ data/                 # 原始、抽样、清洗数据与 SQLite 数据库（大文件不提交）
├─ notebooks/            # 清洗、SQL、时段、品类、分层、复购分析
├─ sql/                  # 9 组可复用 SQL 查询
├─ src/                  # 抽样、入库、Power BI 导出脚本
├─ dashboard/            # Power BI 使用的聚合数据与 PBIX 文件
└─ reports/              # 分析结果、数据质量和面试说明
```

## 运行方式

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/create_user_sample.py
python src/load_to_sqlite.py
python src/export_powerbi_data.py
jupyter notebook
```

按顺序运行 `notebooks/01_data_cleaning.ipynb` 至 `06_repurchase_retention.ipynb`。Power BI 文件位于 `dashboard/ecommerce_analysis_dashboard.pbix`。

## 分析建议

1. 优先优化“收藏/加购 → 购买”环节，通过降价提醒、购物车召回和结算流程优化降低流失。
2. 将 20—22 点作为重点运营窗口，并在活动日前后结合每日趋势监测效果。
3. 对高意向未购买用户进行定向触达；对核心与高频购买用户采用会员权益和复购激励。
4. 对品类转化率的解释同时考虑样本量，避免把小样本波动误判为真实机会。

## 局限性

数据仅覆盖 9 天，且首次观察日期不等同于注册日期，因此 D7 指标只能表示观察窗口内的回访情况，不作为正式留存率；数据缺少价格、活动、渠道和用户画像字段，无法进行收入归因或因果推断。
