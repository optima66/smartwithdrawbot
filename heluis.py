import requests
import time
from datetime import datetime, timedelta, timezone
import json
import pytz
PCASH_ADDRESSES = {
    "9fhQBbumKEFuXtMBDw8AaQyAjCorLGJQiS3skWZdQyQD": "MAIN PRIVACY CASH",
    "AWexibGxNFKTa1b5R5MN4PJr9HWnWRwf8EW9g8cLx3dM": "PRIVACY CASH AUTHORITY",
    "2vV7xhCMWRrcLiwGoTaTRgvx98ku98TRJKPXhsS8jvBV": "PRIVACY CASH ADDRESS#1",
    "2y7MHF7BMKs7FpGVXMyMGU5cQZZPyJrj3p57Wd4T7zec": "PRIVACY CASH ADDRESS#2",
    "ApQ58xLSnvNut2scEx1YHE3JyGP6eX3cJZ2oDzn6x2j1": "PRIVACY CASH ADDRESS#3",
    "AF8VuwCncKd5ZBnLYYnMjqh4vLch8mjqE75sFe5ZjRFW": "PRIVACY CASH WITHDRAW RELATED ADDRESS?",
    "9C7Z7w5atZk735zsUbEwuiJd5ecFA84x3RQfvh2hVSc4": "PRIVACY CASH BPF Upgradeable Loader",
    "4AV2Qzp3N4c9RfzyEbNZs2wqWfW4EwKnnxFAZCndvfGh": "PRIVACY CASH POOL",
}
from dotenv import dotenv_values

config = dotenv_values(".env")  
API_KEY = config['HELIUS_API_KEY']

PROGRAM = "9fhQBbumKEFuXtMBDw8AaQyAjCorLGJQiS3skWZdQyQD" # contract main privacy cash
# PROGRAM = "2vV7xhCMWRrcLiwGoTaTRgvx98ku98TRJKPXhsS8jvBV" # pcash address #1
PROGRAM = "AF8VuwCncKd5ZBnLYYnMjqh4vLch8mjqE75sFe5ZjRFW" # pcash withdraw related address

BASE_URL = f"https://api.helius.xyz/v0/addresses/{PROGRAM}/transactions?api-key={API_KEY}"

# Configuration
FETCH_MODE = "last_24h"          # "all" or "last_24h"
TARGET_TX_COUNT = 2000            # only used if FETCH_MODE == "all"
BATCH_SIZE = 100
SLEEP_BETWEEN_BATCHES = 0.4

# Calculate cutoff timestamp
now = datetime.now(timezone.utc)
cutoff_time = now - timedelta(hours=24)
last_cutoff = int(cutoff_time.timestamp())

print(f"Mode: {FETCH_MODE}")
if FETCH_MODE == "last_24h":
    print(f"Fetching txs since {cutoff_time.strftime('%Y-%m-%d %H:%M UTC')}")
else:
    print(f"Fetching up to {TARGET_TX_COUNT} recent transactions...")

all_txs = []
before = None
def get_total_value_sol_withdraw(tx,fee_payer):
    total_large_outflow = 0.0
    for acc in tx.get("accountData", []):
        change = acc.get("nativeBalanceChange", 0)
        addr = acc.get("account", "?")
        
        if (change < -1_000_000 and              # > 0.001 SOL outflow
            addr != fee_payer and
            not addr.startswith("111111") and
            "ComputeBudget" not in addr and
            addr != PROGRAM):
            total_large_outflow += abs(change)

    value_sol = total_large_outflow / 1_000_000_000
    value_sol_line = f"{value_sol:.5f} SOL (sum large outflows excl. fee payer)"
    return value_sol, value_sol_line


while True:
    params = {"limit": BATCH_SIZE}
    if before:
        params["before-signature"] = before

    resp = requests.get(BASE_URL, params=params)
    if resp.status_code != 200:
        print("Error:", resp.status_code, resp.text)
        break

    page = resp.json()
    if not page:
        print("No more transactions.")
        break

    if FETCH_MODE == "last_24h":
        oldest = page[-1].get("timestamp", 0)
        if oldest < last_cutoff:
            page = [tx for tx in page if tx.get("timestamp", 0) >= last_cutoff]
            all_txs.extend(page)
            print("Reached time cutoff → stopping.")
            break

    all_txs.extend(page)
    before = page[-1]["signature"]

    print(f"Fetched {len(page)} txs → Total: {len(all_txs):,}")

    if FETCH_MODE == "all" and len(all_txs) >= TARGET_TX_COUNT:
        break

    time.sleep(SLEEP_BETWEEN_BATCHES)

print(f"\nCollected {len(all_txs)} transactions.\n")

TOKEN_MINTS = {
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": "USDC",
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": "USDT",
    "oreoN2tQbHXVaZsr3pf66A48miqcBXCDJozganhEJgz": "ORE",
    "So11111111111111111111111111111111111111112": "WSOL"
}

results_txt = []          # for txt file
enhanced_for_json = []    # structured data with value_sol

print("Showing first 5 transactions:\n")
blocks_json_all=[]
for i, tx in enumerate(all_txs, 1):
    sig = tx.get("signature", "—")
    by = PCASH_ADDRESSES.get(tx.get("feePayer", "—"), tx.get("feePayer", "—"))
    typ = tx.get("type", "unknown")
    desc = tx.get("description", "—")[:80]
    time_str = tx.get("timestamp", "—")
    total_sol = 0.0


    # ───── Total Value SOL ─────
    # ───── Total Value SOL ─────
    # Replace your current value_sol calculation with this

    fee_payer = tx.get("feePayer", "?")
    largest_abs_lamports = 0

    # for acc in tx.get("accountData", []):
    #     addr = acc.get("account", "?")
    #     change_lam = acc.get("nativeBalanceChange", 0)
    #     abs_change = abs(change_lam)

    #     # Skip irrelevant accounts
    #     if (addr == fee_payer or
    #         addr.startswith("111111") or           # system program
    #         "ComputeBudget" in addr or
    #         addr == PROGRAM):
    #         continue

    #     if abs_change > largest_abs_lamports:
    #         largest_abs_lamports = abs_change

    # value_sol = largest_abs_lamports / 1_000_000_000
    # value_sol_line = f"{value_sol:.5f} SOL (largest balance change in tx)"
    if PROGRAM == "AF8VuwCncKd5ZBnLYYnMjqh4vLch8mjqE75sFe5ZjRFW":
        value_sol,value_sol_line = get_total_value_sol_withdraw(tx,fee_payer)
    ########################

    fee_sol = tx.get("fee", 0) / 1_000_000_000
    transfers = tx.get("nativeTransfers", [])

    sol_transfer_lines = []
    for t in transfers:
        amt_sol = t.get("amount", 0) / 1_000_000_000
        total_sol += amt_sol
        fr = t.get("fromUserAccount", "?")
        fr = PCASH_ADDRESSES.get(fr, fr)
        to = t.get("toUserAccount", "?")
        to = PCASH_ADDRESSES.get(to, to)
        sol_transfer_lines.append(f"{amt_sol:.6f} SOL ({fr} → {to})")

    # # total_sol += fee_sol
    # value_sol_line = f"{total_sol:.6f}"#" SOL (incl. fee {fee_sol:.8f})"

    # # Last SOL transfer
    sol_lines = []
    if transfers:
        last = transfers[-1]
        amt = last.get("amount", 0) / 1e9
        fr = last.get("fromUserAccount", "?")
        fr = PCASH_ADDRESSES.get(fr, fr)
        to = last.get("toUserAccount", "?")
        to = PCASH_ADDRESSES.get(to, to)
        sol_lines.append(f"Last: {amt:.6f} SOL ({fr} → {to})")

    # Tokens
    token_lines = []
    for t in tx.get("tokenTransfers", []):
        amt = t.get("tokenAmount", "0")
        mint = t.get("mint", "?")
        sym = TOKEN_MINTS.get(mint, t.get("symbol", "") or "?")
        mint = "" if sym != "?" else mint
        fr = PCASH_ADDRESSES.get(t.get("fromUserAccount", "?"), fr)
        to = PCASH_ADDRESSES.get(t.get("toUserAccount", "?"), to)
        token_lines.append(f"{amt} {sym} ({mint}) ({fr} → {to})")

    time_str_date = datetime.fromtimestamp(time_str, tz=pytz.UTC).astimezone(pytz.timezone("America/New_York")).strftime("%Y-%m-%d %H:%M:%S %Z")


    block_json = {
    	'i':i,
    	'tx':sig,
    	'to':to,
    	'by':by,
    	'desc':desc,
    	'value_sol':value_sol,
    	"time":time_str,
        'time_str_date':time_str_date
    }
    blocks_json_all.append(block_json)
    # Formatted block for txt & console
    block = [
        f"{i:3d} | tx: {sig}",
        f" By: {by}",
        f" Type: {typ}",
        f" Desc: {desc}",
        f" Value SOL: {value_sol_line}",
    ]

    if sol_transfer_lines:
        block.append(" SOL transfers:")
        block.extend([f"   {line}" for line in sol_transfer_lines])

    if sol_lines:
        block.extend(sol_lines)

    if token_lines:
        block.append(" Tokens: " + " | ".join(token_lines))

    block.extend([
        f" Time: {time_str}",
        "-" * 90,
        desc,
        ""
    ])

    # Print only first 5
    if i <= 5:
        print("\n".join(block))

    # Collect ALL for txt
    results_txt.extend(block)

    # Structured data for JSON (includes value_sol)
    enhanced_for_json.append({
        "index": i,
        "signature": sig,
        "fee_payer": by,
        "type": typ,
        "description": desc,
        "timestamp": time_str,
        "value_sol": {
            "total": round(total_sol, 8),
            "fee": round(fee_sol, 8),
            "transfers_count": len(transfers),
            "transfers": sol_transfer_lines
        },
        "last_sol_transfer": sol_lines[0] if sol_lines else None,
        "token_transfers": token_lines,
    })

# ──────────────────────────────────────────────
# Save TXT (formatted text – all txs)
with open("privacy_cash_txs.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(results_txt) + "\n\n")

# Save enhanced JSON Lines (with value_sol for every tx)
with open("privacy_cash_summary.jsonl", "w", encoding="utf-8") as f:
    for entry in enhanced_for_json:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

# Optional: raw original txs (without value_sol)
with open("privacy_cash_raw.jsonl", "w", encoding="utf-8") as f:
    for tx in all_txs:
        f.write(json.dumps(tx, ensure_ascii=False) + "\n")

with open('blocks_json_all.json','w') as f:
	f.write(json.dumps(blocks_json_all,ensure_ascii=False,indent =1))

print(f"\nSaved:")
print(f"  • Formatted text (all txs, incl. Value SOL) → privacy_cash_txs.txt")
print(f"  • Enhanced JSON (with value_sol) → privacy_cash_summary.jsonl")
print(f"  • Raw Helius txs → privacy_cash_raw.jsonl")