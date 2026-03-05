#!/usr/bin/env python3
"""
Script para vetorização de opcodes usando TF-IDF.
Cria matriz de features para análise e modelos de ML.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from collections import Counter
import math
import pickle

class TfidfVectorizer:
    """Implementação própria de TF-IDF sem dependências."""
    
    def __init__(self, max_features=None):
        self.max_features = max_features
        self.feature_names = None
        self.idf_values = None
        self.vocabulary = None
    
    def fit(self, texts):
        """Ajustar vectorizer nos textos."""
        # Contar frequência de features
        feature_counts = Counter()
        doc_count = len(texts)
        doc_freq = Counter()
        
        for text in texts:
            if not text or pd.isna(text):
                continue
            
            tokens = text.split()
            unique_tokens = set(tokens)
            
            for token in tokens:
                feature_counts[token] += 1
            
            for token in unique_tokens:
                doc_freq[token] += 1
        
        # Pegar top features
        if self.max_features:
            self.feature_names = [f for f, _ in feature_counts.most_common(self.max_features)]
        else:
            self.feature_names = list(feature_counts.keys())
        
        # Criar vocabulário
        self.vocabulary = {name: idx for idx, name in enumerate(self.feature_names)}
        
        # Calcular IDF
        self.idf_values = {}
        for feature in self.feature_names:
            idf = math.log(doc_count / doc_freq.get(feature, 1))
            self.idf_values[feature] = idf
        
        return self
    
    def transform(self, texts):
        """Transformar textos em matriz TF-IDF."""
        matrix = []
        
        for text in texts:
            vector = [0.0] * len(self.feature_names)
            
            if text and not pd.isna(text):
                tokens = text.split()
                token_counts = Counter(tokens)
                
                # Calcular TF-IDF para cada token
                for token, count in token_counts.items():
                    if token in self.vocabulary:
                        idx = self.vocabulary[token]
                        tf = count / len(tokens)  # TF normalizado
                        idf = self.idf_values.get(token, 0)
                        vector[idx] = tf * idf
            
            matrix.append(vector)
        
        return np.array(matrix)
    
    def fit_transform(self, texts):
        """Fit e transform em um passo."""
        self.fit(texts)
        return self.transform(texts)

def vectorize_opcodes():
    """Vetorizar opcodes usando TF-IDF."""
    
    print("="*75)
    print("VETORIZAÇÃO DE OPCODES COM TF-IDF")
    print("="*75)
    print()
    
    # Carregar dados limpos
    clean_file = Path('./processed_data_cleaned/contracts_clean.csv')
    print(f"📂 Carregando: {clean_file.name}")
    
    df = pd.read_csv(clean_file)
    print(f"  ✓ {len(df)} contratos carregados")
    print()
    
    # Criar vectorizer
    print("🔢 Criando vectorizer TF-IDF...")
    vectorizer = TfidfVectorizer(max_features=5000)
    
    # Fit e transform
    print("  - Ajustando no dataset...")
    X = vectorizer.fit_transform(df['opcodes_clean'])
    
    print(f"  ✓ Matriz criada: {X.shape[0]} contratos x {X.shape[1]} features")
    print(f"  ✓ Features (opcodes únicos): {vectorizer.feature_names[:10]}...")
    print()
    
    # Salvar resultados
    output_dir = Path('./processed_data_cleaned')
    
    # 1. Salvar matriz como CSV (denso)
    print("💾 Salvando resultados...")
    print()
    
    df_tfidf = pd.DataFrame(
        X,
        columns=vectorizer.feature_names
    )
    
    tfidf_csv = output_dir / 'contracts_tfidf.csv'
    df_tfidf.to_csv(tfidf_csv)
    print(f"  ✓ Matriz TF-IDF (CSV): {tfidf_csv}")
    print(f"    Tamanho: {tfidf_csv.stat().st_size / 1024 / 1024:.2f} MB")
    
    # 2. Salvar matriz no formato NPZ (esparso)
    try:
        import scipy.sparse
        
        # Converter para formato esparso
        X_sparse = scipy.sparse.csr_matrix(X)
        tfidf_npz = output_dir / 'contracts_tfidf.npz'
        scipy.sparse.save_npz(tfidf_npz, X_sparse)
        print(f"  ✓ Matriz TF-IDF (NPZ esparso): {tfidf_npz}")
        print(f"    Tamanho: {tfidf_npz.stat().st_size / 1024 / 1024:.2f} MB")
    except ImportError:
        print("  ⚠ scipy não disponível, pulando formato NPZ")
    
    # 3. Salvar vocabulário
    vocab_file = output_dir / 'tfidf_vocabulary.txt'
    with open(vocab_file, 'w') as f:
        f.write("feature,position,idf_value\n")
        for feature, idx in sorted(vectorizer.vocabulary.items(), key=lambda x: x[1]):
            idf = vectorizer.idf_values.get(feature, 0)
            f.write(f"{feature},{idx},{idf:.4f}\n")
    print(f"  ✓ Vocabulário: {vocab_file}")
    
    # 4. Salvar vectorizer
    vectorizer_file = output_dir / 'tfidf_vectorizer.pkl'
    with open(vectorizer_file, 'wb') as f:
        pickle.dump(vectorizer, f)
    print(f"  ✓ Vectorizer (pickle): {vectorizer_file}")
    
    # 5. Criar dataset com labels + TF-IDF
    print()
    print("📊 Criando dataset com labels...")
    
    df_labeled = df[['contract', 'name', 'symbol', 'safe', 'scam_types']].copy()
    df_labeled = df_labeled.reset_index(drop=True)
    df_tfidf_reset = df_tfidf.reset_index(drop=True)
    df_labeled = pd.concat([df_labeled, df_tfidf_reset], axis=1)
    
    labeled_file = output_dir / 'contracts_labeled_tfidf.csv'
    df_labeled.to_csv(labeled_file, index=False)
    print(f"  ✓ Dataset com labels: {labeled_file}")
    print(f"    Tamanho: {labeled_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    # Análise
    print()
    print("="*75)
    print("📈 ANÁLISE DA VETORIZAÇÃO")
    print("="*75)
    print()
    
    print(f"Dimensões da matriz TF-IDF:")
    print(f"  - Linhas (contratos): {X.shape[0]}")
    print(f"  - Colunas (features/opcodes): {X.shape[1]}")
    print(f"  - Densidade: {(X != 0).sum() / X.size * 100:.2f}%")
    
    # Estatísticas por coluna
    col_sums = X.sum(axis=0)
    col_max = X.max(axis=0)
    col_min = X.min(axis=0)
    
    print(f"\nEstatísticas TF-IDF:")
    print(f"  - Max valor na matriz: {col_max.max():.4f}")
    min_nonzero = col_min[col_min > 0]
    if len(min_nonzero) > 0:
        print(f"  - Min valor (não-zero): {min_nonzero.min():.4f}")
    else:
        print(f"  - Min valor (não-zero): 0.0000")
    print(f"  - Média: {col_sums.mean():.4f}")
    
    # Features com maior IDF
    print()
    print("🔝 Top 15 Features com maior IDF:")
    print("-"*75)
    print(f"{'Feature':<20} {'Posição':>10} {'IDF':>12}")
    print("-"*75)
    
    sorted_features = sorted(
        vectorizer.idf_values.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    for feature, idf in sorted_features[:15]:
        pos = vectorizer.vocabulary.get(feature, -1)
        print(f"{feature:<20} {pos:>10} {idf:>12.4f}")
    
    # Estatísticas por contrato
    print()
    print("🔝 Contratos com maior TF-IDF médio:")
    print("-"*75)
    
    row_scores = X.mean(axis=1)
    top_indices = np.argsort(row_scores)[-10:][::-1]
    
    print(f"{'Contrato':<50} {'Score médio':>15}")
    print("-"*75)
    for idx in top_indices:
        contract = df.iloc[idx]['contract']
        score = row_scores[idx]
        print(f"{contract:<50} {score:>15.4f}")
    
    print()
    print("="*75)
    print("✅ VETORIZAÇÃO CONCLUÍDA!")
    print("="*75)
    print()
    print("Arquivos gerados:")
    print(f"  • contracts_tfidf.csv - Matriz TF-IDF (formato denso)")
    print(f"  • contracts_labeled_tfidf.csv - Dataset com labels + TF-IDF")
    print(f"  • tfidf_vocabulary.txt - Dicionário de features")
    print(f"  • tfidf_vectorizer.pkl - Vectorizer salvavel")
    print()
    print(f"Para usar em modelos de ML:")
    print(f"  import pickle")
    print(f"  import pandas as pd")
    print(f"  ")
    print(f"  df = pd.read_csv('contracts_labeled_tfidf.csv', index_col=0)")
    print(f"  X = df.iloc[:, 4:]  # Features TF-IDF")
    print(f"  y = df['safe']      # Label")

if __name__ == '__main__':
    vectorize_opcodes()
