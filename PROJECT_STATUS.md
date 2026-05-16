# Project 1: H1B Market Intelligence Pipeline
## Architecture Plan

This project demonstrates a production-grade Data Engineering lifecycle: Ingestion -> Processing -> Storage -> Insights.

### 1. Data Flow (Medallion Architecture)
*   **Bronze (Raw):** 
    *   `data/h1b/*.csv` (Historical sponsorship data)
    *   `data/pipeline.md` (Live job URLs discovered by the scanner)
*   **Silver (Cleaned):**
    *   Normalized company names (fuzzy matching "Amazon.com Services" to "Amazon")
    *   Cleaned filing counts and salary averages.
*   **Gold (Insights):**
    *   A "Sponsorship Probability" table joining live openings with historical H1B filings.
    *   Final output: A prioritized CSV for your daily search.

### 2. Tech Stack
*   **Language:** Python 3.11+
*   **Processing:** `DuckDB` (for fast, local SQL-on-files) or `Pandas`.
*   **Quality:** `Great Expectations` or simple Python asserts for "Data Quality Gates."
*   **Automation:** A `Makefile` or `run-pipeline.py` to trigger the flow.

### 3. Repository Structure (for GitHub)
```text
projects/h1b-intelligence/
├── data/               # (Gitignored) Raw and processed data
├── src/
│   ├── ingestion/      # Scripts to fetch live job data
│   ├── processing/     # DuckDB/SQL transformations (Silver/Gold)
│   └── quality/        # Schema validation and sanity checks
├── notebooks/          # EDA (Exploratory Data Analysis)
├── tests/              # Pytest for transformation logic
├── README.md           # The "Sell": Architecture, Tech Stack, and Impact
└── PROJECT_STATUS.md   # Persistent memory for "picking up where you left off"
```

### 4. Step-by-Step Implementation
1.  **Phase 1: The "Entity Linker"** (Fuzzy matching company names between your CSV and live URLs).
2.  **Phase 2: The "Processing Engine"** (DuckDB SQL to calculate sponsorship tiers).
3.  **Phase 3: The "Quality Gate"** (Ensure no nulls in critical columns).
4.  **Phase 4: The "Deployment"** (GitHub Action to run a smoke test).

## Technical Deep Dive: The "Why"

### 1. Why Medallion Architecture?
*   **Auditability:** If a number in your final report looks wrong, you can trace it back through Gold -> Silver -> Bronze to find the source error.
*   **Efficiency:** We only do the "expensive" fuzzy matching once (Silver layer). Subsequent analysis in Gold is just fast SQL joins.

### 2. Why Fuzzy Matching (Entity Linking)?
*   **The Data Silo Problem:** In the real world, data from "Marketing" and "Finance" never match perfectly. Proving you can link "Amazon" to "Amazon.com Services LLC" is a core Senior DE skill called **Master Data Management (MDM)**.

### 3. Why DuckDB + Parquet?
*   **Columnar vs Row:** Traditional databases (Postgres) store data like a spreadsheet. Parquet stores it like a filing cabinet sorted by category. If we only need "Annual_Wage," DuckDB only reads that one "drawer," skipping everything else. This is **IO Efficiency**.

---

## Current Project State
**Phase:** 3 - Insights (Gold)
**Status:** ✅ Successfully generated `data/gold/sponsorship_insights.parquet`. 
**Achievements:**
*   Implemented a robust multi-line currency parser to handle messy H1B data.
*   Achieved accurate salary averages for major sponsors (e.g., Google avg: $197k, Amazon avg: $161k).
*   Categorized companies into Elite, Strong, and Occasional sponsorship tiers.

**Next Milestone:** Integration Complete. Project ready for GitHub.
