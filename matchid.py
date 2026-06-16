import requests
import time
import pandas as pd

API_KEY = "RGAPI-b6757913-4234-4320-96b8-d647cd63b729"
REGION = "americas"  # For NA, LAN, LAS, BR; use "europe" for EU, "asia" for KR/JP
HEADERS = {"X-Riot-Token": API_KEY}

# === Utility: Handle rate limits ===
def handle_rate_limit(response):
    if response.status_code == 429:
        retry_after = int(response.headers.get("Retry-After", 5))
        print(f"Rate limit hit. Waiting {retry_after} seconds...")
        time.sleep(retry_after)
        return True
    return False

# === Step 1: Load player PUUIDs ===
puuids = pd.read_csv("ranked_players.csv")["puuid"].dropna().unique().tolist()
print(f"Loaded {len(puuids)} PUUIDs.")

# === Step 2: Pull recent match IDs for each player ===
def get_recent_matches(puuid, count=100):
    """Fetch recent ranked solo matches for one player."""
    url = f"https://{REGION}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"
    params = {"queue": 420, "count": count}  # queue=420 = ranked solo
    while True:
        res = requests.get(url, headers=HEADERS, params=params)
        if handle_rate_limit(res):
            continue
        if res.status_code == 200:
            return res.json()
        else:
            print(f"Error {res.status_code} for {puuid}")
            return []

# === Step 3: Loop through all PUUIDs ===
unique_match_ids = set()
total_pulled = 0

for i, puuid in enumerate(puuids, 1):
    matches = get_recent_matches(puuid)
    before = len(unique_match_ids)
    unique_match_ids.update(matches)
    added = len(unique_match_ids) - before
    total_pulled += added

    print(f"[{i}/{len(puuids)}] Added {added} new matches (Total unique: {len(unique_match_ids)})")
    
    # --- Save progress every 100 PUUIDs ---
    if i % 100 == 0:
        df = pd.DataFrame(list(unique_match_ids), columns=["MatchId"])
        df.to_csv("match_ids.csv", index=False)
        print(f"💾 Saved progress after {i} PUUIDs ({len(unique_match_ids)} unique matches)")

# --- Step 4: Final save ---
df = pd.DataFrame(list(unique_match_ids), columns=["MatchId"])
df.to_csv("match_ids.csv", index=False)

print(f"\n✅ Done! Collected {len(unique_match_ids)} unique match IDs from {len(puuids)} players.")
print("Saved to match_ids.csv")
