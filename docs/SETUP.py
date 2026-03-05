#!/usr/bin/env python3
"""
Setup and Migration Guide for Professional Project Organization

This script helps organize the Smart Contract Security Analysis project
into a professional directory structure.
"""

import os
import shutil
from pathlib import Path

def get_project_root():
    """Get the project root directory."""
    return Path(__file__).parent.parent

def create_directories():
    """Create all required directories."""
    root = get_project_root()
    directories = [
        'src/data_collection',
        'src/data_processing',
        'src/data_cleaning',
        'src/analysis',
        'src/utils',
        'data/raw',
        'data/bytecodes',
        'data/opcodes',
        'data/merged',
        'data/processed',
        'config',
        'docs',
    ]
    
    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {directory}")

def move_python_scripts():
    """Move Python scripts to appropriate src/ directories."""
    root = get_project_root()
    
    moves = {
        # Data collection scripts
        'src/data_collection': ['dataCatcher.py', 'data_fetching.py', 'get_bytecodes.py'],
        # Data processing scripts
        'src/data_processing': ['bytecode_to_opcodes.py', 'merge_bytecodes_with_contracts.py', 'token_security_checker.py'],
        # Data cleaning scripts
        'src/data_cleaning': ['clean_opcodes.py', 'remove_unknown_opcode.py', 'clean_and_vectorize.py', 'vectorize_opcodes.py'],
        # Analysis scripts
        'src/analysis': ['contract_analyzer.py'],
    }
    
    for dest_dir, files in moves.items():
        for filename in files:
            src = root / filename
            if src.exists():
                dest = root / dest_dir / filename
                shutil.move(str(src), str(dest))
                print(f"✓ Moved: {filename} → {dest_dir}/")

def organize_data_files():
    """Move data files to appropriate data/ subdirectories."""
    root = get_project_root()
    
    data_moves = {
        'data/raw': {
            'pattern': ['**/safe_contracts.csv', '**/unsafe_*.csv', '**/*.json'],
            'recursively': True,
        },
        'data/bytecodes': {
            'pattern': ['**/*_bytecode.csv'],
            'recursively': True,
        },
        'data/opcodes': {
            'pattern': ['**/*_opcodes.csv'],
            'recursively': True,
        },
        'data/merged': {
            'pattern': ['**/*_merged.csv'],
            'recursively': True,
        },
        'data/processed': {
            'pattern': ['**/contracts_clean.csv', '**/contracts_tfidf*', '**/unique_opcodes.txt', '**/tfidf_vocabulary.txt'],
            'recursively': True,
        },
    }
    
    print("\n📦 Data Organization Instructions:")
    print("-" * 50)
    for dest_dir, config in data_moves.items():
        print(f"\n✓ {dest_dir}:")
        print(f"  Patterns: {', '.join(config['pattern'])}")

def cleanup_old_directories():
    """Remove old directory structure."""
    root = get_project_root()
    old_dirs = [
        'processed_data',
        'processed_data_bytecodes',
        'processed_data_opcodes',
        'processed_data_merged',
        'processed_data_cleaned',
        'data-processing',
        'dataset_cleaning',
    ]
    
    for dir_name in old_dirs:
        old_path = root / dir_name
        if old_path.exists():
            shutil.rmtree(str(old_path))
            print(f"✓ Removed: {dir_name}/")

def create_init_files():
    """Create __init__.py files for Python packages."""
    root = get_project_root()
    init_paths = [
        'src/__init__.py',
        'src/utils/__init__.py',
    ]
    
    for init_file in init_paths:
        path = root / init_file
        if not path.exists():
            path.touch()
            print(f"✓ Created: {init_file}")

def create_config_files():
    """Create configuration files if they don't exist."""
    root = get_project_root()
    
    files_to_check = [
        '.gitignore',
        'requirements.txt',
        'config/paths_config.py',
    ]
    
    for file_path in files_to_check:
        path = root / file_path
        if path.exists():
            print(f"✓ Already exists: {file_path}")
        else:
            print(f"⚠ Missing: {file_path}")

def print_project_structure():
    """Print the new project structure."""
    structure = """
╔════════════════════════════════════════════════════════════════╗
║     Smart Contract Security Analysis - Project Structure      ║
╚════════════════════════════════════════════════════════════════╝

article/
├── 📄 README.md                    Main documentation
├── 📄 requirements.txt             Python dependencies
├── 📄 .gitignore                   Git configuration
│
├── 📁 src/                         Source code
│   ├── data_collection/
│   │   ├── dataCatcher.py
│   │   ├── data_fetching.py
│   │   └── get_bytecodes.py
│   ├── data_processing/
│   │   ├── bytecode_to_opcodes.py
│   │   ├── merge_bytecodes_with_contracts.py
│   │   └── token_security_checker.py
│   ├── data_cleaning/
│   │   ├── clean_opcodes.py
│   │   ├── remove_unknown_opcode.py
│   │   ├── clean_and_vectorize.py
│   │   └── vectorize_opcodes.py
│   ├── analysis/
│   │   └── contract_analyzer.py
│   └── utils/
│
├── 📁 data/                        Organized datasets
│   ├── raw/                        Original metadata
│   ├── bytecodes/                  Raw bytecodes (hex)
│   ├── opcodes/                    EVM opcodes
│   ├── merged/                     ⭐ Bytecode + metadata
│   └── processed/                  ML-ready features
│
├── 📁 config/                      Configuration
│   └── paths_config.py             Centralized path management
│
└── 📁 docs/                        Documentation
    ├── QUICKSTART.md               Getting started
    └── PROJECT_STRUCTURE.md        Detailed structure

════════════════════════════════════════════════════════════════════

KEY BENEFITS OF THIS STRUCTURE:

✓ Professional organization with clear separation of concerns
✓ Scalable - easy to add new features or data sources
✓ Maintainable - centralized configuration (paths_config.py)
✓ Reproducible - clear data pipeline
✓ Collaborative - intuitive for team members

════════════════════════════════════════════════════════════════════
"""
    print(structure)

def print_usage_guide():
    """Print usage guide for the new structure."""
    guide = """
USAGE GUIDE

1️⃣  ACCESSING DATA:
    from config.paths_config import RawData, MergedData, ProcessedData
    
    safe_contracts = RawData.SAFE_CONTRACTS
    merged_data = MergedData.UNSAFE_CONTRACTS
    tfidf_matrix = ProcessedData.CONTRACTS_TFIDF_MATRIX

2️⃣  RUNNING SCRIPTS:
    python3 src/analysis/contract_analyzer.py
    python3 src/data_processing/merge_bytecodes_with_contracts.py

3️⃣  ADDING NEW CODE:
    - Put scripts in appropriate src/ subdirectory
    - Import paths from config/paths_config.py
    - No hardcoded file paths!

4️⃣  POPULATING DATA:
    - Place raw CSVs in data/raw/
    - Place bytecodes in data/bytecodes/
    - Merge script will populate data/merged/
    - Cleaning scripts will populate data/processed/

════════════════════════════════════════════════════════════════════

NEXT STEPS:

1. Review the professional structure above
2. Read docs/QUICKSTART.md for setup instructions
3. Check config/paths_config.py for all available paths
4. Start using the organized structure!

════════════════════════════════════════════════════════════════════
"""
    print(guide)

def main():
    """Run the setup process."""
    print("\n" + "="*50)
    print("Smart Contract Analysis - Project Setup")
    print("="*50 + "\n")
    
    print("📁 Creating directories...")
    create_directories()
    
    print("\n🔧 Creating configuration files...")
    create_init_files()
    create_config_files()
    
    print_project_structure()
    print_usage_guide()
    
    print("\n✅ Setup complete!")
    print("\n📚 Documentation:")
    print("   - docs/QUICKSTART.md - Getting started guide")
    print("   - docs/PROJECT_STRUCTURE.md - Detailed structure")
    print("   - README.md - Main project documentation")

if __name__ == "__main__":
    main()
