import pandas as pd
import duckdb
import time
import os

# Use absolute paths for the benchmark to ensure it works from any directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRONZE_FILE = os.path.join(PROJECT_ROOT, 'data/bronze/sponsorship_master.parquet').replace('\\', '/')
MAPPING_FILE = os.path.join(PROJECT_ROOT, 'data/silver/company_mapping.parquet').replace('\\', '/')

def run_benchmarks():
    if not os.path.exists(BRONZE_FILE):
        print(f"❌ Bronze file not found at {BRONZE_FILE}")
        return

    print("📊 Starting Performance Benchmarks...")
    
    # 1. Pandas Benchmark
    start_pd = time.time()
    df = pd.read_parquet(BRONZE_FILE)
    df.groupby('source_category')['avg_annual_wage'].mean()
    end_pd = time.time()
    pd_duration = end_pd - start_pd
    print(f"⏱️ Pandas Processing: {pd_duration:.4f} seconds")

    # 2. DuckDB Benchmark
    con = duckdb.connect(':memory:')
    start_duck = time.time()
    con.execute(f"SELECT source_category, AVG(avg_annual_wage) FROM read_parquet('{BRONZE_FILE}') GROUP BY 1")
    end_duck = time.time()
    duck_duration = end_duck - start_duck
    print(f"⏱️ DuckDB Processing: {duck_duration:.4f} seconds")

    # Calculate Improvement
    improvement = (pd_duration / duck_duration) if duck_duration > 0 else 0
    print(f"\n🚀 Result: DuckDB was {improvement:.1f}x faster than Pandas.")

    # 3. Data Integrity Metrics
    if os.path.exists(MAPPING_FILE):
        mapping = pd.read_parquet(MAPPING_FILE)
        unique_messy = len(mapping['h1b_employer_name'].unique())
        unique_canonical = len(mapping['canonical_name'].unique())
        dedup_pct = ((unique_messy - unique_canonical) / unique_messy) * 100
        print(f"🧹 Deduplication Ratio: {dedup_pct:.1f}% noise reduction.")

if __name__ == "__main__":
    run_benchmarks()
