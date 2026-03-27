"""
Download comprehensive WHO data from the GHO OData API for years 2000-2025.
Merges multiple health indicators into a single CSV similar to the original Life Expectancy dataset.
"""
import ssl
import json
import urllib.request
import pandas as pd
import numpy as np
import time

ssl._create_default_https_context = ssl._create_unverified_context

BASE_URL = "https://ghoapi.azureedge.net/api"

# WHO GHO Indicator codes mapped to our column names
INDICATORS = {
    "WHOSIS_000001": "life_expectancy",          # Life expectancy at birth (years)
    "WHOSIS_000002": "life_expectancy_male",      # Life expectancy at birth - Male
    "WHOSIS_000003": "life_expectancy_female",    # Life expectancy at birth - Female
    "MDG_0000000001": "infant_deaths",            # Infant mortality rate (per 1000 live births)
    "WHOSIS_000004": "adult_mortality",            # Adult mortality rate (per 1000)
    "SA_0000001688": "alcohol",                    # Total alcohol per capita consumption
    "NCD_BMI_30A":   "bmi_overweight",            # Prevalence of overweight (BMI >= 25)
    "WHS7_143":      "hepatitis_b",               # HepB immunization coverage (%)
    "WHS4_544":      "measles_immunization",       # Measles immunization coverage (%)
    "WHS8_110":      "polio",                      # Pol3 immunization coverage (%)
    "WHS4_128":      "diphtheria",                 # DTP3 immunization coverage (%)
    "WHS7_156":      "hiv_prevalence",             # HIV prevalence (%)
    "GHED_CHEGDP_SHA2011": "health_expenditure_gdp",  # Current health expenditure (% of GDP)
    "HWF_0006":      "physicians_density",         # Physicians density (per 10000 pop)
    "WHS9_85":       "population_using_safe_water", # Population using safely managed drinking water (%)
    "SE_XPD_TOTL_GD_ZS": "education_expenditure",  # Government expenditure on education (% of GDP)
    "SP_DYN_TFRT_IN": "fertility_rate",            # Total fertility rate
}

def fetch_indicator(indicator_code, col_name):
    """Fetch a single WHO indicator for all countries, years 2000-2025."""
    url = f"{BASE_URL}/{indicator_code}"
    print(f"  Fetching {col_name} ({indicator_code})...")
    
    all_records = []
    next_url = url
    
    while next_url:
        try:
            req = urllib.request.Request(next_url)
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode('utf-8'))
                records = data.get('value', [])
                all_records.extend(records)
                next_url = data.get('@odata.nextLink', None)
        except Exception as e:
            print(f"    Error fetching {indicator_code}: {e}")
            break
    
    if not all_records:
        print(f"    No data found for {indicator_code}")
        return pd.DataFrame()
    
    rows = []
    for r in all_records:
        try:
            year = int(r.get('TimeDim', 0))
            if 2000 <= year <= 2025:
                country = r.get('SpatialDim', '')
                value = r.get('NumericValue', None)
                if country and value is not None and len(country) == 3:  # ISO3 country codes only
                    # For life expectancy, filter to "Both sexes" if Dim1 exists
                    dim1 = r.get('Dim1', '')
                    if indicator_code in ['WHOSIS_000001'] and dim1 and dim1 != 'SEX_BTSX':
                        continue
                    if indicator_code in ['WHOSIS_000002'] and dim1 and dim1 != 'SEX_MLE':
                        continue
                    if indicator_code in ['WHOSIS_000003'] and dim1 and dim1 != 'SEX_FMLE':
                        continue
                    if indicator_code in ['WHOSIS_000004'] and dim1 and dim1 != 'SEX_BTSX':
                        continue
                    rows.append({
                        'country_code': country,
                        'year': year,
                        col_name: float(value)
                    })
        except (ValueError, TypeError):
            continue
    
    df = pd.DataFrame(rows)
    if not df.empty:
        # Remove duplicates (keep first)
        df = df.drop_duplicates(subset=['country_code', 'year'], keep='first')
        print(f"    Got {len(df)} records for {col_name}")
    return df


def get_country_names():
    """Fetch official WHO country names and their ISO3 codes."""
    url = f"{BASE_URL}/DIMENSION/COUNTRY/DimensionValues"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            records = data.get('value', [])
            mapping = {}
            for r in records:
                code = r.get('Code', '')
                title = r.get('Title', '')
                if len(code) == 3 and title:
                    mapping[code] = title
            return mapping
    except Exception as e:
        print(f"Error fetching country names: {e}")
        return {}


def main():
    print("=" * 60)
    print("WHO Global Health Observatory Data Downloader")
    print("Fetching data for years 2000-2025")
    print("=" * 60)
    
    # Step 1: Fetch country name mapping
    print("\n[1/3] Fetching country names...")
    country_map = get_country_names()
    print(f"  Found {len(country_map)} countries")
    
    # Step 2: Fetch each indicator
    print("\n[2/3] Fetching health indicators...")
    base_df = None
    
    for indicator_code, col_name in INDICATORS.items():
        df = fetch_indicator(indicator_code, col_name)
        time.sleep(0.5)  # Be polite to the API
        
        if df.empty:
            continue
            
        if base_df is None:
            base_df = df
        else:
            base_df = pd.merge(base_df, df, on=['country_code', 'year'], how='outer')
    
    if base_df is None or base_df.empty:
        print("ERROR: No data could be fetched. Check your internet connection.")
        return
    
    # Step 3: Add country names and clean up
    print("\n[3/3] Cleaning and saving...")
    base_df['country'] = base_df['country_code'].map(country_map)
    base_df = base_df.dropna(subset=['country'])  # Remove entries without a country name
    
    # Reorder columns
    cols = ['country', 'country_code', 'year'] + [c for c in base_df.columns if c not in ['country', 'country_code', 'year']]
    base_df = base_df[cols].sort_values(['country', 'year']).reset_index(drop=True)
    
    # Save raw data
    base_df.to_csv("WHO_Life_Expectancy.csv", index=False)
    print(f"\nSaved WHO_Life_Expectancy.csv")
    print(f"  Shape: {base_df.shape}")
    print(f"  Years: {base_df['year'].min()} - {base_df['year'].max()}")
    print(f"  Countries: {base_df['country'].nunique()}")
    print(f"  Columns: {base_df.columns.tolist()}")
    
    # Also create cleaned version (fill missing values)
    numeric_cols = base_df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if col != 'year':
            base_df[col] = base_df.groupby('country')[col].transform(lambda x: x.fillna(x.mean()))
            base_df[col] = base_df[col].fillna(base_df[col].mean())
    
    base_df.to_csv("Cleaned_Life_Expectancy.csv", index=False)
    print(f"Saved Cleaned_Life_Expectancy.csv (missing values filled)")
    print("\nDone!")


if __name__ == "__main__":
    main()
