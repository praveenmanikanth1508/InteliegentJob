import pandas as pd
import glob
import os
from datetime import datetime

# Configuration
# From src/ingestion/, we go up 4 levels to get to project root: src -> h1b-intelligence -> projects -> root
# Or better, use absolute paths or paths relative to the project root and run from root.
SOURCE_DIR = '../../../../data/h1b'
OUTPUT_DIR = '../../data/bronze'
OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'sponsorship_master.parquet')

def clean_currency(value):
    """Removes $, commas, and handles multi-line salary entries by averaging them."""
    if pd.isna(value) or str(value).strip() == '':
        return 0.0
    try:
        # Split by newline (master.csv has multi-line entries)
        lines = str(value).split('\n')
        numeric_vals = []
        for line in lines:
            # Remove symbols
            clean_val = line.replace('$', '').replace(',', '').strip()
            # Take the first numeric part if it's a range
            clean_val = clean_val.split(' ')[0]
            if clean_val:
                try:
                    numeric_vals.append(float(clean_val))
                except ValueError:
                    continue
        
        if not numeric_vals:
            return 0.0
        # Return the mean of all listed salaries for this employer entry
        return sum(numeric_vals) / len(numeric_vals)
    except Exception:
        return 0.0

def ingest_all():
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    csv_files = glob.glob(os.path.join(SOURCE_DIR, '*.csv'))
    all_data = []

    print(f"📂 Found {len(csv_files)} source files.")

    for file_path in csv_files:
        file_name = os.path.basename(file_path)
        category = file_name.replace('.csv', '')
        
        print(f"📖 Processing: {file_name}...")
        
        # Read CSV
        df = pd.read_csv(file_path)
        
        # 1. Rename columns to our Target Schema
        # Current columns: Rank, Employer, Filings, Job_Titles, Cities, States, Annual_Wage...
        df = df.rename(columns={
            'Employer': 'employer_name',
            'Filings': 'filings_count',
            'Annual_Wage': 'avg_annual_wage',
            'Job_Titles': 'top_job_titles',
            'States': 'location_state'
        })
        
        # 2. Select only the columns we need
        keep_cols = ['employer_name', 'filings_count', 'avg_annual_wage', 'top_job_titles', 'location_state']
        df = df[keep_cols]
        
        # 3. Apply Data Cleaning
        df['avg_annual_wage'] = df['avg_annual_wage'].apply(clean_currency)
        df['filings_count'] = pd.to_numeric(df['filings_count'], errors='coerce').fillna(0).astype(int)
        
        # 4. Add Metadata
        df['source_category'] = category
        df['ingested_at'] = datetime.now()
        
        all_data.append(df)

    # Union all DataFrames
    master_df = pd.concat(all_data, ignore_index=True)
    
    # Save to Parquet
    print(f"💾 Saving {len(master_df)} rows to {OUTPUT_FILE}...")
    master_df.to_parquet(OUTPUT_FILE, index=False)
    print("✅ Ingestion complete.")

if __name__ == "__main__":
    ingest_all()
