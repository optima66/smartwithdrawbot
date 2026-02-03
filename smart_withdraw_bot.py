import json
import asyncio
from datetime import datetime, timezone, timedelta
from collections import defaultdict, Counter
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message

# ──────────────────────────────────────────────
from dotenv import dotenv_values

config = dotenv_values(".env")   # returns dict with ALL variables


BOT_TOKEN = config["TG_BOT_TOKEN"] 
JSON_FILE = "blocks_json_all.json"  # change path if needed

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ──────────────────────────────────────────────
@dp.message(Command("start"))
async def cmd_start(message: Message):
    loading_msg = await message.answer("⏳ Analyzing recent Privacy Cash transactions...")

    try:
        result = await get_grouped_estimation()
        text = format_estimation(result)
        await loading_msg.edit_text(text)  # ← no parse_mode = plain text
    except FileNotFoundError:
        await loading_msg.edit_text("❌ File not found: blocks_json_all.json")
    except Exception as e:
        await loading_msg.edit_text(f"⚠️ Error: {str(e)}")

# ──────────────────────────────────────────────
@dp.message(Command("about"))
async def cmd_about(message: Message):
    text = (
        "🌙 Privacy Cash Smart Withdrawal Bot\n\n"
        "Helps estimate best withdrawal times and typical amounts based on recent on-chain data.\n\n"
        "Features:\n"
        "• Shows most frequent SOL amounts\n"
        "• Highlights popular hour ranges (EST)\n"
        "• Filters out tiny/no-value txs\n\n"
        "Commands:\n"
        "/start — run fresh analysis\n"
        "/about — this message\n\n"
        "Made for privacy & efficiency 🕵️‍♂️"
    )
    await message.answer(text)  # plain text

# ──────────────────────────────────────────────
async def get_grouped_estimation():
    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Filter out near-zero values
    filtered = [b for b in data if b.get('value_sol', 0) > 0.0001]

    grouped_by_sol = defaultdict(lambda: {'txs': 0, 'hours': defaultdict(int)})
    overall_hours = Counter()

    for block in filtered:
        sol = block.get('value_sol', 0)
        ts = block.get('time')

        if ts is None or sol <= 0:
            continue

        # Timestamp → EST hour range
        utc_dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        est_dt = utc_dt.astimezone(timezone(timedelta(hours=-5)))  # EST
        hour = est_dt.hour
        hour_range = f"{hour:02d} - {hour+1:02d}"  # ← no dash

        sol_key = round(float(sol), 3)

        grouped_by_sol[sol_key]['txs'] += 1
        grouped_by_sol[sol_key]['hours'][hour_range] += 1

        overall_hours[hour_range] += 1

    # Build result
    result = {
        "grouped_by_total_sol": [],
        "overall_by_hour": dict(sorted(overall_hours.items(), key=lambda x: x[1], reverse=True))
    }

    for sol, info in sorted(grouped_by_sol.items(), key=lambda x: x[0]):
        result["grouped_by_total_sol"].append({
            "sol": sol,
            "txs": info['txs'],
            "hours": dict(sorted(info['hours'].items(), key=lambda x: x[1], reverse=True))
        })

    return result

# ──────────────────────────────────────────────
def format_estimation(result):
    lines = []

    lines.append("🌙 Privacy Cash Withdrawal Estimation for last 24 hours")
    lines.append("Recent on-chain data • EST timezone\n")

    # Top 10 amounts
    lines.append("💰 Top 10 Most Common Amounts")
    top_sol = sorted(result["grouped_by_total_sol"], key=lambda x: x["txs"], reverse=True)[:10]

    if not top_sol:
        lines.append("No meaningful amounts found yet.")
    else:
        for item in top_sol:
            sol_str = f"{item['sol']:.3f}" if item['sol'] % 1 != 0 else f"{int(item['sol'])}"
            lines.append(f"→ {sol_str} SOL — {item['txs']} txs")
            
            if item['hours']:
                top_hours = list(item['hours'].items())[:4]
                hours_str = ", ".join([f"{h} ({c} txs)" for h, c in top_hours])
                lines.append(f"   ⏰ Popular hours: {hours_str}")
            lines.append("")

    # Busiest hours
    lines.append("⏰ Busiest Hour Ranges (EST)")
    hour_items = list(result["overall_by_hour"].items())[:10]

    for h, count in hour_items:
        emoji = "🔥" if count > 50 else "📈" if count > 30 else "📊" if count > 15 else "▫️"
        lines.append(f"{emoji} {h} — {count} txs")

    total_txs = sum(item["txs"] for item in result["grouped_by_total_sol"])
    lines.append(f"\n📊 Total analyzed transactions: {total_txs}")

    lines.append("\nData refreshed several times a day • /start to update")
    lines.append("Stay private 🕵️‍♂️")

    return "\n".join(lines)

# ──────────────────────────────────────────────
async def main():
    print("Bot started...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())