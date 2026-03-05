"""
Centralized paths configuration for the project.
Ensures consistent data and script paths across all modules.
"""

from pathlib import Path
import os

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Source code directories
SRC_DIR = PROJECT_ROOT / "src"
DATA_COLLECTION_DIR = SRC_DIR / "data_collection"
DATA_PROCESSING_DIR = SRC_DIR / "data_processing"
DATA_CLEANING_DIR = SRC_DIR / "data_cleaning"
ANALYSIS_DIR = SRC_DIR / "analysis"
UTILS_DIR = SRC_DIR / "utils"

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
BYTECODES_DIR = DATA_DIR / "bytecodes"
OPCODES_DIR = DATA_DIR / "opcodes"
MERGED_DIR = DATA_DIR / "merged"
PROCESSED_DIR = DATA_DIR / "processed"

# Config and docs
CONFIG_DIR = PROJECT_ROOT / "config"
DOCS_DIR = PROJECT_ROOT / "docs"

# Ensure all directories exist
DIRECTORIES = [
    SRC_DIR, DATA_COLLECTION_DIR, DATA_PROCESSING_DIR, DATA_CLEANING_DIR,
    ANALYSIS_DIR, UTILS_DIR, DATA_DIR, RAW_DATA_DIR, BYTECODES_DIR,
    OPCODES_DIR, MERGED_DIR, PROCESSED_DIR, CONFIG_DIR, DOCS_DIR
]

for directory in DIRECTORIES:
    directory.mkdir(parents=True, exist_ok=True)


# Specific data file paths
class RawData:
    """Raw contract and security data files."""
    SAFE_CONTRACTS = RAW_DATA_DIR / "safe_contracts.csv"
    UNSAFE_CONTRACTS = RAW_DATA_DIR / "unsafe_contracts.csv"
    UNSAFE_HONEYPOTS = RAW_DATA_DIR / "unsafe_honeypots.csv"
    UNSAFE_LOW_LP_LOCK = RAW_DATA_DIR / "unsafe_low_lp_lock.csv"
    UNSAFE_MINTALE = RAW_DATA_DIR / "unsafe_mintale.csv"
    UNSAFE_BLACKLIST = RAW_DATA_DIR / "unsafe_blacklist.csv"
    
    # Token security data
    TRADED_TOKENS = RAW_DATA_DIR / "traded_tokens.json"
    TRADED_TOKENS_01 = RAW_DATA_DIR / "traded_tokens01.json"
    TOKEN_SECURITY_REPORT = RAW_DATA_DIR / "token_security_report.csv"


class BytecodeData:
    """Bytecode files in hexadecimal format."""
    SAFE_CONTRACTS = BYTECODES_DIR / "safe_contracts_bytecode.csv"
    UNSAFE_CONTRACTS = BYTECODES_DIR / "unsafe_contracts_bytecode.csv"
    UNSAFE_HONEYPOTS = BYTECODES_DIR / "unsafe_honeypots_bytecode.csv"
    UNSAFE_LOW_LP_LOCK = BYTECODES_DIR / "unsafe_low_lp_lock_bytecode.csv"
    UNSAFE_MINTALE = BYTECODES_DIR / "unsafe_mintale_bytecode.csv"


class OpcodeData:
    """Bytecode converted to EVM opcodes."""
    SAFE_CONTRACTS = OPCODES_DIR / "safe_contracts_opcodes.csv"
    UNSAFE_CONTRACTS = OPCODES_DIR / "unsafe_contracts_opcodes.csv"
    UNSAFE_HONEYPOTS = OPCODES_DIR / "unsafe_honeypots_opcodes.csv"
    UNSAFE_LOW_LP_LOCK = OPCODES_DIR / "unsafe_low_lp_lock_opcodes.csv"
    UNSAFE_MINTALE = OPCODES_DIR / "unsafe_mintale_opcodes.csv"


class MergedData:
    """Merged bytecode + contract metadata."""
    SAFE_CONTRACTS = MERGED_DIR / "safe_contracts_merged.csv"
    UNSAFE_CONTRACTS = MERGED_DIR / "unsafe_contracts_merged.csv"
    UNSAFE_HONEYPOTS = MERGED_DIR / "unsafe_honeypots_merged.csv"
    UNSAFE_LOW_LP_LOCK = MERGED_DIR / "unsafe_low_lp_lock_merged.csv"
    UNSAFE_MINTALE = MERGED_DIR / "unsafe_mintale_merged.csv"
    UNSAFE_BLACKLIST = MERGED_DIR / "unsafe_blacklist_merged.csv"


class ProcessedData:
    """ML-ready processed and cleaned data."""
    CONTRACTS_CLEAN = PROCESSED_DIR / "contracts_clean.csv"
    CONTRACTS_TFIDF = PROCESSED_DIR / "contracts_tfidf.csv"
    CONTRACTS_LABELED_TFIDF = PROCESSED_DIR / "contracts_labeled_tfidf.csv"
    CONTRACTS_TFIDF_MATRIX = PROCESSED_DIR / "contracts_tfidf.npz"
    TFIDF_VOCABULARY = PROCESSED_DIR / "tfidf_vocabulary.txt"
    UNIQUE_OPCODES = PROCESSED_DIR / "unique_opcodes.txt"


def print_structure():
    """Print project directory structure."""
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Source Code: {SRC_DIR}")
    print(f"Data: {DATA_DIR}")
    print(f"Config: {CONFIG_DIR}")
    print(f"Docs: {DOCS_DIR}")


if __name__ == "__main__":
    print_structure()
