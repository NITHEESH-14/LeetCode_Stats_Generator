from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify, g
import os
import sys
import json
import threading
import webview
from dotenv import load_dotenv

# Helpers
from utils.stats_service import fetch_all_users_parallel, generate_leaderboard_df
from utils.email_report import send_email

# Load system env (still useful for development)
load_dotenv()

# --------------------------
# App Setup & Path Logic
# --------------------------
if getattr(sys, 'frozen', False):
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    static_folder = os.path.join(sys._MEIPASS, 'static')
    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
else:
    app = Flask(__name__)
    
app.secret_key = os.getenv("FLASK_SECRET_KEY", "fallback_secret_key_prod")

# Constants
PREFS_FILE = "leetcode_stats_store.json"
APPDATA_DIR = os.path.join(os.getenv('APPDATA'), 'LeetCodeStatsGenerator')

# Ensure APPDATA dir exists
os.makedirs(APPDATA_DIR, exist_ok=True)
PREFS_PATH = os.path.join(APPDATA_DIR, PREFS_FILE)

def get_data_dir():
    if os.path.exists(PREFS_PATH):
        try:
            with open(PREFS_PATH, 'r') as f:
                data = json.load(f)
                return data.get('data_dir')
        except:
            return None
    return None

def save_data_dir(path):
    with open(PREFS_PATH, 'w') as f:
        json.dump({'data_dir': path}, f)

# --------------------------
# Routes
# --------------------------

@app.route("/", methods=["GET", "POST"])
def dashboard():
    data_dir = get_data_dir()
    
    # Redirect to Setup if no data directory is configured
    if not data_dir or not os.path.exists(data_dir):
        return redirect(url_for('setup'))
        
    # Paths based on configured directory
    usernames_folder = os.path.join(data_dir, "usernames")
    reports_folder = os.path.join(data_dir, "reports")
    os.makedirs(usernames_folder, exist_ok=True)
    os.makedirs(reports_folder, exist_ok=True)
    
    config_file = os.path.join(usernames_folder, "config.json")
    
    # Load Usernames Helper
    def load_usernames():
        if os.path.exists(config_file):
            try:
                with open(config_file, "r") as f:
                    return json.load(f).get("usernames", [])
            except:
                return []
        return []

    usernames = load_usernames()
    leaderboard = None
    excel_path = None

    if request.method == "POST":
        input_usernames = request.form.get("usernames", "")
        
        # Deduplicate and clean
        raw_usernames = [u.strip() for u in input_usernames.splitlines() if u.strip()]
        seen = set()
        usernames = [x for x in raw_usernames if not (x in seen or seen.add(x))]
        
        if not usernames:
            flash("Please enter at least one username.", "danger")
            return render_template("dashboard.html", usernames=usernames, leaderboard=None, excel_path=None)

        # Save Config
        with open(config_file, "w") as f:
            json.dump({"usernames": usernames}, f)

        # Process Data
        all_users_data = fetch_all_users_parallel(usernames)

        if not all_users_data:
            flash("No valid data found for entered usernames.", "danger")
            return redirect(url_for("dashboard"))

        # Generate Leaderboard (Pass dynamic report folder)
        leaderboard_df = generate_leaderboard_df(all_users_data, output_dir=reports_folder)
        
        cols = ["Username", "All", "Easy", "Medium", "Hard", "Ranking", "Contests", "Rating", "Today", "Yesterday", "LastWeek", "TodayEasy", "TodayMedium", "TodayHard", "YesterdayEasy", "YesterdayMedium", "YesterdayHard"]
        leaderboard_df = leaderboard_df[cols]
        
        # Timestamped Excel Report
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        excel_filename = f"leaderboard_{timestamp}.xlsx"
        excel_full_path = os.path.join(reports_folder, excel_filename)
        
        leaderboard_df.to_excel(excel_full_path, index=False)
        
        # Update global cache for API export
        global CURRENT_LEADERBOARD_DF
        CURRENT_LEADERBOARD_DF = leaderboard_df
        
        excel_path = "exists" 
        leaderboard = leaderboard_df

    return render_template(
        "dashboard.html",
        usernames=usernames,
        leaderboard=leaderboard,
        excel_path=excel_path
    )

@app.route("/setup")
def setup():
    return render_template("setup.html")

@app.route("/api/save_path", methods=["POST"])
def save_path_api():
    data = request.json
    path = data.get('path')
    if path:
        save_data_dir(path)
        return jsonify({"status": "ok"})
    return jsonify({"status": "error"}), 400

@app.route("/download_excel")
def download_excel():
    data_dir = get_data_dir()
    if not data_dir:
        return redirect(url_for('setup'))
    
    reports_folder = os.path.join(data_dir, "reports")
    
    # Find latest Excel file
    try:
        files = [os.path.join(reports_folder, f) for f in os.listdir(reports_folder) if f.endswith('.xlsx')]
        if not files:
            flash("No report found.", "danger")
            return redirect(url_for("dashboard"))
            
        latest_file = max(files, key=os.path.getctime)
        return send_file(latest_file, as_attachment=True)
    except Exception as e:
        flash(f"Error downloading report: {e}", "danger")
        return redirect(url_for("dashboard"))

@app.route("/send_email", methods=["POST"])
def send_leaderboard_email():
    # Email logic needs SENDER/PASSWORD. 
    # If running standalone without .env, this might fail unless user puts .env in the Data Folder?
    # Or keep .env with the executable.
    
    # Current logic: os.getenv. So .env must be where the exe is.
    SENDER_EMAIL = os.getenv("SENDER_EMAIL")
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
    
    if not SENDER_EMAIL:
         flash("Email configuration missing (.env required next to exe).", "danger")
         return redirect(url_for("dashboard"))

    receiver_input = request.form.get("receiver_emails", "")
    receiver_emails = [r.strip() for r in receiver_input.split(",") if r.strip()]
    html_content = request.form.get("html_content", "")
    
    for receiver_email in receiver_emails:
        send_email(receiver_email, html_content, SENDER_EMAIL, SENDER_PASSWORD)
    
    flash("Emails sent!", "success")
    return redirect(url_for("dashboard"))


# --------------------------
# PyWebview API
# --------------------------
# Global storage for the latest dataframe (simple approach for single-user desktop app)
CURRENT_LEADERBOARD_DF = None

class AppApi:
    def select_folder(self):
        # Open folder selection dialog
        result = webview.windows[0].create_file_dialog(webview.FOLDER_DIALOG)
        if result and len(result) > 0:
            path = result[0]
            save_data_dir(path)
            return path
        return None
    
    def save_excel(self, filter_mode, show_rank, show_contest):
        try:
            global CURRENT_LEADERBOARD_DF
            if CURRENT_LEADERBOARD_DF is None or CURRENT_LEADERBOARD_DF.empty:
                return {"status": "error", "message": "No data available"}
            
            # Base Columns
            base_cols = ["Username"]
            if show_rank:
                base_cols.append("Ranking")
            if show_contest:
                # Check actual column names in your dataframe. Usually 'Contests' and 'Rating'.
                base_cols.extend(["Contests", "Rating"])
            
            # Time Filter Columns
            qs_cols = []
            if filter_mode == 'Today':
                qs_cols = ["Today", "TodayEasy", "TodayMedium", "TodayHard"]
            elif filter_mode == 'Yesterday':
                qs_cols = ["Yesterday", "YesterdayEasy", "YesterdayMedium", "YesterdayHard"]
            elif filter_mode == 'Week':
                # Map 'Week' in UI to 'LastWeek' in DataFrame
                qs_cols = ["LastWeek", "Easy", "Medium", "Hard"] 
                # Note: The UI shows Easy/Medium/Hard for Week/Total modes. 
                # If Week specific breakdown exists (e.g. WeekEasy), use that. 
                # But based on previous code, it seemed 'Easy'/'Medium'/'Hard' are total stats 
                # and just shown alongside Week? 
                # Let's check the table header in dashboard.html. 
                # It says: <template x-if="timeFilter === 'Total' || timeFilter === 'Week'">
                # So for Week, it shows 'LastWeek' AND Total Easy/Med/Hard.
            else: # Total
                qs_cols = ["All", "Easy", "Medium", "Hard"]
                
            final_cols = base_cols + qs_cols
            
            # Select valid columns that actually exist to avoid KeyError
            valid_cols = [c for c in final_cols if c in CURRENT_LEADERBOARD_DF.columns]
            export_df = CURRENT_LEADERBOARD_DF[valid_cols]
            
            # Open Save As Dialog
            file_types = ('Excel Files (*.xlsx)', 'All files (*.*)')
            result = webview.windows[0].create_file_dialog(
                webview.SAVE_DIALOG, 
                directory='', 
                save_filename=f"leetcode_stats_{filter_mode.replace(' ', '_')}.xlsx",
                file_types=file_types
            )
            
            if result:
                save_path = result
                if isinstance(save_path, (list, tuple)):
                    if len(save_path) > 0:
                        save_path = save_path[0]
                    else:
                        return {"status": "cancelled"}
                        
                export_df.to_excel(save_path, index=False)
                return {"status": "success"}
            return {"status": "cancelled"}
            
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def save_settings(self, email, password):
        try:
            # Load existing
            data = {}
            if os.path.exists(PREFS_PATH):
                with open(PREFS_PATH, 'r') as f:
                    data = json.load(f)
            
            # Update credentials
            data['sender_email'] = email
            data['sender_password'] = password
            
            with open(PREFS_PATH, 'w') as f:
                json.dump(data, f)
                
            return {"status": "success"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_settings(self):
        try:
            if os.path.exists(PREFS_PATH):
                with open(PREFS_PATH, 'r') as f:
                    data = json.load(f)
                    return {
                        "email": data.get("sender_email", ""),
                        "password": data.get("sender_password", "")
                    }
        except:
            pass
        return {"email": "", "password": ""}

    def send_email(self, receiver_list, html_content):
        # 1. Get Credentials safely from local store
        creds = self.get_settings()
        sender_email = creds.get("email")
        sender_password = creds.get("password")
        
        if not sender_email or not sender_password:
            return {"status": "error", "message": "Email not configured. Check Settings."}
            
        # 2. Parse Receivers
        receivers = [r.strip() for r in receiver_list.split(",") if r.strip()]
        if not receivers:
             return {"status": "error", "message": "No valid receiver emails."}

        # 3. Send
        try:
            for receiver in receivers:
                send_email(receiver, html_content, sender_email, sender_password)
            return {"status": "success"}
        except Exception as e:
            err_msg = str(e)
            if "535" in err_msg or "Username and Password not accepted" in err_msg:
                return {"status": "error", "message": "Login Failed: Check Email & App Password in Settings."}
            return {"status": "error", "message": err_msg}

# --------------------------
# Main Entry
# --------------------------
def start_server():
    app.run(host='127.0.0.1', port=54321, debug=False)

if __name__ == "__main__":
    if getattr(sys, 'frozen', False):
        t = threading.Thread(target=start_server)
        t.daemon = True
        t.start()
        
        webview.create_window(
            'LeetCode Stats Generator', 
            'http://127.0.0.1:54321',
            width=1200, height=800, resizable=True,
            js_api=AppApi() # Bind API
        )
        webview.start()
    else:
        app.run(debug=True, port=54321)
