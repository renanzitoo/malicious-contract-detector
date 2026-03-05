#!/usr/bin/env python3
"""
Utilitário para consultar e analisar dados mergidos sem reprocessar na API.
"""

import pandas as pd
from pathlib import Path
from typing import Optional, List
import json

class ContractAnalyzer:
    """Classe para análise dos contratos com bytecodes."""
    
    def __init__(self, data_dir: str = './processed_data_merged'):
        self.data_dir = Path(data_dir)
        self.contracts_db = {}
        self.load_data()
    
    def load_data(self):
        """Carregar todos os CSVs merged."""
        print("📚 Carregando dados merged...")
        for csv_file in self.data_dir.glob('*.csv'):
            key = csv_file.stem.replace('_merged', '')
            self.contracts_db[key] = pd.read_csv(csv_file)
            print(f"  ✓ {key}: {len(self.contracts_db[key])} registros")
    
    def get_contract_info(self, contract_address: str) -> Optional[dict]:
        """Buscar informações de um contrato em todos os bancos."""
        contract_lower = contract_address.lower()
        
        for db_name, df in self.contracts_db.items():
            # Normalizar endereços para comparação
            matches = df[df['contract'].str.lower() == contract_lower]
            if not matches.empty:
                record = matches.iloc[0].to_dict()
                record['source'] = db_name
                return record
        
        return None
    
    def get_bytecode(self, contract_address: str) -> Optional[str]:
        """Obter bytecode de um contrato."""
        info = self.get_contract_info(contract_address)
        if info and 'bytecode' in info:
            return info['bytecode']
        return None
    
    def search_by_symbol(self, symbol: str) -> pd.DataFrame:
        """Buscar contratos por símbolo."""
        results = []
        for db_name, df in self.contracts_db.items():
            if 'symbol' in df.columns:
                matches = df[df['symbol'].str.lower() == symbol.lower()]
                if not matches.empty:
                    matches = matches.copy()
                    matches['source'] = db_name
                    results.append(matches)
        
        if results:
            return pd.concat(results, ignore_index=True)
        return pd.DataFrame()
    
    def search_by_name(self, name: str) -> pd.DataFrame:
        """Buscar contratos por nome (parcial)."""
        results = []
        for db_name, df in self.contracts_db.items():
            if 'name' in df.columns:
                matches = df[df['name'].str.contains(name, case=False, na=False)]
                if not matches.empty:
                    matches = matches.copy()
                    matches['source'] = db_name
                    results.append(matches)
        
        if results:
            return pd.concat(results, ignore_index=True)
        return pd.DataFrame()
    
    def get_stats(self) -> dict:
        """Obter estatísticas gerais."""
        stats = {}
        total_contracts = 0
        total_bytecodes = 0
        
        for db_name, df in self.contracts_db.items():
            total_contracts += len(df)
            total_bytecodes += df['bytecode'].notna().sum()
            stats[db_name] = {
                'total': len(df),
                'with_bytecode': df['bytecode'].notna().sum(),
                'avg_bytecode_size': df['bytecode'].str.len().mean() if df['bytecode'].notna().sum() > 0 else 0
            }
        
        stats['_total'] = {
            'total_contracts': total_contracts,
            'total_bytecodes': total_bytecodes,
            'coverage': f"{total_bytecodes/total_contracts*100:.1f}%" if total_contracts > 0 else "0%"
        }
        
        return stats
    
    def export_query_result(self, df: pd.DataFrame, output_file: str):
        """Exportar resultado de consulta."""
        output_path = Path(output_file)
        df.to_csv(output_path, index=False)
        print(f"✓ Resultado salvo em: {output_path}")


def demo():
    """Demonstração de uso."""
    print("="*70)
    print("ANALISADOR DE CONTRATOS COM BYTECODES")
    print("="*70)
    print()
    
    # Inicializar
    analyzer = ContractAnalyzer()
    
    # Estatísticas
    print("\n📊 ESTATÍSTICAS GERAIS")
    print("="*70)
    stats = analyzer.get_stats()
    for db_name, data in stats.items():
        if db_name.startswith('_'):
            print(f"\n{db_name[1:].upper()}:")
            for k, v in data.items():
                print(f"  {k}: {v}")
        else:
            print(f"\n{db_name}:")
            print(f"  Total: {data['total']}")
            print(f"  Com bytecode: {data['with_bytecode']}")
            print(f"  Tamanho médio bytecode: {data['avg_bytecode_size']:.0f} chars")
    
    # Exemplo: buscar um contrato
    print("\n\n💡 EXEMPLOS DE CONSULTAS")
    print("="*70)
    print("\nExemplos de uso:")
    print("  analyzer.get_contract_info('0x...')")
    print("  analyzer.get_bytecode('0x...')")
    print("  analyzer.search_by_symbol('USDT')")
    print("  analyzer.search_by_name('Token')")


if __name__ == '__main__':
    demo()
