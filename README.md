# Chess Analytics

An end-to-end data pipeline that fetches, cleans and analyses chess games from Chess.com, with a Tableau dashboard for visualisation.

## Overview

This project fetches my complete game history from the Chess.com API, though can fetch yours should you wish.  It also runs Stockfish engine analysis on recent games to classify moves and detect blunders. It outputs structured CSVs that feed a two-dashboard Tableau workbook.

## Features

- Fetches full game history from Chess.com API with local caching
- Cleans and parses PGN data to extract useful information for analysis and calculation
- Runs Stockfish analysis to classify moves as Good, Inaccuracy, Mistake, Blunder or Missed Win
- Detects blunders by comparing played move eval against best move eval using win percentage loss
- Outputs structured CSVs for Tableau
- Two Tableau dashboards:
  - **Overall** — ELO over time, top openings, top opponents, win rate
  - **Recent Analysis** — move classification, worst blunders, blunder rate, best move %, recent games

## Tech Stack

- Python 3.13
- pandas, python-chess, requests, tqdm
- Stockfish (local engine, accessed via `chess.engine`)
- Tableau Public

## Project Structure
chess/
├── script.py                   # Entry point
├── load_data.py                # Chess.com API fetching and caching
├── clean_data.py               # PGN parsing and data cleaning
├── analyse.py                  # Stockfish analysis and output generation
├── README.md
├── .gitignore
├── Dashboard Images/
│   ├── Overall - All Games.png
│   └── Recent Analysis - Last 20 Games.png
└── data/                       # Not tracked
    ├── raw/                    # Raw API data
    ├── clean/                  # Cleaned data
    └── output_files/           # Analysis outputs

## Setup

1. Install dependencies:
```bash
pip install pandas requests python-chess tqdm
```

2. Download Stockfish from https://stockfishchess.org/download/ and update the path in `script.py`:
```python
stockfish_path = "/path/to/stockfish"
```

3. Run:
```bash
python3 script.py <chess.com username>
```

## Output Files

| File | Description |
|------|-------------|
| `analyse_games.csv` | Move-by-move analysis with classifications and eval scores |
| `worst_blunders.csv` | Top 20 worst blunders with chess.com links |
| `recent_games.csv` | Last 20 games with blunder counts and avg win % loss |
| `elo_summary.csv` | ELO history by date and time class |
| `games_played.csv` | Win/draw/loss summary |
| `most_common_openings.csv` | Top openings by games played and win % |
| `top_five_opponents.csv` | Most frequent opponents |

## Key Insights

Analysis based on 23,000+ games played between 2019 and 2026:

- Blitz ELO has climbed steadily from ~1,000 in 2019 to ~1,309 in 2026, reflecting consistent improvement over seven years
- 3.23% blunder rate and 1.15 blunders per game is reasonable for the 1,200–1,400 ELO range
- Best move rate of 34.92% — the engine's top choice is found roughly 1 in 3 moves, consistent with intermediate level play
- Center Game is the strongest opening at 53.44% win rate, it is underplayed relative to its performance
- Almost exclusively a blitz player — 19,450 blitz games vs 3,296 bullet and 279 rapid — which explains why blitz ELO is the most developed and reliable rating

## Dashboard

View the live dashboard on Tableau Public: [Chess Analytics Dashboard](https://public.tableau.com/app/profile/esey.e/viz/ChessAnalytics_17839625627840/RecentAnalysis-Last20Games#1)

### Overall — All Games
![Overall Dashboard](Dashboard%20Images/Overall%20-%20All%20Games.png)

### Recent Analysis — Last 20 Games
![Analysis Dashboard](Dashboard%20Images/Recent%20Analysis%20-%20Last%2020%20Games.png)
## Author

Esey Ermiyas — [eseyermiyas.github.io](https://eseyermiyas.github.io)