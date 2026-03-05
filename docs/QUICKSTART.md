# Quick Start Guide

Get up and running with the Smart Contract Security Analysis project in minutes.

## Prerequisites

- Python 3.8+
- Git

## Installation

### 1. Clone/Extract the Repository
```bash
cd /path/to/article
```

### 2. Create Virtual Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Project Structure

```
smart-contract-analysis/
├── src/                              # Source code
│   ├── data_collection/              # Data gathering scripts
│   ├── data_processing/              # Bytecode conversion & merging
│   ├── data_cleaning/                # Data cleaning & vectorization
│   ├── analysis/                     # Contract analysis tools
│   └── utils/                        # Shared utilities
├── data/                             # Organized datasets
│   ├── raw/                          # Original contract metadata
│   ├── bytecodes/                    # Raw hex bytecodes
│   ├── opcodes/                      # Converted EVM opcodes
│   ├── merged/                       # Bytecode + metadata combined
│   └── processed/                    # ML-ready cleaned data
├── config/                           # Configuration files
│   └── paths_config.py               # Centralized path management
├── docs/                             # Documentation
│   └── QUICKSTART.md                 # This file
├── README.md                         # Main documentation
└── requirements.txt                  # Python dependencies
```

## Common Tasks

### 1. Query Contract Information
```python
from src.analysis.contract_analyzer import ContractAnalyzer

analyzer = ContractAnalyzer()

# Get contract info
info = analyzer.get_contract_info('0x79C2c078aa5CD8C9aAc26a4CC4058054973cBB51')

# Search by symbol
results = analyzer.search_by_symbol('USDT')

# Get statistics
stats = analyzer.get_stats()
```

### 2. Convert Bytecode to Opcodes
```python
from src.data_processing.bytecode_to_opcodes import BytecodeConverter

converter = BytecodeConverter()
opcodes = converter.bytecode_to_opcodes('60806040...')
```

### 3. Merge Bytecodes with Contracts
```bash
python3 src/data_processing/merge_bytecodes_with_contracts.py
```

### 4. Analyze Contract Patterns
```python
import pandas as pd

# Load merged data
df = pd.read_csv('data/merged/safe_contracts_merged.csv')

# Compare bytecode sizes
avg_size = df['bytecode'].str.len().mean()
print(f"Average bytecode size: {avg_size:.0f} chars")

# Find specific patterns
transfer_sig = 'a9059cbb'  # transfer(address,uint256)
has_transfer = df['bytecode'].str.contains(transfer_sig)
print(f"Contracts with transfer: {has_transfer.sum()}")
```

### 5. Train ML Model
```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier

# Load processed data
X = scipy.sparse.load_npz('data/processed/contracts_tfidf.npz')
df = pd.read_csv('data/processed/contracts_labeled_tfidf.csv')
y = df['safe'].map({'yes': 1, 'no': 0})

# Train model
model = RandomForestClassifier(n_estimators=100)
model.fit(X, y)

# Evaluate
accuracy = model.score(X_test, y_test)
print(f"Accuracy: {accuracy:.2%}")
```

## Accessing Data Files

Use the centralized path configuration:

```python
from config.paths_config import RawData, BytecodeData, MergedData, ProcessedData

# Raw data
safe_contracts = RawData.SAFE_CONTRACTS
unsafe_honeypots = RawData.UNSAFE_HONEYPOTS

# Bytecodes
bytecode_file = BytecodeData.SAFE_CONTRACTS

# Merged datasets (recommended for analysis)
merged_safe = MergedData.SAFE_CONTRACTS
merged_unsafe = MergedData.UNSAFE_CONTRACTS

# ML-ready data
clean_data = ProcessedData.CONTRACTS_CLEAN
tfidf_features = ProcessedData.CONTRACTS_TFIDF
```

## Dataset Summary

| Dataset | Contracts | Purpose |
|---------|-----------|---------|
| **raw** | 2,320 | Original metadata from blockchain |
| **bytecodes** | 2,320 | Raw EVM bytecodes in hex format |
| **opcodes** | 2,320 | Bytecodes converted to EVM opcodes |
| **merged** | 2,320 | Combined bytecode + metadata (⭐ recommended for analysis) |
| **processed** | 2,320+ | Cleaned and vectorized (ML-ready) |

## Security Classifications

The project tracks 14 categories of unsafe contracts:

- **Honeypots** - Prevents token selling
- **Low LP Lock** - Weak liquidity locks
- **Mintable** - Unlimited token supply
- **Proxy Contracts** - Risky upgrades
- **Hidden Owner** - Obfuscated ownership
- **High Buy/Sell Tax** - Excessive fees
- **Trading Cooldown** - Artificial delays
- **Whitelist Restricted** - Limited transfers
- **Cannot Sell All** - Artificial restrictions
- **Transfer Pausable** - Owner can freeze transfers
- **Self Destruct** - Contract can be destroyed
- **Blacklist** - Address blacklisting

## Tips & Best Practices

✅ **For Data Analysis**: Use files in `data/merged/` - no API re-querying needed

✅ **For Machine Learning**: Use files in `data/processed/` - already vectorized

✅ **For New Scripts**: Import paths from `config/paths_config.py`

✅ **For Version Control**: Already configured in `.gitignore` to ignore large data files

✅ **For Reproducibility**: All raw data is imported - results are reproducible

## Troubleshooting

### Import Errors
```bash
# Ensure you're using the correct Python paths
export PYTHONPATH="${PYTHONPATH}:/path/to/article"
```

### Missing Data Files
All `.csv` and `.json` files should be in `data/raw/` or respective subdirectories. Check your extraction.

### Memory Issues
For large datasets, use sparse matrix format:
```python
import scipy.sparse
X = scipy.sparse.load_npz('data/processed/contracts_tfidf.npz')
```

## Next Steps

1. Read [README.md](../README.md) for comprehensive project overview
2. Explore `data/merged/` for contract analysis
3. Check source code in `src/` for implementation details
4. Review `config/paths_config.py` for available data file references

## Need Help?

- Check the main [README.md](../README.md)
- Explore the source code in `src/` with clear docstrings
- Review `config/paths_config.py` for path references
- Refer to specific module documentation

---

Happy analyzing! 🔍
