# Tableau Dashboard Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Tableau-ready portfolio delivery pack with aggregate CSVs, calculated fields, visual style guidance, and a four-page dashboard build guide.

**Architecture:** Keep full Spark outputs in ignored `data/processed/`, then generate small commit-friendly aggregate CSVs under `tableau/data/`. Use a pandas chunked export script so the project remains reproducible without loading 19M rows into memory.

**Tech Stack:** Python 3.11, pandas, pytest, Spark-generated CSV outputs, Tableau Desktop/Public.

---

### Task 1: Tableau Aggregate Export Script

**Files:**
- Create: `src/tableau/export_tableau_data.py`
- Create: `tests/test_tableau_exports.py`
- Modify: `.gitignore`

- [ ] Add pure pandas aggregation functions for KPI, monthly trend, promotion effectiveness, category/store diagnosis, and recommendation matrix.
- [ ] Add tests using small in-memory DataFrames to verify promotion revenue share, low stock rate, monthly grouping, and recommendation action labels.
- [ ] Run `conda run -n retail-promo pytest tests/test_tableau_exports.py -v`.
- [ ] Allow `tableau/data/*.csv` in `.gitignore` while keeping global CSV ignores.

### Task 2: Generate Tableau Data Sources

**Files:**
- Create: `tableau/data/kpi_summary.csv`
- Create: `tableau/data/monthly_trend.csv`
- Create: `tableau/data/promotion_effectiveness.csv`
- Create: `tableau/data/category_store_diagnosis.csv`
- Create: `tableau/data/recommendation_matrix.csv`

- [ ] Run `conda run -n retail-promo python src/tableau/export_tableau_data.py`.
- [ ] Verify each CSV exists and contains rows.
- [ ] Inspect the KPI output for total rows `19454838` and promotion revenue share near `0.2608`.

### Task 3: Tableau Documentation Pack

**Files:**
- Create: `tableau/calculated_fields.md`
- Create: `tableau/dashboard_build_guide.md`
- Create: `tableau/style_guide.md`
- Modify: `tableau/README.md`
- Modify: `README.md`

- [ ] Document Tableau calculated fields in Chinese.
- [ ] Document the four dashboard pages with exact chart types, dimensions, measures, filters, color usage, and layout order.
- [ ] Document the visual style system and page-level polish rules.
- [ ] Update README and Tableau README to point at the new aggregate data and guide files.

### Task 4: Verification

**Files:**
- No new files.

- [ ] Run `conda run -n retail-promo python -m py_compile src/tableau/export_tableau_data.py tests/test_tableau_exports.py`.
- [ ] Run `conda run -n retail-promo pytest tests/test_tableau_exports.py tests/test_data_quality.py -v`.
- [ ] Run `git diff --check`.
- [ ] Report generated files and manual commit command.
