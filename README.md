# Smart Contract Security Analysis

A comprehensive machine learning project for analyzing Ethereum smart contract security through bytecode analysis and classification. This project processes contract bytecodes to detect malicious patterns, scams, and security vulnerabilities.

## 🎯 Project Overview

This project bridges the gap between raw bytecode data and actionable security insights. It processes thousands of Ethereum smart contracts, classifies them as safe or unsafe, and provides machine learning models to detect patterns indicative of scams, honeypots, and other security threats.

**Key Metrics:**
- **2,320+ contracts** analyzed with 100% bytecode coverage
- **35.79 MB** of merged contract data
- Multiple classification categories (safe, honeypots, proxy scams, hidden owners, etc.)
- Bytecode converted to opcodes for pattern analysis

## 📊 Professional Project Structure

The project is organized following industry best practices with clear separation of concerns:

### Directory Organization

```
article/
├── src/                             # All source code
│   ├── data_collection/             # Data gathering scripts
│   ├── data_processing/             # Bytecode conversion & merging
│   ├── data_cleaning/               # Normalization & vectorization
│   ├── analysis/                    # Contract analysis tools
│   └── utils/                       # Shared utilities
│
├── data/                            # Organized datasets
│   ├── raw/                         # Original contract metadata
│   ├── bytecodes/                   # Raw bytecodes (hex format)
│   ├── opcodes/                     # Converted EVM opcodes
│   ├── merged/                      # ⭐ Bytecode + metadata (use for analysis!)
│   └── processed/                   # ML-ready features & vectors
│
├── config/                          # Configuration
│   └── paths_config.py              # Centralized path management
│
├── docs/                            # Documentation
│   ├── QUICKSTART.md                # Getting started
│   └── PROJECT_STRUCTURE.md         # Detailed structure
│
└── README.md, requirements.txt, .gitignore
```

### Dataset Categories

| Category | Contracts | Risk Level | File Locations |
|----------|-----------|-----------|-----------------|
| **Safe** | 393 | ✅ Low | `data/raw/safe_contracts.csv` → `data/merged/safe_contracts_merged.csv` |
| **Unsafe** | 1,107 | ⚠️ Critical | `data/raw/unsafe_contracts.csv` → `data/merged/unsafe_contracts_merged.csv` |
| **Low LP Lock** | 788 | ⚠️ High | `data/raw/unsafe_low_lp_lock.csv` → `data/merged/unsafe_low_lp_lock_merged.csv` |
| **Honeypots** | 8 | 🚨 Extreme | `data/raw/unsafe_honeypots.csv` → `data/merged/unsafe_honeypots_merged.csv` |
| **Mintable** | 24 | ⚠️ High | `data/raw/unsafe_mintale.csv` → `data/merged/unsafe_mintale_merged.csv` |

## 🚀 Core Components

The project pipeline is organized into clear stages:

### 1. **Data Collection** (`src/data_collection/`)

**Purpose**: Fetch contract data and bytecodes from blockchain

**Scripts**:
- `dataCatcher.py` - Main data collection orchestrator
- `data_fetching.py` - API calls and data retrieval
- `get_bytecodes.py` - Bytecode acquisition from smart contracts

**Output**: `data/raw/` - Original contract metadata CSVs

### 2. **Data Processing** (`src/data_processing/`)

**Purpose**: Transform and merge bytecodes with contract data

**Scripts**:
- `bytecode_to_opcodes.py` - Convert hex bytecodes to EVM opcodes
- `merge_bytecodes_with_contracts.py` - Combine bytecode + metadata
- `token_security_checker.py` - Security analysis utilities

**Output**: 
- `data/bytecodes/` - Raw bytecodes
- `data/opcodes/` - Converted opcodes
- `data/merged/` - Combined data (⭐ recommended for analysis)

### 3. **Data Cleaning** (`src/data_cleaning/`)

**Purpose**: Clean, normalize, and vectorize data for ML

**Scripts**:
- `clean_opcodes.py` - Normalize opcode sequences
- `remove_unknown_opcode.py` - Filter invalid opcodes
- `clean_and_vectorize.py` - Complete cleaning pipeline
- `vectorize_opcodes.py` - TF-IDF feature extraction

**Output**: `data/processed/` - ML-ready features and vectors

### 4. **Analysis Tools** (`src/analysis/`)

**Purpose**: Query and analyze contracts without re-querying APIs

**Scripts**:
- `contract_analyzer.py` - Contract information lookup and analysis

**Usage**: 
```python
from src.analysis.contract_analyzer import ContractAnalyzer

analyzer = ContractAnalyzer()
info = analyzer.get_contract_info('0x...')
bytecode = analyzer.get_bytecode('0x...')
results = analyzer.search_by_symbol('USDT')
```

## 🔬 Use Cases & Examples

### Accessing Data Files

Use the **centralized configuration** for consistent paths across your code:

```python
from config.paths_config import RawData, BytecodeData, MergedData, ProcessedData
import pandas as pd

# Access raw data
safe_contracts = pd.read_csv(RawData.SAFE_CONTRACTS)
honeypot_contracts = pd.read_csv(RawData.UNSAFE_HONEYPOTS)

# Access bytecodes  
bytecode_file = BytecodeData.SAFE_CONTRACTS

# Access merged data (recommended for analysis!)
merged_safe = pd.read_csv(MergedData.SAFE_CONTRACTS)
merged_unsafe = pd.read_csv(MergedData.UNSAFE_CONTRACTS)

# Access ML-ready data
clean_data = pd.read_csv(ProcessedData.CONTRACTS_CLEAN)
tfidf_features = scipy.sparse.load_npz(ProcessedData.CONTRACTS_TFIDF_MATRIX)
```

### Analyze Bytecode Patterns

```python
import pandas as pd

df = pd.read_csv('processed_data_merged/unsafe_contracts_merged.csv')

# Compare bytecode sizes
print("Bytecode size statistics:")
print(df['bytecode'].str.len().describe())

# Identify unusually small/large contracts
small_contracts = df[df['bytecode'].str.len() < 100]
large_contracts = df[df['bytecode'].str.len() > 100000]
```

### Compare Safe vs Unsafe Patterns

```python
df_safe = pd.read_csv('processed_data_merged/safe_contracts_merged.csv')
df_unsafe = pd.read_csv('processed_data_merged/unsafe_contracts_merged.csv')

# Average bytecode size comparison
safe_avg = df_safe['bytecode'].str.len().mean()
unsafe_avg = df_unsafe['bytecode'].str.len().mean()

print(f"Safe contracts avg bytecode: {safe_avg:.0f} chars")
print(f"Unsafe contracts avg bytecode: {unsafe_avg:.0f} chars")
```

### Detect Specific Opcodes/Patterns

```python
analyzer = ContractAnalyzer()
bytecode = analyzer.get_bytecode('0x...')

# Check for transfer function signature (keccak256('transfer(address,uint256)'))
if 'a9059cbb' in bytecode:
    print("✓ Contains transfer function")

# Check for approve function
if '095ea7b3' in bytecode:
    print("✓ Contains approve function")
```

### Machine Learning Classification

```python
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Load vectorized data
X = scipy.sparse.load_npz('processed_data_cleaned/contracts_tfidf.npz')
df = pd.read_csv('processed_data_cleaned/contracts_labeled_tfidf.csv')
y = df['safe'].map({'yes': 1, 'no': 0})

# Train classifier
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
model = RandomForestClassifier(n_estimators=100)
model.fit(X_train, y_train)

# Evaluate
accuracy = model.score(X_test, y_test)
print(f"Model accuracy: {accuracy:.2%}")
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Git (optional)

### Quick Start

```bash
# Navigate to project
cd /path/to/article

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies from requirements.txt
pip install -r requirements.txt
```

### Understanding the Professional Structure

For comprehensive guides:
- 📖 **[docs/QUICKSTART.md](docs/QUICKSTART.md)** - Get started in 5 minutes
- 📋 **[docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)** - Detailed structure and best practices
- 🔧 **[config/paths_config.py](config/paths_config.py)** - All data paths centralized

### Run Tools

```bash
# Analyze contracts
python3 src/analysis/contract_analyzer.py

# Merge bytecodes with contracts  
python3 src/data_processing/merge_bytecodes_with_contracts.py

# Convert bytecode to opcodes
python3 src/data_processing/bytecode_to_opcodes.py
```

## 📈 Data Pipeline Architecture

```
Raw Contracts (Etherscan API)
    ↓
[src/data_collection/dataCatcher.py]
    ↓
✓ data/raw/*.csv  (Original metadata)
    ↓
[src/data_collection/get_bytecodes.py]
    ↓
✓ data/bytecodes/*.csv  (Raw hex bytecodes)
    ↓
[src/data_processing/bytecode_to_opcodes.py]
    ↓
✓ data/opcodes/*.csv  (EVM opcodes)
    ↓
[src/data_processing/merge_bytecodes_with_contracts.py]
    ↓
✓ data/merged/*.csv  (⭐ RECOMMENDED for analysis!)
    ↓
[src/data_cleaning/clean_opcodes.py + vectorize_opcodes.py]
    ↓
✓ data/processed/*.csv + *.npz  (ML-ready features)
    ↓
[ML Models & Advanced Analysis]
    ↓
📊 Classification Results & Insights
```

## 📚 Security Classifications

### Scam Types Detected

- **Honeypot**: Contracts preventing token selling
- **Proxy Contract**: Potential unauthorized upgrades
- **Hidden Owner**: Obfuscated ownership
- **High Buy/Sell Tax**: Excessive fees
- **Trading Cooldown**: Artificial trading restrictions
- **Mint Able**: Unlimited token minting capability
- **Cannot Sell All**: Artificial selling restrictions
- **Whitelist Restricted**: Token transfers limited to whitelist
- **Transfer Pausable**: Owner can pause token transfers
- **Self Destruct**: Contract can be destroyed
- **Low LP Lock**: Insufficient liquidity lock periods
- **Blacklist**: Owner can blacklist addresses

## 🎓 Research Applications

This dataset is ideal for:
- 📊 Bytecode pattern analysis and visualization
- 🤖 Machine learning classification models
- 🔍 Malicious contract detection
- 📈 Security vulnerability research
- 💡 Blockchain forensics

## 📝 Data Specifications

- **Bytecode Format**: Hexadecimal (without "0x" prefix)
- **Average Bytecode Size**: 10-18K characters
- **Contract Address Format**: 42 characters (with "0x")
- **Opcode Set Size**: 140+ unique opcodes
- **Processing Date**: March 2026

## 🔄 Workflow Tips

### ✅ Working with Merged Data
- Use `processed_data_merged/` for direct analysis
- **No API re-querying needed** - all data is already combined
- Faster performance for iterative analysis

### ✅ Feature Engineering
- Use `unique_opcodes.txt` to understand the opcode vocabulary
- Reference `tfidf_vocabulary.txt` for ML feature names
- Load sparse matrices from `.npz` files for efficiency

### ✅ Handling Scale
- For large datasets, use sparse matrix formats (`.npz`)
- Process data in chunks if memory is limited
- Use category-specific CSVs instead of combining all data

## 📊 Dataset Statistics

| Metric | Value |
|--------|-------|
| Total Contracts | 2,320 |
| Total Bytecode Size | 35.79 MB |
| Unique Opcodes | 140+ |
| Feature Vocabulary | Variable (TF-IDF) |
| Processing Time | Optimized - no re-querying |

## 🤝 Contributing

To extend this project:
1. Add new opcode detection patterns
2. Develop additional classification models
3. Implement new feature engineering techniques
4. Create visualization dashboards
5. Contribute improvements to existing scripts

## 📄 License & Citation

If you use this dataset in research, please cite appropriately and ensure compliance with blockchain data policies.

## 📞 Questions & Support

For issues with:
- **Data merging**: See merge results in `processed_data_merged/`
- **Bytecode analysis**: Use `contract_analyzer.py`
- **ML preparation**: Check `processed_data_cleaned/` files

---

**Last Updated**: March 2026
