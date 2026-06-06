# Retail Promotion Effectiveness Analysis Design

## Project Positioning

This project is a portfolio-grade data analysis case for entry-level data analyst roles. It will analyze whether retail promotions are effective, which products and stores benefit most from promotions, and where promotion resources should be optimized.

The business framing is new retail / ecommerce-style promotion operations. The dataset may come from a retail scenario rather than a pure ecommerce marketplace, because promotion analysis needs fields such as promotion type, price, inventory, product hierarchy, and store attributes.

## Recommended Dataset Direction

Use Kaggle's `Retail Sales Data` by Berkay Alan as the main dataset:

- Source: `https://www.kaggle.com/datasets/berkayalan/retail-sales-data`
- License: CC0 Public Domain
- Scenario: Turkish retail company sales data
- Time range: 2017 through 2019
- Main files: `sales.csv`, `product_hierarchy.csv`, `store_cities.csv`

This dataset fits the project because it has the fields needed for promotion effectiveness analysis:

- Daily sales data at date, store, and product grain
- Product metadata such as category or hierarchy
- Store metadata such as city, store type, and store size
- Promotion fields such as promotion flag, promotion type, discount bin, or campaign indicator
- Operational fields such as stock, price, or inventory level

Primary dataset:

- Kaggle Retail Sales Data by Berkay Alan

Fallback candidates:

- A retail sales promotion and demand forecasting dataset with explicit promotion fields, only if the primary Kaggle download is unavailable
- A store sales dataset with promotion indicators, only if the primary Kaggle download is unavailable
- A Superstore-style dataset only if the project pivots from promotion effectiveness to discount and profit analysis

## Core Business Questions

The project will answer four questions:

1. Did promotions improve sales performance compared with non-promotion periods?
2. Which promotion types, product categories, stores, and time periods performed best?
3. Did promotions create operational risks such as inventory pressure, low stock, or post-promotion sales decline?
4. What should the business do in the next promotion cycle?

## Analysis Grain And Data Model

The main analysis table will use this grain:

```text
date x store_id x product_id
```

The PySpark pipeline will build a curated wide table containing:

- Date attributes: date, year, month, week, weekday, season
- Product attributes: product_id, product category, product hierarchy fields
- Store attributes: store_id, city, store type, store size
- Sales metrics: sales quantity, revenue, average selling price
- Promotion attributes: promotion flag, promotion type, discount or promotion bin
- Inventory attributes: stock level, low-stock flag, inventory risk proxy
- Derived fields: promotion sales share, promotion uplift proxy, post-promotion decline flag

## Metrics

### Sales Performance

- Revenue
- Sales quantity
- Average selling price
- Promotion sales share
- Monthly and quarterly sales trends
- Category, city, and store-level sales contribution

### Promotion Effectiveness

- Promotion-period revenue versus non-promotion revenue
- Promotion-period sales quantity versus non-promotion sales quantity
- Promotion uplift proxy by product, category, store, city, and promotion type
- Best and worst promotion combinations
- Promotion effectiveness ranking

### Operational Risk

- Low-stock rate during promotions
- Inventory pressure proxy
- Post-promotion sales decline
- Products with high promotion dependency
- Stores with high promotion exposure but weak sales improvement

## Technical Architecture

The project pipeline is:

```text
Kaggle raw CSV files
  -> PySpark cleaning and joining
  -> curated wide table and Tableau-ready summary tables
  -> Python exploratory analysis
  -> Tableau dashboard
  -> README, findings, and resume-ready project summary
```

PySpark will be used for:

- Loading raw CSV data
- Standardizing column names and data types
- Handling missing values
- Removing duplicate records
- Joining sales, product, store, and promotion data
- Creating date features
- Building promotion flags and derived metrics
- Exporting processed CSV or Parquet outputs

Python notebooks will be used for:

- Exploratory data analysis
- Data quality checks
- Metric validation
- Visual checks before Tableau
- Business insight discovery

Tableau will be used for the final dashboard and storytelling layer.

## Repository Structure

```text
retail-promotion-analysis/
  data/
    raw/
    processed/
  src/
    spark/
    utils/
  notebooks/
  tableau/
  docs/
  tests/
  README.md
```

Planned file responsibilities:

- `src/spark/clean_retail_sales.py`: PySpark ETL script for loading, cleaning, joining, and exporting curated data
- `src/utils/data_quality.py`: reusable checks for nulls, duplicates, grain validation, and metric sanity checks
- `notebooks/promotion_analysis.ipynb`: EDA, metric validation, and insight discovery
- `tableau/`: Tableau workbook, dashboard screenshots, and a short dashboard design note
- `docs/metrics_definition.md`: metric formulas and business definitions
- `README.md`: project overview, business questions, methods, dashboard screenshots, findings, and recommendations

## Tableau Dashboard Design Requirements

The Tableau deliverable must be visually polished enough to serve as a portfolio centerpiece. It should avoid a default chart dump and instead use a clean business dashboard style.

Dashboard requirements:

- Use a restrained, professional palette with clear accent colors for promotion versus non-promotion comparison
- Use consistent spacing, typography, chart titles, and number formats
- Put KPI cards at the top only when they support the story
- Use filters for time range, city or store type, product category, and promotion type
- Use tooltips to explain metric definitions and highlight business implications
- Avoid overcrowding; each dashboard page should answer one primary question
- Include screenshots in the README so the project is visible even without opening Tableau

Recommended Tableau pages:

1. Business Overview: revenue, sales quantity, promotion sales share, trend, and category/store contribution
2. Promotion Effectiveness: uplift proxy, promotion type comparison, best and worst promoted products/stores
3. Product And Store Diagnosis: category and city/store segmentation, low-performing combinations, inventory risk
4. Business Recommendations: key findings, action priorities, and next promotion strategy

## Testing And Verification

Testing will focus on data reliability and reproducibility:

- Unit tests for reusable data quality functions
- Small sample tests for PySpark cleaning logic
- Grain checks to confirm one row per date, store, and product in the curated table
- Null and duplicate checks after joins
- Metric sanity checks, such as non-negative revenue and valid promotion flags
- Manual verification that Tableau input tables match notebook summary totals

## Final Deliverables

The finished project should include:

- Kaggle dataset source link and data dictionary summary
- PySpark cleaning and metric-building scripts
- Processed Tableau-ready data outputs
- Python EDA notebook
- Tableau workbook or Tableau Public link
- Dashboard screenshots
- README with business context, methods, findings, recommendations, and limitations
- Resume-ready project description in Chinese

## Success Criteria

The project is successful if it can demonstrate:

- Ability to define business questions and metrics
- Ability to clean and transform data with PySpark
- Ability to validate data quality and metric logic
- Ability to derive practical business insights
- Ability to create a polished Tableau dashboard
- Ability to communicate findings in a portfolio and interview setting
