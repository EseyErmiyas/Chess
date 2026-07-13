import pandas as pd
import sys
from load_data import load_data 
from clean_data import clean_data
from analyse import analyse_games


def main():

    # Ask for a username
    if len(sys.argv) < 2:
        print("Please provide a username: python3 script.py <username>")
        return
    username = sys.argv[1] 

    # Load the data.
    df = load_data(username)
    if df.empty:
        print("No data loaded, exiting")
        return 
    
    # Clean the data
    df = clean_data(df, username)

    # Analyse the data
    stockfish_path = "/Users/eseyermiyas/Downloads/stockfish/stockfish-macos-m1-apple-silicon"
    analyse_games(df, stockfish_path)

if __name__ == "__main__":
    main()