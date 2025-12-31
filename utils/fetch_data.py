import requests
import json
import time
from datetime import datetime

def get_user_stats(username):
    url = "https://leetcode.com/graphql"
    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        username
        profile {
          ranking
        }
        submitStatsGlobal {
          acSubmissionNum {
            difficulty
            count
          }
        }
        submissionCalendar
      }
      userContestRanking(username: $username) {
        attendedContestsCount
        rating
        globalRanking
      }
      recentAcSubmissionList(username: $username, limit: 50) {
        title
        titleSlug
        timestamp
        statusDisplay
        lang
      }
    }
    """
    try:
        response = requests.post(url, json={"query": query, "variables": {"username": username}})
        data = response.json()

        if "errors" in data or "data" not in data or not data["data"]["matchedUser"]:
            print(f"User {username} not found!")
            return None

        user_data = data["data"]["matchedUser"]
        contest_data = data["data"].get("userContestRanking") or {}
        # recent_submissions = data["data"].get("recentAcSubmissionList", []) 
        # Note: recent submissions do not have difficulty, so we can't calculate breakdown accurately without N+1 queries.
        # We will keep the field for potential future use (e.g. tracking specific problem titles).
        
        # 1. Basic Stats
        stats_list = user_data["submitStatsGlobal"]["acSubmissionNum"]
        stats_dict = {item["difficulty"]: item["count"] for item in stats_list}

        # 2. Advanced Stats
        ranking = user_data["profile"].get("ranking", 0)
        
        # Contest
        attended_contests = int(contest_data.get("attendedContestsCount", 0)) if contest_data else 0
        rating = int(contest_data.get("rating", 0)) if contest_data else 0

        # 3. Time-Based Stats (From Calendar for Totals)
        calendar_str = user_data.get("submissionCalendar", "{}")
        calendar = json.loads(calendar_str)
        
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
        yesterday_start = today_start - 86400
        last_week_start = today_start - (86400 * 7)
        
        today_count = 0
        yesterday_count = 0
        last_week_count = 0
        
        for timestamp_str, count in calendar.items():
            ts = int(timestamp_str)
            if ts >= today_start:
                today_count += count
            if ts >= yesterday_start and ts < today_start:
                yesterday_count += count
            if ts >= last_week_start:
                last_week_count += count

        # 4. Breakdown currently not possible efficiently via single query. 
        # Returning 0s to prevent UI errors.
        
        return {
            "Username": user_data["username"],
            "All": stats_dict.get("All", 0),
            "Easy": stats_dict.get("Easy", 0),
            "Medium": stats_dict.get("Medium", 0),
            "Hard": stats_dict.get("Hard", 0),
            "Ranking": ranking,
            "Contests": attended_contests,
            "Rating": rating,
            "Today": today_count,
            "Yesterday": yesterday_count,
            "LastWeek": last_week_count,
            # Placeholders
            "TodayEasy": 0, "TodayMedium": 0, "TodayHard": 0,
            "YesterdayEasy": 0, "YesterdayMedium": 0, "YesterdayHard": 0
        }

    except Exception as e:
        print(f"Error fetching {username}: {e}")
        return None

