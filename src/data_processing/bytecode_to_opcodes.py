#!/usr/bin/env python3
"""
Script para converter bytecode hexadecimal em opcodes EVM.
Salva os opcodes em CSVs separados.
"""

import pandas as pd
import os
from pathlib import Path
from typing import List

# Tabela de opcodes EVM
EVM_OPCODES = {
    '00': 'STOP', '01': 'ADD', '02': 'MUL', '03': 'SUB', '04': 'DIV', '05': 'SDIV',
    '06': 'MOD', '07': 'SMOD', '08': 'ADDMOD', '09': 'MULMOD', '0a': 'EXP', '0b': 'SIGNEXTEND',
    '10': 'LT', '11': 'GT', '12': 'SLT', '13': 'SGT', '14': 'EQ', '15': 'ISZERO',
    '16': 'AND', '17': 'OR', '18': 'XOR', '19': 'NOT', '1a': 'BYTE', '1b': 'SHL',
    '1c': 'SHR', '1d': 'SAR', '20': 'SHA3',
    '30': 'ADDRESS', '31': 'BALANCE', '32': 'ORIGIN', '33': 'CALLER', '34': 'CALLVALUE',
    '35': 'CALLDATALOAD', '36': 'CALLDATASIZE', '37': 'CALLDATACOPY', '38': 'CODESIZE',
    '39': 'CODECOPY', '3a': 'GASPRICE', '3b': 'EXTCODESIZE', '3c': 'EXTCODECOPY',
    '3d': 'RETURNDATASIZE', '3e': 'RETURNDATACOPY', '3f': 'EXTCODEHASH',
    '40': 'BLOCKHASH', '41': 'COINBASE', '42': 'TIMESTAMP', '43': 'NUMBER',
    '44': 'DIFFICULTY', '45': 'GASLIMIT', '46': 'CHAINID', '47': 'SELFBALANCE',
    '50': 'POP', '51': 'MLOAD', '52': 'MSTORE', '53': 'MSTORE8', '54': 'SLOAD',
    '55': 'SSTORE', '56': 'JUMP', '57': 'JUMPI', '58': 'PC', '59': 'MSIZE',
    '5a': 'GAS', '5b': 'JUMPDEST', '5f': 'PUSH0',
    '60': 'PUSH1', '61': 'PUSH2', '62': 'PUSH3', '63': 'PUSH4', '64': 'PUSH5',
    '65': 'PUSH6', '66': 'PUSH7', '67': 'PUSH8', '68': 'PUSH9', '69': 'PUSH10',
    '6a': 'PUSH11', '6b': 'PUSH12', '6c': 'PUSH13', '6d': 'PUSH14', '6e': 'PUSH15',
    '6f': 'PUSH16', '70': 'PUSH17', '71': 'PUSH18', '72': 'PUSH19', '73': 'PUSH20',
    '74': 'PUSH21', '75': 'PUSH22', '76': 'PUSH23', '77': 'PUSH24', '78': 'PUSH25',
    '79': 'PUSH26', '7a': 'PUSH27', '7b': 'PUSH28', '7c': 'PUSH29', '7d': 'PUSH30',
    '7e': 'PUSH31', '7f': 'PUSH32',
    '80': 'DUP1', '81': 'DUP2', '82': 'DUP3', '83': 'DUP4', '84': 'DUP5',
    '85': 'DUP6', '86': 'DUP7', '87': 'DUP8', '88': 'DUP9', '89': 'DUP10',
    '8a': 'DUP11', '8b': 'DUP12', '8c': 'DUP13', '8d': 'DUP14', '8e': 'DUP15',
    '8f': 'DUP16',
    '90': 'SWAP1', '91': 'SWAP2', '92': 'SWAP3', '93': 'SWAP4', '94': 'SWAP5',
    '95': 'SWAP6', '96': 'SWAP7', '97': 'SWAP8', '98': 'SWAP9', '99': 'SWAP10',
    '9a': 'SWAP11', '9b': 'SWAP12', '9c': 'SWAP13', '9d': 'SWAP14', '9e': 'SWAP15',
    '9f': 'SWAP16',
    'a0': 'LOG0', 'a1': 'LOG1', 'a2': 'LOG2', 'a3': 'LOG3', 'a4': 'LOG4',
    'f0': 'CREATE', 'f1': 'CALL', 'f2': 'CALLCODE', 'f3': 'RETURN', 'f4': 'DELEGATECALL',
    'f5': 'CREATE2', 'fa': 'STATICCALL', 'fd': 'REVERT', 'fe': 'INVALID', 'ff': 'SELFDESTRUCT',
}

def bytecode_to_opcodes(bytecode_hex: str) -> List[str]:
    """
    Converte bytecode hexadecimal em lista de opcodes.
    
    Args:
        bytecode_hex: String hexadecimal do bytecode
        
    Returns:
        Lista de opcodes
    """
    if not bytecode_hex or pd.isna(bytecode_hex):
        return []
    
    opcodes = []
    i = 0
    
    # Processar em pares (cada byte = 2 caracteres hex)
    while i < len(bytecode_hex):
        byte_hex = bytecode_hex[i:i+2].lower()
        
        if byte_hex in EVM_OPCODES:
            opcode = EVM_OPCODES[byte_hex]
            opcodes.append(opcode)
            
            # Se for PUSH, pular os bytes de dados
            if opcode.startswith('PUSH'):
                push_size = int(opcode[4:]) if len(opcode) > 4 else 1
                i += 2 + (push_size * 2)  # +2 para o próprio PUSH
                continue
        else:
            # Se não reconhecer, adicionar como UNKNOWN
            opcodes.append(f'UNKNOWN({byte_hex})')
        
        i += 2
    
    return opcodes

def bytecode_to_opcodes_string(bytecode_hex: str) -> str:
    """
    Converte bytecode em string de opcodes separados por espaço.
    """
    opcodes = bytecode_to_opcodes(bytecode_hex)
    return ' '.join(opcodes) if opcodes else ''

def process_merged_files():
    """Processa todos os arquivos merged e gera CSVs com opcodes."""
    
    merged_dir = Path('./processed_data_merged')
    output_dir = Path('./processed_data_opcodes')
    
    # Criar diretório de output
    output_dir.mkdir(exist_ok=True)
    
    print("="*70)
    print("CONVERTENDO BYTECODES EM OPCODES EVM")
    print("="*70)
    print()
    
    merged_files = sorted([f for f in merged_dir.glob('*.csv')])
    
    for merged_file in merged_files:
        print(f"Processando: {merged_file.name}")
        
        # Ler arquivo merged
        df = pd.read_csv(merged_file)
        
        # Converter bytecode em opcodes
        print("  📊 Convertendo bytecodes em opcodes...", end='', flush=True)
        df['opcodes'] = df['bytecode'].apply(bytecode_to_opcodes_string)
        print(" ✓")
        
        # Calcular estatísticas
        print("  📈 Calculando estatísticas...", end='', flush=True)
        df['opcode_count'] = df['opcodes'].apply(lambda x: len(x.split()) if x else 0)
        df['bytecode_length'] = df['bytecode'].apply(lambda x: len(x) if x else 0)
        print(" ✓")
        
        # Selecionar colunas para output
        output_columns = [col for col in df.columns if col != 'bytecode'] + ['bytecode']
        df_output = df[output_columns]
        
        # Salvar
        output_file = output_dir / merged_file.name.replace('_merged', '_opcodes')
        df_output.to_csv(output_file, index=False)
        
        # Estatísticas
        avg_opcodes = df['opcode_count'].mean()
        max_opcodes = df['opcode_count'].max()
        min_opcodes = df['opcode_count'].min()
        
        print(f"  ✓ Salvo: {output_file.name}")
        print(f"    - Registros: {len(df)}")
        print(f"    - Opcode count: avg={avg_opcodes:.0f}, max={max_opcodes}, min={min_opcodes}")
        print()
    
    print("="*70)
    print(f"✓ Todos os arquivos convertidos em: {output_dir.absolute()}")
    print("="*70)

def generate_opcode_summary():
    """Gera resumo dos opcodes encontrados em todos os arquivos."""
    
    opcodes_dir = Path('./processed_data_opcodes')
    
    print("\n" + "="*70)
    print("RESUMO DE OPCODES")
    print("="*70)
    print()
    
    from collections import Counter
    
    all_opcodes = Counter()
    total_files = 0
    total_contracts = 0
    
    for csv_file in opcodes_dir.glob('*.csv'):
        df = pd.read_csv(csv_file)
        total_files += 1
        total_contracts += len(df)
        
        # Contar opcodes
        for opcodes_str in df['opcodes']:
            if opcodes_str:
                opcodes = opcodes_str.split()
                all_opcodes.update(opcodes)
    
    print(f"📊 Estatísticas gerais:")
    print(f"  - Arquivos processados: {total_files}")
    print(f"  - Total de contratos: {total_contracts}")
    print(f"  - Opcodes únicos encontrados: {len(all_opcodes)}")
    print()
    
    print("🔝 Top 20 Opcodes mais frequentes:")
    print("-"*70)
    for opcode, count in all_opcodes.most_common(20):
        percentage = (count / sum(all_opcodes.values())) * 100
        print(f"  {opcode:<20} {count:>10,}  ({percentage:>5.2f}%)")

if __name__ == '__main__':
    process_merged_files()
    generate_opcode_summary()
