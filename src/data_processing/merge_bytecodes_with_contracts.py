#!/usr/bin/env python3
"""
Script para cruzar dados de bytecodes com CSVs de contratos.
Fazendo merge dos dados para não precisar reprocessar na API.
"""

import pandas as pd
import os
from pathlib import Path

# Configurações
PROCESSED_DATA_DIR = Path('./processed_data')
BYTECODE_DIR = Path('./processed_data_bytecodes')
OUTPUT_DIR = Path('./processed_data_merged')  # Novo diretório para dados merged

# Criar diretório de output se não existir
OUTPUT_DIR.mkdir(exist_ok=True)

# Mapeamento de arquivos: (csv_original, bytecode_csv, nome_output)
MERGE_MAPPING = [
    ('safe_contracts.csv', 'safe_contracts_bytecode.csv', 'safe_contracts_merged.csv'),
    ('unsafe_contracts.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_contracts_merged.csv'),
    ('unsafe_honeypots.csv', 'unsafe_honeypots_bytecode.csv', 'unsafe_honeypots_merged.csv'),
    ('unsafe_low_lp_lock.csv', 'unsafe_low_lp_lock_bytecode.csv', 'unsafe_low_lp_lock_merged.csv'),
    ('unsafe_mintale.csv', 'unsafe_mintale_bytecode.csv', 'unsafe_mintale_merged.csv'),
    # Outros CSVs unsafe usando bytecodes genéricos
    ('unsafe_blacklist.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_blacklist_merged.csv'),
    ('unsafe_cannot_sell_all.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_cannot_sell_all_merged.csv'),
    ('unsafe_hidden_owner.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_hidden_owner_merged.csv'),
    ('unsafe_proxy_contract.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_proxy_contract_merged.csv'),
    ('unsafe_trading_cooldown.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_trading_cooldown_merged.csv'),
    ('unsafe_transfer_pausable.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_transfer_pausable_merged.csv'),
    ('unsafe_whitelist_restricted.csv', 'unsafe_contracts_bytecode.csv', 'unsafe_whitelist_restricted_merged.csv'),
]

def merge_files(csv_file, bytecode_file, output_file):
    """Fazer merge entre CSV e seu bytecode."""
    csv_path = PROCESSED_DATA_DIR / csv_file
    bytecode_path = BYTECODE_DIR / bytecode_file
    output_path = OUTPUT_DIR / output_file
    
    if not csv_path.exists():
        print(f"⚠️  {csv_file} não encontrado")
        return False
    
    if not bytecode_path.exists():
        print(f"⚠️  {bytecode_file} não encontrado")
        return False
    
    try:
        # Ler arquivos
        df_contracts = pd.read_csv(csv_path)
        df_bytecode = pd.read_csv(bytecode_path)
        
        # Fazer merge usando 'contract' como chave
        df_merged = df_contracts.merge(
            df_bytecode,
            on='contract',
            how='left'  # left join para manter todos os contratos
        )
        
        # Verificar se todos foram matched
        matched = df_merged['bytecode'].notna().sum()
        total = len(df_merged)
        
        # Salvar
        df_merged.to_csv(output_path, index=False)
        
        print(f"✓ {output_file}")
        print(f"  - Original: {len(df_contracts)} registros")
        print(f"  - Bytecodes matched: {matched}/{total} ({matched/total*100:.1f}%)")
        print(f"  - Tamanho: {output_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        return True
        
    except Exception as e:
        print(f"✗ Erro ao processar {csv_file}: {e}")
        return False

def main():
    print("="*70)
    print("CRUZANDO BYTECODES COM CSVs DE CONTRATOS")
    print("="*70)
    print()
    
    success_count = 0
    
    for csv_file, bytecode_file, output_file in MERGE_MAPPING:
        if merge_files(csv_file, bytecode_file, output_file):
            success_count += 1
        print()
    
    print("="*70)
    print(f"✓ Processamento concluído: {success_count}/{len(MERGE_MAPPING)} merges completados")
    print(f"📁 Arquivos salvos em: {OUTPUT_DIR.absolute()}")
    print("="*70)

if __name__ == '__main__':
    main()
