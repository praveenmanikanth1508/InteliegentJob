import duckdb
import os

# Configuration
PROJECT_ROOT = '../../'
BRONZE_FILE = os.path.join(PROJECT_ROOT, 'data/bronze/sponsorship_master.parquet')
SILVER_FILE = os.path.join(PROJECT_ROOT, 'data/silver/company_mapping.parquet')
GOLD_DIR = os.path.join(PROJECT_ROOT, 'data/gold')
INSIGHTS_FILE = os.path.join(GOLD_DIR, 'sponsorship_insights.parquet')

def generate_gold_insights():
    # Ensure gold directory exists
    os.makedirs(GOLD_DIR, exist_ok=True)
    
    print("🦆 Connecting to DuckDB...")
    con = duckdb.connect(database=':memory:') # We use in-memory for speed

    print("📊 Running Gold Layer Aggregations...")
    
    # The SQL Logic:
    # 1. Join Bronze (Data) with Silver (Mapping) on the messy H1B name
    # 2. Filter for High/Medium confidence matches
    # 3. Group by the Canonical Name to get totals
    # 4. Calculate a "Sponsorship Tier" based on filings and salary
    
    query = f"""
    WITH linked_data AS (
        SELECT 
            m.canonical_name,
            b.filings_count,
            b.avg_annual_wage,
            b.source_category,
            m.match_score
        FROM read_parquet('{BRONZE_FILE}') b
        JOIN read_parquet('{SILVER_FILE}') m 
          ON b.employer_name = m.h1b_employer_name
        WHERE m.confidence IN ('high', 'medium')
    ),
    company_stats AS (
        SELECT 
            canonical_name,
            SUM(filings_count) as total_filings,
            ROUND(AVG(avg_annual_wage), 2) as avg_wage,
            COUNT(DISTINCT source_category) as category_count,
            MAX(match_score) as best_match_score
        FROM linked_data
        GROUP BY 1
    )
    SELECT 
        *,
        CASE 
            WHEN total_filings > 100 AND avg_wage > 140000 THEN 'Tier 1: Elite Sponsor'
            WHEN total_filings > 50 THEN 'Tier 2: Strong Sponsor'
            WHEN total_filings > 10 THEN 'Tier 3: Occasional Sponsor'
            ELSE 'Tier 4: Low Volume'
        END as sponsorship_tier
    FROM company_stats
    ORDER BY total_filings DESC
    """
    
    # Execute and Save
    print(f"💾 Saving Gold insights to {INSIGHTS_FILE}...")
    con.execute(f"COPY ({query}) TO '{INSIGHTS_FILE}' (FORMAT PARQUET)")
    
    # Display Preview for User
    print("\n🏆 Top 10 H1B Targets (Gold Layer Preview):")
    preview = con.execute(query).fetchdf().head(10)
    print(preview[['canonical_name', 'total_filings', 'avg_wage', 'sponsorship_tier']].to_string(index=False))

if __name__ == "__main__":
    generate_gold_insights()
