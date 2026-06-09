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

部分浏览器下载并解压后，`sales.csv` 可能会变成嵌套目录：

```text
archive-3/sales.csv/sales.csv
```

这种情况下，把内部的 `sales.csv` 复制到标准目录即可：

```bash
cp archive-3/sales.csv/sales.csv data/raw/retail_sales_data/sales.csv
cp archive-3/product_hierarchy.csv data/raw/retail_sales_data/product_hierarchy.csv
cp archive-3/store_cities.csv data/raw/retail_sales_data/store_cities.csv
```

也可以在运行清洗脚本时通过 `--sales-path` 显式传入内部文件路径。

## 数据提交规则

`data/raw/` 与 `data/processed/` 中的大文件不提交到 Git。仓库通过脚本、文档和样例数据保证项目可复现。
