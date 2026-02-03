pip3 install -r requirements.txt

create .env file with credentials:
HELIUS_API_KEY

TG_BOT_TOKEN (get using botfather)


**Then setup cron jobs:**

1. helius.py -> cron job (parses privacy cash contracts (programs) and puts them into file blocks_json_all.json )
2. After this:
function blocks_json_estimate_start from blocks_json_estimate.py -> cron job

Analyzes file with transactions and gives the most common amounts + time and dumps into file: grouped_blocks.json



**To run tg bot:**
python smart_withdraw_bot.py  


TG bot get grouped_blocks.json file and gives it to user

