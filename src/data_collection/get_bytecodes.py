import pandas as pd
import os
from web3 import Web3
from pathlib import Path

# Configurar conexão com BSC (Binance Smart Chain)
BSC_RPC_URL = "https://bsc-dataseed.binance.org"
web3 = Web3(Web3.HTTPProvider(BSC_RPC_URL))

# Verificar conexão
if not web3.is_connected():
    print("Aviso: Não foi possível conectar ao BSC RPC")

def get_bytecode(contract_address):
    """
    Busca o bytecode de um contrato na rede BSC.
    
    Args:
        contract_address: Endereço do contrato (string)
        
    Returns:
        String com o bytecode ou None se falhar
    """
    try:
        # Validar e formatar endereço
        if not Web3.is_address(contract_address):
            return None
        
        contract_address = Web3.to_checksum_address(contract_address)
        bytecode = web3.eth.get_code(contract_address).hex()
        
        return bytecode if bytecode != "0x" else None
    except Exception as e:
        print(f"Erro ao buscar bytecode de {contract_address}: {e}")
        return None

def process_csv_file(input_csv_path, output_csv_path):
    """
    Processa um CSV de contratos e cria um novo CSV com contract e bytecode.
    
    Args:
        input_csv_path: Caminho do CSV de entrada
        output_csv_path: Caminho do CSV de saída
    """
    try:
        # Ler CSV
        df = pd.read_csv(input_csv_path, index_col=0)
        
        print(f"Processando: {input_csv_path}")
        print(f"Total de contratos: {len(df)}")
        
        # Extrair apenas coluna de contrato
        contracts = df['contract'].tolist()
        
        # Buscar bytecodes
        bytecodes = []
        for idx, contract_addr in enumerate(contracts):
            bytecode = get_bytecode(contract_addr)
            bytecodes.append(bytecode)
            
            # Mostrar progresso a cada 10 registros
            if (idx + 1) % 10 == 0:
                print(f"  Processados: {idx + 1}/{len(contracts)}")
        
        # Criar novo dataframe apenas com contract e bytecode
        result_df = pd.DataFrame({
            'contract': contracts,
            'bytecode': bytecodes
        })
        
        # Salvar novo CSV
        result_df.to_csv(output_csv_path, index=False)
        print(f"✓ Salvo em: {output_csv_path}\n")
        
        return True
    except Exception as e:
        print(f"Erro ao processar {input_csv_path}: {e}\n")
        return False

def process_all_csv_files(input_dir=".", output_dir="../processed_data_bytecodes"):
    """
    Processa todos os CSVs de um diretório que contenham contratos.
    
    Args:
        input_dir: Diretório com os CSVs
        output_dir: Diretório de saída para os arquivos de bytecode
    """
    # Criar diretório de saída se não existir
    output_path = os.path.join(input_dir, output_dir)
    os.makedirs(output_path, exist_ok=True)
    print(f"Diretório de saída: {output_path}\n")
    
    # CSVs que contêm contratos
    contract_csvs = [
        "safe_contracts.csv",
        "unsafe_contracts.csv",
        "unsafe_blacklist.csv",
        "unsafe_cannot_sell_all.csv",
        "unsafe_hidden_owner.csv",
        "unsafe_high_buy_tax.csv",
        "unsafe_high_sell_tax.csv",
        "unsafe_honeypots.csv",
        "unsafe_low_lp_lock.csv",
        "unsafe_mintale.csv",
        "unsafe_proxy_contract.csv",
        "unsafe_selfdestruct.csv",
        "unsafe_trading_cooldown.csv",
        "unsafe_transfer_pausable.csv",
        "unsafe_whitelist_restricted.csv"
    ]
    
    for csv_file in contract_csvs:
        input_path = os.path.join(input_dir, csv_file)
        
        if not os.path.exists(input_path):
            print(f"Arquivo não encontrado: {input_path}")
            continue
        
        # Gerar nome do arquivo de saída
        base_name = os.path.splitext(csv_file)[0]
        output_file_path = os.path.join(output_path, f"{base_name}_bytecode.csv")
        
        process_csv_file(input_path, output_file_path)

if __name__ == "__main__":
    # Processar todos os CSVs do diretório atual
    current_dir = os.path.dirname(os.path.abspath(__file__))
    process_all_csv_files(current_dir)
