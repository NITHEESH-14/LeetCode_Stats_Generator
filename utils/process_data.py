import pandas as pd

def create_leaderboard(user_stats, output_dir="reports"):
    df = pd.DataFrame(user_stats)
    # df = df.sort_values(by='All', ascending=False) # Removed to preserve input order as per user request
    import os
    os.makedirs(output_dir, exist_ok=True)
    df.to_csv(os.path.join(output_dir, 'leaderboard.csv'), index=False)
    return df
