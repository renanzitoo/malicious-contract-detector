import json
import csv
import time
import requests
from tqdm import tqdm

# =========================
# CONFIG
# =========================

CHAIN_ID = "56"  # BSC (BNB Chain)
INPUT_FILE = "traded_tokens.json"
OUTPUT_FILE = "token_security_report.csv"
DELAY_BETWEEN_REQUESTS = 2.0  # 30 req/min → 1 req a cada 2 segundos

GOPLUS_URL = f"https://api.gopluslabs.io/api/v1/token_security/{CHAIN_ID}"

# =========================
# CLASSIFICAÇÃO DE SCAM
# =========================

def classify_risks(data: dict) -> list[str]:
    """Retorna lista de tipos de risco encontrados no token."""
    risks = []

    def flag(field):
        return str(data.get(field, "0")) == "1"

    def val(field, default="0"):
        return data.get(field, default)

    if flag("is_honeypot"):
        risks.append("honeypot")

    buy_tax = float(val("buy_tax") or 0)
    sell_tax = float(val("sell_tax") or 0)
    if buy_tax > 0.10:
        risks.append(f"high_buy_tax({int(buy_tax*100)}%)")
    if sell_tax > 0.10:
        risks.append(f"high_sell_tax({int(sell_tax*100)}%)")

    if flag("is_mintable"):
        risks.append("mintable")

    if flag("is_blacklisted") or flag("is_blacklist"):
        risks.append("blacklist")

    if flag("can_take_back_ownership"):
        risks.append("can_take_back_ownership")

    if flag("hidden_owner"):
        risks.append("hidden_owner")

    if flag("selfdestruct"):
        risks.append("selfdestruct")

    if flag("is_anti_whale") and flag("is_anti_whale_modifiable"):
        risks.append("modifiable_anti_whale")

    if flag("is_proxy"):
        risks.append("proxy_contract")

    if flag("trading_cooldown"):
        risks.append("trading_cooldown")

    if flag("transfer_pausable"):
        risks.append("transfer_pausable")

    if flag("cannot_buy"):
        risks.append("cannot_buy")

    if flag("cannot_sell_all"):
        risks.append("cannot_sell_all")

    if flag("is_whitelisted") and not flag("is_blacklisted"):
        risks.append("whitelist_restricted")

    lp_holders = data.get("lp_holders", [])
    if lp_holders:
        locked_ratio = sum(
            float(h.get("percent", 0))
            for h in lp_holders
            if str(h.get("is_locked", 0)) == "1"
        )
        if locked_ratio < 0.5:
            risks.append(f"low_lp_lock({int(locked_ratio*100)}%)")

    return risks


# =========================
# CHAMADA À API
# =========================

def fetch_security_batch(addresses: list[str]) -> dict:
    """Consulta GoPlus para um lote de endereços. Retorna dict {address_lower: data}.
    Faz até MAX_RETRIES tentativas com backoff em caso de rate limit (code 4029).
    """
    joined = ",".join(addresses)
    MAX_RETRIES = 8
    wait = 5  # segundos iniciais de espera no backoff

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(GOPLUS_URL, params={"contract_addresses": joined}, timeout=20)
            resp.raise_for_status()
            body = resp.json()
            code = body.get("code")

            if code == 1:
                return body.get("result", {})

            if code == 4029:
                tqdm.write(f"  [rate limit] aguardando {wait}s (tentativa {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
                wait = min(wait * 2, 60)  # backoff exponencial, máx 60s
                continue

            # outro erro da API
            tqdm.write(f"  [AVISO] code={code} msg={body.get('message')} — pulando batch")
            return {}

        except Exception as e:
            tqdm.write(f"  [ERRO] {e} — tentativa {attempt}/{MAX_RETRIES}")
            time.sleep(wait)
            wait = min(wait * 2, 60)

    tqdm.write("  [FALHA] batch descartado após todas as tentativas")
    return {}


# =========================
# PROCESSAMENTO PRINCIPAL
# =========================

def process_tokens():
    with open(INPUT_FILE) as f:
        tokens: list[str] = json.load(f)

    print(f"Tokens carregados: {len(tokens)}")

    eta_min = len(tokens) * DELAY_BETWEEN_REQUESTS / 60
    print(f"1 token por request  |  Rate limit: 30 req/min  |  ETA: ~{eta_min:.1f} min\n")

    rows = []
    with tqdm(total=len(tokens), desc="Tokens processados", unit="token") as pbar:
        for address in tokens:
            t_start = time.time()
            result = fetch_security_batch([address])
            data = result.get(address.lower(), {})

            token_name = data.get("token_name", "UNKNOWN") or "UNKNOWN"
            token_symbol = data.get("token_symbol", "") or ""

            if not data:
                rows.append({
                    "contract":   address,
                    "name":       "N/A",
                    "symbol":     "N/A",
                    "safe":       "unknown",
                    "scam_types": "api_no_data",
                })
            else:
                risks = classify_risks(data)
                rows.append({
                    "contract":   address,
                    "name":       token_name,
                    "symbol":     token_symbol,
                    "safe":       "yes" if len(risks) == 0 else "no",
                    "scam_types": "; ".join(risks) if risks else "",
                })

            pbar.update(1)

            # Rate limit: aguarda o tempo restante para completar 2s por request
            elapsed = time.time() - t_start
            sleep_time = max(0.0, DELAY_BETWEEN_REQUESTS - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

    # Escreve CSV
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["contract", "name", "symbol", "safe", "scam_types"])
        writer.writeheader()
        writer.writerows(rows)

    # Resumo
    total = len(rows)
    safe_count = sum(1 for r in rows if r["safe"] == "yes")
    unsafe_count = sum(1 for r in rows if r["safe"] == "no")
    unknown_count = sum(1 for r in rows if r["safe"] == "unknown")

    print(f"\nRelatório salvo em: {OUTPUT_FILE}")
    print(f"  Total:     {total}")
    print(f"  Seguros:   {safe_count}")
    print(f"  Inseguros: {unsafe_count}")
    print(f"  Sem dados: {unknown_count}")


if __name__ == "__main__":
    process_tokens()
