# ITBI Data Collection Automation

Automated data collection system for Italian Treasury Bond Index (ITBI) auction results from Banca d'Italia.

## Overview

This automation downloads, parses, and formats Italian government bond auction data into standardized DATA and META files packaged as ZIP archives, ready for upload to data management systems.

## Features

- **Automated Web Scraping**: Downloads latest auction results from Banca d'Italia website
- **Timestamped Runs**: Each execution creates timestamped folders to prevent conflicts
- **Flexible Month Selection**: Process single month, specific month, or entire year
- **Standardized Output**: Generates .xls format DATA and META files per ISIN
- **ZIP Packaging**: One ZIP file per ISIN per month containing DATA + META files
- **Data Validation**: Automatic verification of generated files

## Requirements

```bash
pip install pandas openpyxl xlwt xlrd selenium undetected-chromedriver
```

## Quick Start

1. **Configure the automation** in `config.py`:
   ```python
   # Process LATEST month (auto-detect most recent)
   TARGET_MONTH = None
   PROCESS_ALL_MONTHS = False

   # OR process specific month (e.g., September 2025)
   TARGET_MONTH = (2025, 9)
   PROCESS_ALL_MONTHS = False

   # OR process all months
   TARGET_MONTH = None
   PROCESS_ALL_MONTHS = True

   # Enable timestamped folders (recommended)
   USE_TIMESTAMPED_FOLDERS = True
   ```

2. **Run the automation**:
   ```bash
   python orchestrator.py
   ```

3. **Find your output**:
   ```
   output/YYYYMMDD_HHMMSS/
    ITBI_IT0005657348_20250930.zip
    ITBI_IT0005657348_DATA_20250930.xls
    ITBI_IT0005657348_META_20250930.xls
    ...
   ```

## Output Format

### DATA File Structure (.xls)
```
Row 1: [blank] | CODE1 | CODE2 | CODE3 | CODE4 | CODE5
Row 2: [blank] | DESC1 | DESC2 | DESC3 | DESC4 | DESC5
Row 3: DATE1   | val1  | val2  | val3  | val4  | val5
Row 4: DATE2   | val1  | val2  | val3  | val4  | val5
```

**Column Order** (fixed): OFR, MIN, MAX, REQ, ASGN
- OFR: Offered amount
- MIN: Minimum offered
- MAX: Maximum offered
- REQ: Required (demand)
- ASGN: Assigned (allocated)

### META File Structure (.xls)
5 rows (one per time series) with metadata fields:
- CODE: `{ISIN}.{SUFFIX}.ITBI.D` (e.g., `IT0005657348.OFR.ITBI.D`)
- DESCRIPTION: `ISIN:{ISIN};{Bond Description}:amounts:{metric}` (no spaces after colons)
- FREQUENCY: `D` (Daily)
- Plus 15 additional metadata fields

### ZIP Package
Each ZIP contains:
- `ITBI_{ISIN}_DATA_{YYYYMMDD}.xls`
- `ITBI_{ISIN}_META_{YYYYMMDD}.xls`

## File Organization

```
ITBI_Runbook/
 config.py                 # Configuration settings
 orchestrator.py          # Main orchestration script
 downloader.py            # Web scraping module
 parser.py                # Data parsing module
 file_generator_xls.py    # XLS file generation module
 downloads/               # Downloaded ZIP files (timestamped)
    YYYYMMDD_HHMMSS/
 extracted/               # Extracted XLS files (timestamped)
    YYYYMMDD_HHMMSS/
 output/                  # Generated output files (timestamped)
     YYYYMMDD_HHMMSS/
```

## Configuration Options

### Month Selection

**To run for the LATEST month automatically:**
```python
TARGET_MONTH = None           # Auto-detect most recent month
PROCESS_ALL_MONTHS = False
```

**To run for a specific month:**
```python
TARGET_MONTH = (2025, 9)      # September 2025
PROCESS_ALL_MONTHS = False
```

**To run for all months in the year:**
```python
TARGET_MONTH = None
PROCESS_ALL_MONTHS = True
```

### Timestamped Folders
```python
# Enable timestamped folders (recommended to avoid conflicts)
USE_TIMESTAMPED_FOLDERS = True

# Disable timestamped folders (files overwrite each run)
USE_TIMESTAMPED_FOLDERS = False
```

### Browser Settings
```python
HEADLESS_MODE = False  # Set True for headless browser
DEBUG_MODE = True      # Verbose logging
WAIT_TIMEOUT = 15      # Seconds to wait for elements
```

## Workflow

1. **Download**: Scrapes Banca d'Italia website for latest auction ZIP file
2. **Extract**: Unzips and locates the XLS file
3. **Parse**: Extracts auction data for configured month(s)
4. **Generate**: Creates DATA and META files for each ISIN
5. **Package**: Bundles files into ZIP archives
6. **Verify**: Validates file structure and contents

## Data Source

**Website**: https://www.bancaditalia.it/compiti/operazioni-mef/risultati-aste/index.html

**Data**: Government bond auction results (BOT, BTP, BTP�i, CCTeu, etc.)

**Update Frequency**: Updated after each auction (typically 2 auctions per ISIN per month: ordinary + supplementary)

## Handling Multiple Auctions

When the same ISIN has multiple auctions in the same month (e.g., ordinary and supplementary):
- **One ZIP file** per ISIN per month
- **Multiple date rows** in the DATA file (one per auction)
- Example: `ITBI_IT0005657348_20250930.zip` contains data for both Sept 24 and Sept 25 auctions

## Output Specifications

### File Naming
- DATA: `ITBI_{ISIN}_DATA_{YYYYMMDD}.xls`
- META: `ITBI_{ISIN}_META_{YYYYMMDD}.xls`
- ZIP: `ITBI_{ISIN}_{YYYYMMDD}.zip`

### Date Format
- **Input** (from source): DD.MM.YYYY (Italian format)
- **Output DATA**: YYYY-MM-DD (ISO format)
- **Output filename**: YYYYMMDD (compact format)

### Column Mapping (from source XLS)
Source file has multi-level headers. After pandas processing:
- Column 9 (Unnamed: 9) � offerto (OFR)
- Column 10 (Unnamed: 10) � minimo offerto (MIN)
- Column 11 (importi mln euro) � assegnato (ASGN)
- Column 12 (Unnamed: 12) � richiesto (REQ)
- Column 13 (Unnamed: 13) � massimo offerto (MAX)

## Troubleshooting

### Cookie Banner Issues
- The script automatically accepts cookie banners
- If download fails, check SELECTORS in config.py

### Column Mapping Errors
- Source XLS structure is verified: Col 13 is MAX, Col 12 is REQ
- Do not modify column_mapping in parser.py unless source format changes

### Encoding Errors
- All Unicode characters have been replaced with ASCII alternatives
- Logs use [OK], [SUCCESS], [ERROR], [WARNING] prefixes

### Download Timeouts
- Increase WAIT_TIMEOUT in config.py
- Check internet connection
- Website may be temporarily unavailable

## Testing

Test with September 2025 data:
```python
# In config.py
TARGET_MONTH = (2025, 9)
PROCESS_ALL_MONTHS = False
```

Run: `python orchestrator.py`

Expected output: 11 ZIP files (11 ISINs in September 2025)

## Version History

- **v2.0**: Fixed column mapping (MAX=col13, REQ=col12), added timestamped folders, removed spaces in descriptions
- **v1.0**: Initial automation with RUSSD-style structure

## Support

For issues or questions:
1. Check logs in console output
2. Verify config.py settings
3. Ensure all dependencies are installed
4. Check Banca d'Italia website accessibility

## License

Internal use only - AfricaAI
