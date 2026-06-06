# 数据获取说明

## 主数据集

本项目使用 Kaggle 数据集 `Retail Sales Data`：

- 地址：https://www.kaggle.com/datasets/berkayalan/retail-sales-data
- 作者：Berkay Alan
- 许可证：CC0 Public Domain
- 场景：土耳其零售公司销售数据
- 时间范围：2017 年至 2019 年

## 下载方式

优先使用 Kaggle CLI：

```bash
mkdir -p data/raw/retail_sales_data
kaggle datasets download -d berkayalan/retail-sales-data -p data/raw
unzip -o data/raw/retail-sales-data.zip -d data/raw/retail_sales_data
```

如果 Kaggle CLI 未配置，可在浏览器打开数据集页面手动下载压缩包，并解压到：

```text
data/raw/retail_sales_data/
```

## 期望文件

解压后至少应包含：

```text
data/raw/retail_sales_data/sales.csv
data/raw/retail_sales_data/product_hierarchy.csv
data/raw/retail_sales_data/store_cities.csv
```

## 数据提交规则

`data/raw/` 与 `data/processed/` 中的大文件不提交到 Git。仓库通过脚本、文档和样例数据保证项目可复现。
