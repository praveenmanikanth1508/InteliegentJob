# H1B Labor Market Intelligence Pipeline 

A production-grade Medallion Architecture (Bronze/Silver/Gold) data pipeline for analyzing US H1B sponsorship trends, optimized for local-first high-performance analytics.

## 🏗️ Architecture
This project implements an **End-to-End Medallion Pipeline** to transform messy USCIS disclosure records into actionable market insights.

*   **Bronze (Raw):** Multi-source ingestion of 400k+ records from USCIS Labor Condition Applications (LCA).
*   **Silver (Cleaned):** A robust data quality layer implementing **Entity Linking** via fuzzy matching (`RapidFuzz`) to normalize employer names and SOC occupation codes.
*   **Gold (Insights):** Optimized analytical layer using **DuckDB** for vectorized SQL aggregations, calculating sponsorship probability and market salary distributions.

## 🛠️ Tech Stack
*   **Core:** Python 3.11+
*   **Processing Engine:** **DuckDB** (OLAP) & Pandas
*   **Orchestration:** Apache Airflow (DAGs for incremental batch refresh)
*   **Storage:** Apache Parquet (Columnar storage)
*   **Frontend:** Streamlit (Gold-layer dashboard)
*   **Quality:** Custom multi-line currency parsers and schema validation.

## 📊 Key Highlights & Metrics
*   **Scale:** Ingested and processed 400k+ historical filings consolidated into 17,812 master records.
*   **Performance:** Achieved **37.8x faster** query latency using DuckDB's vectorized execution (0.025s) vs traditional Pandas row-based processing (0.977s).
*   **Data Integrity:** Resolved name ambiguity across 13,359 unique employer records via the Entity Linking layer.
*   **Deduplication:** **99.5% reduction** in unique employer noise via fuzzy canonical mapping.

## 🚀 Getting Started
1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Run the pipeline: `python src/run_pipeline.py`


