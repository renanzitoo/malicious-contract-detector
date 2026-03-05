#!/usr/bin/env python3
"""
Script para limpeza e normalização do dataset de opcodes.
Versão simplificada sem dependências externas.
"""

import pandas as pd
from pathlib import Path
import re

class OpcodesDatasetCleaner:
    """Classe para limpeza e normalização de dataset de opcodes."""
    
    # Opcodes muito comuns que não agregam informação
    COMMON_OPCODES = {'JUMPDEST', 'POP', 'PUSH1', 'PUSH2'}
    
    # Tamanho mínimo de sequência de opcodes
    MIN_OPCODE_LENGTH = 10
    
    def __init__(self, remove_common=True, min_length=None, remove_unknown=False):
        """
        Inicializar limpador.
        
        Args:
            remove_common: Remover opcodes muito comuns
            min_length: Tamanho mínimo de sequência
            remove_unknown: Remover linhas com UNKNOWN
        """
        self.remove_common = remove_common
        self.min_length = min_length or self.MIN_OPCODE_LENGTH
        self.remove_unknown = remove_unknown
        self.stats = {
            'total_loaded': 0,
            'after_cleaning': 0,
            'removed_empty': 0,
            'removed_too_short': 0,
            'removed_with_unknown': 0,
        }
    
    def clean_opcodes_string(self, opcodes_str):
        """
        Limpar uma string de opcodes.
        
        Args:
            opcodes_str: String com opcodes separados por espaço
            
        Returns:
            String limpa ou None se inválida
        """
        if not opcodes_str or pd.isna(opcodes_str):
            return None
        
        # Converter para string se necessário
        opcodes_str = str(opcodes_str)
        
        # Substituir UNKNOWN(xxx) por UNKNOWN
        opcodes_str = re.sub(r'UNKNOWN\([a-f0-9]+\)', 'UNKNOWN', opcodes_str)
        
        # Remover o bytecode hexadecimal que às vezes aparece
        opcodes_str = re.sub(r'\s+[a-f0-9]{20,}', '', opcodes_str)
        
        # Dividir em tokens
        tokens = opcodes_str.split()
        
        # Remover tokens vazios/inválidos
        tokens = [t.strip() for t in tokens if t and t.strip()]
        
        # Remover opcodes muito comuns (opcional)
        if self.remove_common:
            tokens = [t for t in tokens if t not in self.COMMON_OPCODES]
        
        if not tokens:
            return None
        
        # Remover duplicatas consecutivas
        cleaned_tokens = [tokens[0]]
        for t in tokens[1:]:
            if t != cleaned_tokens[-1]:
                cleaned_tokens.append(t)
        
        return ' '.join(cleaned_tokens)
    
    def process_csv(self, csv_path):
        """
        Processar um arquivo CSV de opcodes.
        
        Args:
            csv_path: Caminho do arquivo CSV
            
        Returns:
            DataFrame limpo
        """
        df = pd.read_csv(csv_path)
        
        self.stats['total_loaded'] += len(df)
        
        # Limpar opcodes
        df['opcodes_clean'] = df['opcodes'].apply(self.clean_opcodes_string)
        
        # Remover linhas com opcodes vazios
        df_clean = df[df['opcodes_clean'].notna()].copy()
        self.stats['removed_empty'] += len(df) - len(df_clean)
        
        # Remover sequências muito curtas
        df_clean['opcode_count'] = df_clean['opcodes_clean'].apply(
            lambda x: len(x.split()) if x else 0
        )
        df_before = len(df_clean)
        df_clean = df_clean[df_clean['opcode_count'] >= self.min_length]
        self.stats['removed_too_short'] += df_before - len(df_clean)
        
        # Remover linhas com UNKNOWN (se configurado)
        if self.remove_unknown:
            df_before = len(df_clean)
            df_clean = df_clean[~df_clean['opcodes_clean'].str.contains('UNKNOWN', na=False)]
            self.stats['removed_with_unknown'] += df_before - len(df_clean)
        
        self.stats['after_cleaning'] += len(df_clean)
        
        return df_clean
    
    def process_all_files(self, input_dir='./processed_data_opcodes'):
        """
        Processar todos os arquivos de opcodes.
        
        Args:
            input_dir: Diretório com arquivos de opcodes
            
        Returns:
            DataFrame com todos os dados limpos
        """
        input_dir = Path(input_dir)
        
        all_data = []
        
        for csv_file in sorted(input_dir.glob('*.csv')):
            print(f"  Processando: {csv_file.name}")
            df = self.process_csv(csv_file)
            all_data.append(df)
        
        df_combined = pd.concat(all_data, ignore_index=True)
        return df_combined
    
    def extract_unique_opcodes(self, df):
        """
        Extrair lista de opcodes únicos do dataset.
        
        Args:
            df: DataFrame com coluna 'opcodes_clean'
            
        Returns:
            Dicionário com contagem de opcodes
        """
        opcode_counts = {}
        
        for opcodes_str in df['opcodes_clean']:
            if opcodes_str:
                tokens = opcodes_str.split()
                for token in tokens:
                    opcode_counts[token] = opcode_counts.get(token, 0) + 1
        
        # Ordenar por frequência
        return dict(sorted(opcode_counts.items(), key=lambda x: x[1], reverse=True))

def main():
    print("="*75)
    print("LIMPEZA E NORMALIZAÇÃO DO DATASET DE OPCODES")
    print("="*75)
    print()
    
    output_dir = Path('./processed_data_cleaned')
    output_dir.mkdir(exist_ok=True)
    
    # Inicializar limpador
    cleaner = OpcodesDatasetCleaner(
        remove_common=True,
        min_length=10,
        remove_unknown=False  # Manter UNKNOWN por enquanto
    )
    
    # Processar todos os arquivos
    print("📂 Carregando e limpando arquivos...")
    print()
    df_clean = cleaner.process_all_files()
    
    print()
    print("="*75)
    print("📊 ESTATÍSTICAS DE LIMPEZA")
    print("="*75)
    print(f"\nDados carregados: {cleaner.stats['total_loaded']} contratos")
    print(f"Após limpeza:    {cleaner.stats['after_cleaning']} contratos")
    print(f"\nRemovidos:")
    print(f"  - Opcodes vazios:      {cleaner.stats['removed_empty']}")
    print(f"  - Sequências curtas:   {cleaner.stats['removed_too_short']}")
    print(f"  - Com UNKNOWN:         {cleaner.stats['removed_with_unknown']}")
    print(f"\nTaxa de retenção: {cleaner.stats['after_cleaning']/cleaner.stats['total_loaded']*100:.1f}%")
    
    # Salvar dataset limpo (mantendo as colunas essenciais)
    print()
    print("💾 Salvando dataset limpo...")
    
    # Selecionar colunas relevantes
    cols_to_keep = ['contract', 'name', 'symbol', 'safe', 'scam_types', 'opcodes_clean', 'opcode_count']
    df_output = df_clean[[c for c in cols_to_keep if c in df_clean.columns]].copy()
    
    output_file = output_dir / 'contracts_clean.csv'
    df_output.to_csv(output_file, index=False)
    print(f"  ✓ Salvo: {output_file}")
    print(f"    Tamanho: {output_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    # Estatísticas adicionais
    print()
    print("="*75)
    print("📈 ESTATÍSTICAS DO DATASET LIMPO")
    print("="*75)
    print(f"\nTotal de contratos: {len(df_clean)}")
    print(f"Máximo de opcodes/contrato: {df_clean['opcode_count'].max()}")
    print(f"Mínimo de opcodes/contrato: {df_clean['opcode_count'].min()}")
    print(f"Média de opcodes/contrato: {df_clean['opcode_count'].mean():.0f}")
    
    # Extrair opcodes únicos
    print()
    print("🔍 Extraindo opcodes únicos...")
    opcode_counts = cleaner.extract_unique_opcodes(df_clean)
    
    print(f"\nTotal de opcodes únicos: {len(opcode_counts)}")
    
    # Top 30 opcodes
    print()
    print("🔝 Top 30 Opcodes mais frequentes:")
    print("-"*75)
    print(f"{'Opcode':<20} {'Frequência':>15} {'Percentual':>12}")
    print("-"*75)
    
    total_opcodes = sum(opcode_counts.values())
    for i, (opcode, count) in enumerate(list(opcode_counts.items())[:30]):
        percentage = (count / total_opcodes) * 100
        print(f"{opcode:<20} {count:>15,} {percentage:>11.2f}%")
    
    # Salvar lista de opcodes únicos
    opcodes_file = output_dir / 'unique_opcodes.txt'
    with open(opcodes_file, 'w') as f:
        f.write("opcode,frequency,percentage\n")
        for opcode, count in opcode_counts.items():
            percentage = (count / total_opcodes) * 100
            f.write(f"{opcode},{count},{percentage:.2f}\n")
    print(f"\n  ✓ Opcodes salvos em: {opcodes_file}")
    
    # Ver alguns exemplos
    print()
    print("📋 EXEMPLOS DE OPCODES LIMPOS:")
    print("-"*75)
    for i in range(min(3, len(df_clean))):
        row = df_clean.iloc[i]
        contract = row.get('contract', 'N/A')
        opcodes = row.get('opcodes_clean', '')
        count = row.get('opcode_count', 0)
        print(f"\n{contract}")
        print(f"  Opcodes ({count}): {opcodes[:100]}...")
    
    print()
    print("="*75)
    print("✅ PROCESSAMENTO CONCLUÍDO!")
    print("="*75)
    print(f"\nArquivos gerados em: {output_dir.absolute()}")
    print("\nArquivos criados:")
    print(f"  • contracts_clean.csv - Dataset limpo com opcodes normalizados")
    print(f"  • unique_opcodes.txt - Lista de opcodes únicos com frequências")

if __name__ == '__main__':
    main()
