"""Test script to verify duplicate date handling"""
from parser import parse_auction_data
import sys
import glob
import os

# Find the XLS file using glob
search_path = r"d:\Projects\Documents work comp\ITBI_Runbook\extracted\20260629_094333\*.xls"
xls_files = glob.glob(search_path)

if not xls_files:
    print(f"No XLS files found in: {search_path}")
    sys.exit(1)

xls_file = xls_files[0]
print(f"Found file: {xls_file}")
print(f"File exists: {os.path.exists(xls_file)}")

print("Testing parser with duplicate date handling...")
print(f"File: {xls_file}\n")

# Parse the data
result = parse_auction_data(xls_file)

if result:
    print(f"\n[SUCCESS] Successfully processed {len(result)} ISINs")

    # Check if IT0005707689 is in the results
    if 'IT0005707689' in result:
        print("\n[FOUND] IT0005707689 (the ISIN with duplicate dates)")
        isin_data = result['IT0005707689']

        # Show time series info
        for ts_type, ts_df in isin_data['time_series'].items():
            print(f"\n  {ts_type}: {len(ts_df)} unique dates")
            # Show dates with values
            for idx, row in ts_df.iterrows():
                print(f"    {row['date']}: {row['value']}")
    else:
        print("\n[ERROR] IT0005707689 not found in results")
        print(f"  Available ISINs: {list(result.keys())[:5]}...")

    # Show all ISINs with duplicate dates
    print("\n[INFO] ISINs with duplicate dates that were aggregated:")
    for isin, data in result.items():
        if 'time_series' in data:
            # Check if any time series was aggregated
            first_ts = list(data['time_series'].values())[0]
            print(f"  {isin}: {len(first_ts)} unique dates in final data")

    sys.exit(0)
else:
    print("\n[ERROR] Parsing failed")
    sys.exit(1)
