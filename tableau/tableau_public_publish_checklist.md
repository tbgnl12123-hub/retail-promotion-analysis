# Tableau Public 发布检查清单

## 这次遇到的问题

恢复昨天自动保存的工作簿时，Tableau Public 提示：

```text
保存到 Tableau Public 的工作簿必须使用活动 Tableau 数据提取。
数据源 Clipboard_20260610T174156 不是活动数据提取。
```

原因是昨天为了绕过文件连接卡顿，使用了剪贴板数据源 `Clipboard_...`。剪贴板数据源适合临时探索，但不适合作为 Tableau Public 最终发布数据源。

## 正确发布路径

1. 打开 Tableau Public，新建工作簿。
2. 选择 `连接` -> `到文件` -> `文本文件`。
3. 优先连接以下轻量 CSV：
   - `tableau/data/kpi_summary.csv`
   - `tableau/data/monthly_trend.csv`
   - `tableau/data/promotion_effectiveness.csv`
   - `tableau/data/category_store_diagnosis.csv`
   - `tableau/data/recommendation_matrix.csv`
4. 在数据源页面确认使用 `数据提取`，不要使用剪贴板连接。
5. 按 `dashboard_build_guide.md` 搭建四页仪表板。
6. 发布前逐页检查：
   - 顶部筛选器是否可用。
   - 主图点击是否能联动辅助图表。
   - Tooltip 是否解释了促销判断口径。
   - “经营建议”页是否能从气泡矩阵联动到建议表。
7. 发布到 Tableau Public 后，把公开链接补到 `tableau/README.md` 和项目 README。

## 发布前本地预览

如果 Tableau Public UI 卡顿，可以先打开：

```text
tableau/interactive_preview.html
```

这个文件用同一组聚合 CSV 生成，包含页面切换、筛选器、点击联动和 Tooltip，可作为最终 Tableau 看板的交互与视觉参照。

## 面试讲解重点

- 数据规模：PySpark 清洗 19,454,838 条销售记录。
- 分析口径：促销判断来自 `promo_bin` 与折扣证据，不简单等同于促销类型字段是否为空。
- 核心发现：促销销售额占比约 26.1%，但低库存率约 55.1%，促销投放需要和库存补货一起判断。
- 业务闭环：用 `priority_score` 和 `recommended_action` 把分析转化为“优先投入 / 观察优化 / 谨慎投放”。
