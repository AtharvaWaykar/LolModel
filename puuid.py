import requests
import time
import pandas as pd

API_KEY = "RGAPI-b6757913-4234-4320-96b8-d647cd63b729"
PLATFORM = "na1"
HEADERS = {"X-Riot-Token": API_KEY}

def handle_rate_limit(response):
    if response.status_code == 429:
        retry_after = int(response.headers.get("Retry-After", 5))
        print(f"Rate limit hit! Waiting {retry_after}s...")
        time.sleep(retry_after)
        return True
    return False


# --- Pull entries from division-based tiers (Emerald & Diamond) ---
def get_ranked_entries(tier, division, pages):
    all_entries = []
    for page in range(1, pages + 1):
        url = f"https://{PLATFORM}.api.riotgames.com/lol/league/v4/entries/RANKED_SOLO_5x5/{tier}/{division}?page={page}"
        while True:
            res = requests.get(url, headers=HEADERS)
            if handle_rate_limit(res):
                continue
            if res.status_code != 200:
                print(f"Error {res.status_code} on {url}")
                return all_entries
            data = res.json()
            if not data:
                break
            for player in data:
                all_entries.append({
                    "puuid": player["puuid"]
                })
            print(f"Pulled {len(data)} from {tier} {division} page {page}")
            break
        
    return all_entries


# --- Pull entries from high-elo endpoints (Master / Grandmaster / Challenger) ---
def get_high_elo_entries(endpoint_name):
    url = f"https://{PLATFORM}.api.riotgames.com/lol/league/v4/{endpoint_name}/by-queue/RANKED_SOLO_5x5"
    while True:
        res = requests.get(url, headers=HEADERS)
        if handle_rate_limit(res):
            continue
        if res.status_code != 200:
            print(f"Error {res.status_code} on {url}")
            return []
        data = res.json()
        entries = [{

            "puuid": p["puuid"]
        } for p in data["entries"]]
        print(f"Pulled {len(entries)} from {endpoint_name.upper()}")
        return entries


# --- Main Execution ---
all_players = []

# Emerald & Diamond
for tier in ["EMERALD", "DIAMOND"]:
    for div in ["I", "II", "III", "IV"]:
        all_players += get_ranked_entries(tier, div, pages=1)

# Master, Grandmaster, Challenger
for endpoint in ["masterleagues", "grandmasterleagues", "challengerleagues"]:
    all_players += get_high_elo_entries(endpoint)

# --- Save results ---
df = pd.DataFrame(all_players)
df.to_csv("ranked_players.csv", index=False)

print(f"✅ Total players collected: {len(all_players)}")
print("Saved to ranked_players.csv")
