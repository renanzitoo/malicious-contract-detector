from web3 import Web3
from tqdm import tqdm
import json
import time

# =========================
# CONFIG
# =========================

RPC_URL = "https://1rpc.io/bnb"
w3 = Web3(Web3.HTTPProvider(RPC_URL))

# PancakeSwap V2 Factory (BNB Chain)
PANCAKE_V2_FACTORY = Web3.to_checksum_address("0xcA143Ce32Fe78f1f7019d7d551a6402fC5350c73")

# Evento Swap(address,uint,uint,uint,uint,address)
SWAP_TOPIC = Web3.to_hex(w3.keccak(text="Swap(address,uint256,uint256,uint256,uint256,address)"))

BLOCK_RANGE = 3000   # últimos blocos para buscar
TARGET_TOKENS = 1500   # quantidade desejada
MAX_RUNTIME = 5 * 60 * 60  # 20 minutos em segundos


# =========================
# ABI mínima para pair
# =========================

PAIR_ABI = [
    {
        "constant": True,
        "inputs": [],
        "name": "token0",
        "outputs": [{"name": "", "type": "address"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "token1",
        "outputs": [{"name": "", "type": "address"}],
        "type": "function"
    }
]


# =========================
# FUNÇÃO PRINCIPAL
# =========================

def get_swap_pairs(start_block, end_block, deadline, chunk_size=500):
    pairs = set()
    current = start_block

    while current <= end_block:
        if time.time() > deadline:
            print("Timeout atingido em get_swap_pairs.")
            break
        chunk_end = min(current + chunk_size - 1, end_block)
        try:
            logs = w3.eth.get_logs({
                "fromBlock": current,
                "toBlock": chunk_end,
                "topics": [SWAP_TOPIC]
            })
            for log in logs:
                pairs.add(log["address"])
        except Exception as e:
            print(f"Erro no bloco {current}-{chunk_end}: {e}")
        current = chunk_end + 1

    return list(pairs)


def extract_tokens_from_pairs(pairs, deadline):
    tokens = set()

    for pair_addr in tqdm(pairs):
        if time.time() > deadline:
            print("Timeout atingido em extract_tokens_from_pairs.")
            break
        try:
            pair = w3.eth.contract(address=pair_addr, abi=PAIR_ABI)

            token0 = pair.functions.token0().call()
            token1 = pair.functions.token1().call()

            tokens.add(token0)
            tokens.add(token1)

        except Exception:
            continue

    return list(tokens)


def filter_real_contracts(addresses, deadline):
    valid = []
    for addr in tqdm(addresses):
        if time.time() > deadline:
            print("Timeout atingido em filter_real_contracts.")
            break
        try:
            code = w3.eth.get_code(addr)
            if len(code) > 1000:  # remove proxies simples
                valid.append(addr)
        except:
            continue

    return valid


def main():
    deadline = time.time() + MAX_RUNTIME
    latest = w3.eth.block_number
    start = latest - BLOCK_RANGE

    print("Buscando swaps...")
    pairs = get_swap_pairs(start, latest, deadline)

    print("Pares encontrados:", len(pairs))

    if time.time() > deadline:
        print("Tempo esgotado antes de extrair tokens.")
        return

    print("Extraindo tokens...")
    tokens = extract_tokens_from_pairs(pairs, deadline)

    print("Tokens brutos:", len(tokens))

    if time.time() > deadline:
        print("Tempo esgotado antes de filtrar contratos.")
        tokens = tokens[:TARGET_TOKENS]
    else:
        print("Filtrando contratos reais...")
        tokens = filter_real_contracts(tokens, deadline)
        print("Tokens válidos:", len(tokens))
        tokens = tokens[:TARGET_TOKENS]

    with open("traded_tokens.json", "w") as f:
        json.dump(tokens, f, indent=2)

    print("Finalizado. Tokens salvos em traded_tokens.json")


if __name__ == "__main__":
    main()