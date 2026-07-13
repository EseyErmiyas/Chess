import pandas as pd
import re
import os

def _extract_columns(df):
        df = df.dropna(subset=['pgn']).copy()
        df = df[['url','time_class', 'pgn']]
        df["game_id"] = df["url"].str.split("/").str[-1]
        df["moves"] = df["pgn"].str.split("\n\n").str[-1]
        return df

def _extract_pgn_tags(df):
        tags = df["pgn"].str.findall(r'\[(\w+)\s+"([^"]*)"\]')
        tags_df = tags.apply(dict).apply(pd.Series)
        tags_df = tags_df.drop(columns=[
               'Event', 'Site', 'Round', 'CurrentPosition', 'Timezone', 'ECO', 'UTCDate', 'UTCTime', 'StartTime', 'EndDate', 'Tournament', 'Variant', 'SetUp'
               ], errors='ignore')
        return tags_df

def _add_player_columns(tags_df, username):
        tags_df["result"] = tags_df["Termination"].apply(
                lambda x: "Won" if username.lower() in str(x).lower() and "won" in str(x).lower()
                else "Draw" if "drawn" in str(x).lower()
                else "Lost"
                )
        
        tags_df["method"] = tags_df["Termination"].str.extract(
                r"(?:won|drawn|lost)\s+(?:by|on|-)\s+(.*)", flags=re.IGNORECASE
                )
        
        tags_df["opponent"] = tags_df.apply(
                lambda row: row["Black"] if row["White"].lower() == username.lower() else row["White"],
                axis=1
                )
        tags_df["my_elo"] = tags_df.apply(
                lambda row: row["BlackElo"] if row["Black"].lower() == username.lower() else row["WhiteElo"],
                axis=1
                )
        
        tags_df['my_colour'] = tags_df.apply(
                lambda row: "White" if row["White"].lower() == username.lower() else "Black",
                axis=1
        )
        return tags_df

def _fix_dtypes(df):
        df = df.copy()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df["datetime"] = pd.to_datetime(df["Date"].astype(str) + " " + df["EndTime"].astype(str), errors="coerce")
        df["WhiteElo"] = pd.to_numeric(df["WhiteElo"], errors="coerce")
        df["BlackElo"] = pd.to_numeric(df["BlackElo"], errors="coerce")
        df["TimeControl"] = df["TimeControl"].astype(str)
        df["my_elo"] = pd.to_numeric(df["my_elo"], errors="coerce")
        df = df[~df["TimeControl"].str.contains("/", na=False)]
        df["year"] = df["Date"].dt.year
        df["month"] = df["Date"].dt.month
        df["day"] = df["Date"].dt.day
        return df

def _add_time_columns(df):
        split_cols = df["TimeControl"].str.split("+", expand=True)
        df["base_time"] = pd.to_numeric(split_cols[0], errors="coerce")
        df["increment"] = pd.to_numeric(split_cols[1], errors="coerce").fillna(0)
        return df

def _add_opening_column(df):
        df["Opening"] = df["ECOUrl"].str.split("/").str[-1].str.replace("-", " ")
        return df

def clean_data(df, username):
        os.makedirs("data/clean", exist_ok=True)
        df = _extract_columns(df)
        tags_df = _extract_pgn_tags(df)
        tags_df = _add_player_columns(tags_df, username)
        df = df.join(tags_df)
        df = _fix_dtypes(df)
        df = _add_time_columns(df)
        df = _add_opening_column(df)
        df.to_csv(f"data/clean/{username}_chess_games_clean.csv", index=False)

        return df




