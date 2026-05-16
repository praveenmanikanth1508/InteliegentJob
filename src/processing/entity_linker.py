import pandas as pd
import yaml
import os
from rapidfuzz import process, fuzz
from datetime import datetime

# Configuration
PROJECT_ROOT = '../../'
BRONZE_FILE = os.path.join(PROJECT_ROOT, 'data/bronze/sponsorship_master.parquet')
PORTALS_FILE = os.path.abspath(os.path.join(os.getcwd(), '../../../../portals.yml'))
SILVER_DIR = os.path.join(PROJECT_ROOT, 'data/silver')
MAPPING_FILE = os.path.join(SILVER_DIR, 'company_mapping.parquet')

def load_canonical_names():
    """Extracts unique company names from portals.yml."""
    with open(PORTALS_FILE, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    names = [c['name'] for c in config.get('tracked_companies', []) if 'name' in c]
    # Also add some common abbreviations/aliases if needed
    return list(set(names))

def link_entities():
    # Ensure silver directory exists
    os.makedirs(SILVER_DIR, exist_ok=True)
    
    # 1. Load Data
    print(f"📖 Loading Bronze data from {BRONZE_FILE}...")
    bronze_df = pd.read_parquet(BRONZE_FILE)
    h1b_names = bronze_df['employer_name'].unique()
    
    print(f"📖 Loading Canonical names from {PORTALS_FILE}...")
    canonical_names = load_canonical_names()
    
    print(f"🔍 Found {len(h1b_names)} unique H1B employers and {len(canonical_names)} target companies.")

    # 2. Fuzzy Matching
    results = []
    print("🧠 Performing fuzzy matching (this may take a minute)...")
    
    for h1b_name in h1b_names:
        # We use extractOne to find the single best match
        # scorer=fuzz.WRatio is good for handling different cases and partial matches
        match = process.extractOne(h1b_name, canonical_names, scorer=fuzz.WRatio)
        
        if match:
            target_name, score, index = match
            results.append({
                'h1b_employer_name': h1b_name,
                'canonical_name': target_name,
                'match_score': score,
                'linked_at': datetime.now()
            })

    # 3. Create Mapping DataFrame
    mapping_df = pd.DataFrame(results)
    
    # 4. Categorize by Confidence (Senior Move)
    # This allows us to filter for high-confidence joins later
    mapping_df['confidence'] = 'low'
    mapping_df.loc[mapping_df['match_score'] >= 90, 'confidence'] = 'high'
    mapping_df.loc[(mapping_df['match_score'] >= 75) & (mapping_df['match_score'] < 90), 'confidence'] = 'medium'

    # 5. Save to Silver
    print(f"💾 Saving mapping table to {MAPPING_FILE}...")
    mapping_df.to_parquet(MAPPING_FILE, index=False)
    
    # Summary Stats
    high_conf = len(mapping_df[mapping_df['confidence'] == 'high'])
    print(f"✅ Mapping complete. High confidence matches: {high_conf}/{len(h1b_names)}")

if __name__ == "__main__":
    link_entities()
