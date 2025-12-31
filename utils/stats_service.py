from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from utils.fetch_data import get_user_stats
from utils.process_data import create_leaderboard

@lru_cache(maxsize=100)
def get_user_stats_cached(username):
    """Fetch user stats with caching"""
    return get_user_stats(username)

def fetch_all_users_parallel(usernames, max_workers=50):
    """
    Fetches stats for a list of usernames in parallel.
    Returns a list of valid user data dictionaries.
    """
    def fetch_user(user):
        stats = get_user_stats_cached(user)
        if stats:
            stats["Username"] = user
            return stats
        return None

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(fetch_user, usernames))
    
    return [r for r in results if r]

def generate_leaderboard_df(all_users_data, output_dir="reports"):
    """
    Generates a DataFrame leaderboard from the user data.
    """
    if not all_users_data:
        return None
    
    # create_leaderboard returns a dict or dataframe? 
    # Checking previous view_file: it returns a dataframe.
    return create_leaderboard(all_users_data, output_dir)
