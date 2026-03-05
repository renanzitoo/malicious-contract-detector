#!/usr/bin/env python3
"""
Script para limpeza e normalização do dataset de opcodes.
Processa os arquivos de opcodes, remove tokens inválidos e cria dataset padronizado.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import re
from sklearn.feature_extraction.text import TfidfVectorizer
import pickle

class OpcodesDatasetCleaner:
    """Classe para limpeza e normalização de dataset de opcodes."""
    
    # Opcodes muito comuns que não agregam informação
    COMMON_OPCODES = {'JUMPDEST', 'POP', 'PUSH1', 'PUSH2'}
    
    # Tamanho mínimo de sequência de opcodes
    MIN_OPCODE_LENGTH = 10
    
    def __init__(self, remove_common=True, min_length=None):
        """
        Inicializar limpador.
        
        Args:
            remove_common: Remover opcodes muito comuns
            min_length: Tamanho mínimo de sequência
        """
        self.remove_common = remove_common
        self.min_length = min_length or self.MIN_OPCODE_LENGTH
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
        
        # Substituir UNKNOWN(xxx) por UNKNOWN
        opcodes_str = re.sub(r'UNKNOWN\([a-f0-9]+\)', 'UNKNOWN', opcodes_str)
        
        # Remover o bytecode hexadecimal que às vezes aparece
        # (sequências longas de hex no final)
        opcodes_str = re.sub(r'\s+[a-f0-9]{20,}', '', opcodes_str)
        
        # Dividir em tokens
        tokens = opcodes_str.split()
        
        # Remover tokens vazios/inválidos
        tokens = [t for t in tokens if t and t != '']
        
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
        
        # Remover linhas com UNKNOWN (opcional - descomente se quiser)
        # df_before = len(df_clean)
        # df_clean = df_clean[~df_clean['opcodes_clean'].str.contains('UNKNOWN', na=False)]
        # self.stats['removed_with_unknown'] += df_before - len(df_clean)
        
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
    
    def vectorize_opcodes(self, df, max_features=5000):
        """
        Vetorizar opcodes usando TF-IDF.
        
        Args:
            df: DataFrame com coluna 'opcodes_clean'
            max_features: Número máximo de features (opcodes únicos)
            
        Returns:
            Tupla (matriz TF-IDF, feature names, vectorizer)
        """
        print("\n📊 Vetorizando opcodes com TF-IDF...")
        
        vectorizer = TfidfVectorizer(
            max_features=max_features,
            token_pattern=r'\b\w+\b',
            lowercase=False,
        )
        
        X = vectorizer.fit_transform(df['opcodes_clean'])
        feature_names = vectorizer.get_feature_names_out()
        
        print(f"  ✓ Criadas {len(feature_names)} features (opcodes únicos)")
        print(f"  ✓ Matriz TF-IDF: {X.shape[0]} contratos x {X.shape[1]} features")
        
        return X, feature_names, vectorizer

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
        min_length=10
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
    
    # Salvar dataset limpo
    print()
    print("💾 Salvando dataset limpo...")
    output_file = output_dir / 'contracts_clean.csv'
    df_clean.to_csv(output_file, index=False)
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
    
    # Ver alguns exemplos
    print()
    print("📋 EXEMPLOS DE OPCODES LIMPOS:")
    print("-"*75)
    for i in range(min(3, len(df_clean))):
        opcodes = df_clean.iloc[i]['opcodes_clean']
        contract = df_clean.iloc[i]['contract']
        print(f"\n{contract}")
        print(f"  {opcodes[:100]}...")
    
    # Vetorização TF-IDF
    print()
    print("="*75)
    print("🔢 VETORIZAÇÃO COM TF-IDF")
    print("="*75)
    print()
    
    X, feature_names, vectorizer = cleaner.vectorize_opcodes(df_clean, max_features=5000)
    
    # Salvar vectorizer
    vectorizer_file = output_dir / 'tfidf_vectorizer.pkl'
    with open(vectorizer_file, 'wb') as f:
        pickle.dump(vectorizer, f)
    print(f"  ✓ Vectorizer salvo: {vectorizer_file}")
    
    # Salvar matriz TF-IDF em formato numpy
    tfidf_file = output_dir / 'contracts_tfidf.npz'
    import scipy.sparse
    scipy.sparse.save_npz(tfidf_file, X)
    print(f"  ✓ Matriz TF-IDF salva: {tfidf_file}")
    
    # Salvar feature names
    features_file = output_dir / 'tfidf_features.txt'
    with open(features_file, 'w') as f:
        for fname in feature_names:
            f.write(fname + '\n')
    print(f"  ✓ Feature names salvos: {features_file}")
    
    # Criar CSV com a matriz TF-IDF densa (apenas os contratos)
    print()
    print("💾 Salvando matriz TF-IDF como CSV...")
    df_tfidf = pd.DataFrame(
        X.toarray(),
        columns=feature_names,
        index=df_clean['contract'].values
    )
    tfidf_csv_file = output_dir / 'contracts_tfidf.csv'
    df_tfidf.to_csv(tfidf_csv_file)
    print(f"  ✓ Salvo: {tfidf_csv_file}")
    print(f"    Tamanho: {tfidf_csv_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    print()
    print("="*75)
    print("✅ PROCESSAMENTO CONCLUÍDO!")
    print("="*75)
    print(f"\nArquivos gerados em: {output_dir.absolute()}")
    print("\nArquivos criados:")
    print(f"  • contracts_clean.csv - Dataset limpo com opcodes normalizados")
    print(f"  • contracts_tfidf.csv - Matriz TF-IDF (formato denso)")
    print(f"  • contracts_tfidf.npz - Matriz TF-IDF (formato esparso)")
    print(f"  • tfidf_vectorizer.pkl - Vectorizer para novos dados")
    print(f"  • tfidf_features.txt - Lista de features (opcodes únicos)")

if __name__ == '__main__':
    main()
