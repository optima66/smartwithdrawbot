import json
from collections import defaultdict
from datetime import datetime, timezone, timedelta


def blocks_json_estimate_start():
    # 1. Read your file
    FILE_PATH = "blocks_json_all.json"

    with open(FILE_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print(f"Loaded {len(data)} transactions")

    # Prepare grouping structures
    grouped_by_sol = defaultdict(lambda: {'txs': 0, 'hours': defaultdict(int)})
    overall_hours = defaultdict(int)
    filtered_data = [block for block in data if block.get('value_sol', 0) > 0.0001]
    for block in filtered_data:
        sol = block.get('value_sol', 0)
        ts = block.get('time', None)
        
        if ts is None:
            continue
        
        # Convert timestamp → EST datetime
        utc_dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        est_dt = utc_dt.astimezone(timezone(timedelta(hours=-5)))  # EST (no DST logic here)
        
        hour_start = est_dt.hour           # 0..23
        hour_range = f"{hour_start:02d}-{hour_start+1:02d}"
        
        # Round sol to 2 decimal places for grouping
        sol_key = round(float(sol), 2)
        
        # Update groups
        grouped_by_sol[sol_key]['txs'] += 1
        grouped_by_sol[sol_key]['hours'][hour_range] += 1
        
        overall_hours[hour_range] += 1

    # Build final result structure
    result = {
        "grouped_by_total_sol": [],
        "overall_by_hour": dict(sorted(overall_hours.items()))
    }

    for sol, info in sorted(grouped_by_sol.items()):
        hours_dict = dict(sorted(info['hours'].items()))
        result["grouped_by_total_sol"].append({
            "sol": sol,
            "txs": info['txs'],
            "hours": hours_dict
        })

    # Print pretty result
    print(json.dumps(result, indent=2))

    # Optional: save to new file
    with open("grouped_blocks.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("Saved to grouped_blocks.json")

if __name__ == "__main__":
    blocks_json_estimate_start()