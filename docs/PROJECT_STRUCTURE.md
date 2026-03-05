# PROJECT STRUCTURE

## Directory Organization

```
smart-contract-analysis/
│
├── 📄 README.md                      # Main project documentation
├── 📄 requirements.txt               # Python package dependencies
├── 📄 .gitignore                     # Git ignore configuration
│
├── 📁 src/                           # All source code
│   ├── __init__.py
│   │
│   ├── 📁 data_collection/           # Data gathering from blockchain
│   │   ├── dataCatcher.py            # Main data collection script
│   │   ├── data_fetching.py          # API data fetching utilities
│   │   └── get_bytecodes.py          # Bytecode retrieval
│   │
│   ├── 📁 data_processing/           # Data transformation & merging
│   │   ├── bytecode_to_opcodes.py    # Convert bytecode to EVM opcodes
│   │   ├── merge_bytecodes_with_contracts.py  # Combine bytecode + metadata
│   │   └── token_security_checker.py # Security analysis utilities
│   │
│   ├── 📁 data_cleaning/             # Data cleaning & vectorization
│   │   ├── clean_opcodes.py          # Normalize opcode sequences
│   │   ├── remove_unknown_opcode.py  # Filter invalid opcodes
│   │   ├── clean_and_vectorize.py    # Complete cleaning pipeline
│   │   └── vectorize_opcodes.py      # TF-IDF feature extraction
│   │
│   ├── 📁 analysis/                  # Contract analysis tools
│   │   └── contract_analyzer.py      # Query contracts without re-querying APIs
│   │
│   └── 📁 utils/                     # Shared utilities
│       └── __init__.py
│
├── 📁 data/                          # All organized datasets
│   │
│   ├── 📁 raw/                       # Original contract metadata
│   │   ├── safe_contracts.csv        # Verified safe contracts
│   │   ├── unsafe_contracts.csv      # General unsafe patterns
│   │   ├── unsafe_honeypots.csv      # Honeypot contracts
│   │   ├── unsafe_low_lp_lock.csv    # Weak liquidity locks
│   │   ├── unsafe_mintale.csv        # Unlimited minting tokens
│   │   ├── unsafe_blacklist.csv      # Blacklist functionality
│   │   ├── [+ 8 more category CSVs]
│   │   ├── traded_tokens.json        # Token security data
│   │   └── token_security_report.csv # Security assessment report
│   │
│   ├── 📁 bytecodes/                 # Raw EVM bytecodes (hex format)
│   │   ├── safe_contracts_bytecode.csv
│   │   ├── unsafe_contracts_bytecode.csv
│   │   ├── unsafe_honeypots_bytecode.csv
│   │   ├── unsafe_low_lp_lock_bytecode.csv
│   │   └── unsafe_mintale_bytecode.csv
│   │
│   ├── 📁 opcodes/                   # Bytecodes converted to EVM opcodes
│   │   ├── safe_contracts_opcodes.csv
│   │   ├── unsafe_contracts_opcodes.csv
│   │   ├── unsafe_honeypots_opcodes.csv
│   │   ├── unsafe_low_lp_lock_opcodes.csv
│   │   └── [+ more category files]
│   │
│   ├── 📁 merged/                    # ⭐ Bytecode + contract metadata combined
│   │   ├── safe_contracts_merged.csv
│   │   ├── unsafe_contracts_merged.csv
│   │   ├── unsafe_honeypots_merged.csv
│   │   ├── unsafe_low_lp_lock_merged.csv
│   │   ├── unsafe_mintale_merged.csv
│   │   └── [+ more category files]
│   │
│   └── 📁 processed/                 # ML-ready cleaned & vectorized data
│       ├── contracts_clean.csv       # Cleaned metadata
│       ├── contracts_tfidf.csv       # TF-IDF features (dense)
│       ├── contracts_labeled_tfidf.csv  # Labeled for training
│       ├── contracts_tfidf.npz       # Sparse matrix format (efficient)
│       ├── tfidf_vocabulary.txt      # Feature names
│       └── unique_opcodes.txt        # Complete opcode set
│
├── 📁 config/                        # Configuration files
│   ├── paths_config.py               # Centralized path management (USE THIS!)
│   └── __init__.py
│
└── 📁 docs/                          # Project documentation
    ├── README.md                     # This file
    ├── QUICKSTART.md                 # Getting started guide
    └── PROJECT_STRUCTURE.md          # Detailed structure (this file)
```

## Data Flow Pipeline

```
Raw Contracts (Etherscan/APIs)
    ↓
[src/data_collection/dataCatcher.py]
    ↓
✓ data/raw/*.csv  (Contract metadata)
    ↓
[src/data_processing/bytecode_to_opcodes.py]
    ↓
✓ data/bytecodes/*.csv  (Raw hex bytecodes)
✓ data/opcodes/*.csv    (EVM opcodes)
    ↓
[src/data_processing/merge_bytecodes_with_contracts.py]
    ↓
✓ data/merged/*.csv     (⭐ Combined - Use for analysis!)
    ↓
[src/data_cleaning/clean_*.py + vectorize_*.py]
    ↓
✓ data/processed/*.csv  (ML-ready features)
    ↓
[ML Models & Analysis]
    ↓
📊 Results & Predictions
```

## Key Design Principles

### 1. **Separation of Concerns**
- Each `src/` subdirectory handles a specific stage
- Data flows sequentially through pipeline stages
- Easy to modify individual components

### 2. **Centralized Configuration**
- Use `config/paths_config.py` for all data paths
- Prevents hardcoded paths scattered throughout code
- Easy to maintain and update

### 3. **Data Lifecycle**
- `data/raw/` → Original source data (READ ONLY)
- `data/bytecodes/` + `data/opcodes/` → Intermediate processing
- `data/merged/` → Recommended for analysis (100% matched)
- `data/processed/` → ML-ready features

### 4. **Scalability**
- New analysis tools go in `src/analysis/`
- New processing steps go in `src/data_processing/`
- All new scripts import paths from `config/paths_config.py`

## File Categories

### Source Code Files (.py)
```
src/
├── data_collection/   - Acquiring raw data
├── data_processing/   - Transformation & aggregation
├── data_cleaning/     - Normalization & vectorization
├── analysis/          - Analysis & querying tools
└── utils/             - Shared functions
```

### Data Files (.csv)
```
data/
├── raw/               - 15 CSV files (metadata)
├── bytecodes/         - 5 CSV files (hex bytecodes)
├── opcodes/           - 12 CSV files (EVM opcodes)
├── merged/            - 12 CSV files (combined)
└── processed/         - 6 files (features + vectors)
```

### Configuration Files
```
config/
└── paths_config.py    - All data paths defined here (SINGLE SOURCE OF TRUTH)
```

## Using the Project

### ✅ For Analysis
```python
from config.paths_config import MergedData
import pandas as pd

# Use merged data - no API re-querying!
df = pd.read_csv(MergedData.SAFE_CONTRACTS)
```

### ✅ For Machine Learning
```python
from config.paths_config import ProcessedData
import scipy.sparse

# Load ML-ready sparse matrix
X = scipy.sparse.load_npz(ProcessedData.CONTRACTS_TFIDF_MATRIX)
```

### ✅ For New Scripts
```python
# Always import paths from config
from config.paths_config import RAW_DATA_DIR, PROCESSED_DIR
# This makes your code portable and maintainable
```

### ✅ For Adding New Files
1. Place scripts in appropriate `src/` subdirectory
2. Place data files in appropriate `data/` subdirectory
3. Update `config/paths_config.py` if adding new data paths
4. Import paths from config, not hardcoded

## Dataset Overview

| Directory | Files | Purpose | Size |
|-----------|-------|---------|------|
| `data/raw/` | 15 CSV + 2 JSON | Original contracts metadata | ~2MB |
| `data/bytecodes/` | 5 CSV | Raw hex bytecodes | ~15MB |
| `data/opcodes/` | 12 CSV | EVM opcodes sequences | ~12MB |
| `data/merged/` | 12 CSV | **⭐ Recommended for analysis** | **~35MB** |
| `data/processed/` | 6 files | ML vectors + features | ~30MB |

**Total Dataset Size**: ~94MB (all stages)

## Security Classifications

14 categories of unsafe contracts tracked:

1. **Honeypot** - Prevents token selling
2. **Low LP Lock** - Weak liquidity locks
3. **Mintable** - Unlimited token minting
4. **Proxy Contract** - Risky upgrades
5. **Hidden Owner** - Obfuscated ownership
6. **High Buy/Sell Tax** - Excessive fees
7. **Trading Cooldown** - Artificial delays
8. **Whitelist Restricted** - Limited transparency
9. **Cannot Sell All** - Artificial selling restrictions
10. **Transfer Pausable** - Owner can freeze transfers
11. **Self Destruct** - Contract destruction capability
12. **Blacklist** - Address blacklisting
13. And more...

**Safe Contracts**: 393 verified safe contracts

## Statistics

- **Total Contracts**: 2,320
- **Total Bytecode Size**: 35.79 MB
- **Average Bytecode**: 10-18K characters
- **Unique Opcodes**: 140+
- **Processing Date**: March 2026

## Next Steps

1. **Start here**: Read [QUICKSTART.md](QUICKSTART.md)
2. **Learn more**: Check [../README.md](../README.md)
3. **Use the data**: Import paths from `config/paths_config.py`
4. **Add features**: Follow the established patterns

## Common Mistakes to Avoid

❌ **Don't** hardcode file paths
✅ **Do** import from `config/paths_config.py`

❌ **Don't** modify files in `data/raw/`
✅ **Do** process and save to `data/processed/`

❌ **Don't** create new categories of scripts
✅ **Do** use existing `src/` subdirectories

❌ **Don't** bypass the config
✅ **Do** add new paths to `config/paths_config.py`

---

**Last Updated**: March 2026
