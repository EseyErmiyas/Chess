import requests
import pandas as pd
import os
import time

def load_data(username):
    # Create folders if they don't exist and check if the file already exists.
    os.makedirs("data/raw", exist_ok=True)
    csv_path = f"data/raw/{username}_chess_games.csv"

    if os.path.exists(csv_path):
        while True:
            response = input("Cached raw CSV file found. Use it? (y/n): ").strip().lower()
            if response == 'n':
                print("Re-downloading")
                break
            elif response == 'y':
                print("Loading existing file.")
                return pd.read_csv(csv_path)
            else:
                print("Invalid input, please enter y or n.")
    
    headers = {
        "User-Agent": "headie1"
    }

    
    # Fetch archive urls
    archives = _get_archives(username, headers)
    if not archives:
        return pd.DataFrame()


    # Fetch games from each monthly archive.
    games = []

    for archive_url in archives:
        try:
            r = requests.get(archive_url, headers=headers, timeout=20)
            if r.status_code == 200:
                games.extend(r.json().get('games',[]))
            else:
                print(f'Error {r.status_code} for {archive_url}')

        except Exception as e:
            print(f"Request failed for {archive_url}: {e}")
        time.sleep(0.5)

    if not games:
        print("no games to save.")
        return pd.DataFrame()

    df = pd.DataFrame(games)

    df.to_csv(csv_path, index=False)
    print(f"Saved {len(df)} games to {csv_path}")

    return df


def _get_archives(username, headers):
    url = f"https://api.chess.com/pub/player/{username}/games/archives"
    status_messages = {
        404: "Username doesnt exist.",
        429: "Rate limited.",
        403: "blocked, check headers",
    }

    try: 
        response = requests.get(url, headers=headers, timeout=20)
        if response.status_code == 200:
            return response.json().get("archives", [])
        msg = status_messages.get(response.status_code, "Unexpected error.")
        print(f"Error {response.status_code}: {msg}")

    except Exception as e:
        print(f"Request failed: {e}")
    
    return []

