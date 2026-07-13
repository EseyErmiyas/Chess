import pandas as pd
import os
import chess
import chess.pgn
import io
from tqdm import tqdm
import math

def cp_to_win_pct(cp):
    cp = max(min(cp, 1000), -1000)
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)

def to_cp(ev):
    if ev["type"] == "mate":
        return 10000 if ev["value"] > 0 else -10000
    return ev["value"]

def classify_move(win_pct_loss, win_pct_best):
    if win_pct_best >= 70 and win_pct_loss >= 20:
        return "Missed win"
    elif win_pct_loss >= 20:
        return "Blunder"
    elif win_pct_loss >= 10:
        return "Mistake"
    elif win_pct_loss >= 2:
        return "Inaccuracy"
    else:
        return "Good"

def analyse_games_and_blunders(df, stockfish_path, depth=16, blunder_threshold=20):
    rows = []

    with chess.engine.SimpleEngine.popen_uci(stockfish_path) as engine:
        for _, game_row in tqdm(df.iterrows(), total=len(df), desc="Analysing games"):
            game = chess.pgn.read_game(io.StringIO(game_row["pgn"]))
            if game is None:
                continue
            board = game.board()
            ply = 0

            for move in game.mainline_moves():
                san = board.san(move)
                colour = "White" if board.turn == chess.WHITE else "Black"

                info = engine.analyse(board, chess.engine.Limit(depth=depth))
                best_move = info["pv"][0].uci() if info.get("pv") else None
                best_score = info["score"].pov(board.turn).score(mate_score=10000)

                board.push(move)
                ply += 1

                piece_count = len(board.piece_map())
                if ply <= 30:
                    stage = "Opening"
                elif piece_count <= 10:
                    stage = "Endgame"
                else:
                    stage = "Middlegame"
                

                info_after = engine.analyse(board, chess.engine.Limit(depth=depth))
                actual_score = info_after["score"].pov(not board.turn).score(mate_score=10000)

                best_wp = cp_to_win_pct(best_score) if best_score is not None else None
                actual_wp = cp_to_win_pct(actual_score) if actual_score is not None else None
                wp_loss = (best_wp - actual_wp) if (best_wp is not None and actual_wp is not None) else 0

                loss = (best_score - actual_score) if (best_score is not None and actual_score is not None) else 0
                played_best = move.uci() == best_move
                is_blunder = wp_loss >= blunder_threshold and not played_best

                rows.append({
                    "game_id": game_row["game_id"],
                    "Date": game_row["Date"],
                    "time_class": game_row["time_class"],
                    "Opening": game_row["Opening"],
                    "result": game_row["result"],
                    "move": san,
                    "ply": ply,
                    "move_number": (ply + 1) // 2,
                    "colour": colour,
                    "my_colour": game_row["my_colour"],
                    "fen": board.fen(),
                    "stage": stage,
                    "best_move": best_move,
                    "played_best": played_best,
                    "eval_before": best_score,
                    "eval_after": actual_score,
                    "win_pct_before": best_wp,
                    "win_pct_after": actual_wp,
                    "win_pct_loss": round(wp_loss, 2),
                    "move_classification": classify_move(wp_loss, best_wp),
                    "is_blunder": is_blunder,
                    "game_url": f"https://www.chess.com/game/live/{game_row['game_id']}?move={ply}",
                    "analysis_url": f"https://www.chess.com/analysis/game/live/{game_row['game_id']}?tab=analysis&move={ply}"
                })

    print(f"Total rows collected: {len(rows)}")
    return pd.DataFrame(rows)

def games_played_df(df):
    games_played = pd.DataFrame([{
        "games_played": len(df),
        "won": (df["result"] == "Won").sum(),
        "drawn": (df["result"] == "Draw").sum(),
        "lost": (df["result"] == "Lost").sum(),
    }])
    return games_played

def top_five_opponents_df(df):
    top_five_opponents = df.groupby("opponent").agg(
            games_played=("game_id", "count"),
            won=("result", lambda x: (x == "Won").sum()),
            drawn=("result", lambda x: (x == "Draw").sum()),
            lost=("result", lambda x: (x == "Lost").sum())
        ).sort_values("games_played", ascending=False).head(10).reset_index()
    return top_five_opponents

def elo_summary_df(df):
    return df[['Date', 'time_class', 'my_elo']]

def most_common_openings_df(df):
    most_common_openings = df.groupby("Opening").agg(
        games_played=("game_id", "count"),
        won=("result", lambda x: (x == "Won").sum()),
        drawn=("result", lambda x: (x == "Draw").sum()),
        lost=("result", lambda x: (x == "Lost").sum())
    ).sort_values("games_played", ascending=False).head(10).reset_index()
    return most_common_openings

def worst_blunders_df(analyse_df):
    return (analyse_df[(analyse_df["is_blunder"] == True) & (analyse_df["colour"] == analyse_df["my_colour"])]
            .sort_values("win_pct_loss", ascending=False)
            .head(20)[["game_id", "Date", "Opening", "move", "win_pct_loss", "stage", "game_url", "analysis_url"]]
            .reset_index(drop=True))

def recent_games_df(df, analyse_df):
    df["game_id"] = df["game_id"].astype(str)
    analyse_df["game_id"] = analyse_df["game_id"].astype(str)

    blunders_per_game = (
        analyse_df[(analyse_df["is_blunder"] == True) & (analyse_df["colour"] == analyse_df["my_colour"])]
        .groupby("game_id")
        .size()
        .reset_index(name="blunders")
    )

    avg_wp_loss_per_game = (
        analyse_df[analyse_df["colour"] == analyse_df["my_colour"]]
        .groupby("game_id")["win_pct_loss"]
        .mean()
        .reset_index(name="avg_win_pct_loss")
    )

    recent = (
        df.sort_values("datetime", ascending=False)
        .head(20)[["game_id", "datetime", "time_class", "Opening", "result", "opponent"]]
        .merge(blunders_per_game, on="game_id", how="left")
        .merge(avg_wp_loss_per_game, on="game_id", how="left")
    )

    recent["blunders"] = recent["blunders"].fillna(0).astype(int)
    recent["avg_win_pct_loss"] = recent["avg_win_pct_loss"].fillna(0).round(2)
    recent["game_url"] = "https://www.chess.com/game/live/" + recent["game_id"].astype(str)
    return recent

def analyse_games(df, stockfish_path):
    os.makedirs("data/output_files", exist_ok=True)

    outputs = {
        "data/output_files/analyse_games.csv": lambda: analyse_games_and_blunders(df.sort_values("Date", ascending=False).head(20), stockfish_path),
        "data/output_files/elo_summary.csv": lambda: elo_summary_df(df),
        "data/output_files/games_played.csv": lambda: games_played_df(df),
        "data/output_files/most_common_openings.csv": lambda: most_common_openings_df(df),
        "data/output_files/top_five_opponents.csv": lambda: top_five_opponents_df(df),
        "data/output_files/worst_blunders.csv": lambda: worst_blunders_df(pd.read_csv("data/output_files/analyse_games.csv")),
        "data/output_files/recent_games.csv": lambda: recent_games_df(df, pd.read_csv("data/output_files/analyse_games.csv")),
    }

    for path, func in outputs.items():  
        if os.path.exists(path):
            while True:
                response = input(f"{path} found. Use cached file? (y/n): ").strip().lower()
                if response == "y":
                    print("Using cached file.")
                    break
                elif response == "n":
                    print("Regenerating...")
                    func().to_csv(path, index=False)
                    break
                else:
                    print("Invalid input, please enter y or n.")
        else:
            func().to_csv(path, index=False)

    return df