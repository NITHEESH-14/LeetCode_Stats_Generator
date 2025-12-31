# LeetCode Stats Generator

<div align="center">
  <img src="static/ls_logo.png" alt="LeetCode Stats Generator Logo" width="120" height="120" />
  <br/>
  
  **A powerful desktop application to track, analyze, and report LeetCode progress for student batches.**

  [![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)
  [![Platform](https://img.shields.io/badge/Platform-Windows-blue.svg)]()
  [![Built With](https://img.shields.io/badge/Built%20With-Python%20%7C%20Flask%20%7C%20PyWebView-green.svg)]()
</div>

---

## 🚀 Overview

**LeetCode Stats Generator** is a specialized desktop tool designed for mentors and educational institutions to monitor the coding consistency of students. It fetches real-time data from LeetCode, aggregates it into a centralized dashboard, and provides powerful export and reporting tools.

Unlike basic trackers, this application offers **time-specific insights** (Today, Yesterday, Last Week) and **WYSIWYG** (What You See Is What You Get) reporting.

## ✨ Key Features

- **📊 Centralized Dashboard**: View aggregated stats for multiple users in a single view.
- **⏱️ Time-Travel Filtering**: Instantly switch views between *Today*, *Yesterday*, *Last Week*, and *All Time* stats.
- **💾 Smart Excel Export**: Download detailed reports that match your current dashboard view (Rank/Contest columns included only if visible).
- **📧 Bulk Email Reporting**: Send progress updates directly to students or stakeholders via Gmail APIs.
- **🎨 Hacker-Themed UI**: A sleek, dark-mode interface with matrix-green accents and smooth animations.
- **🔒 Local Data Security**: All credentials (App Passwords) and user lists are stored locally on your machine.

## 🛠️ Installation & Usage

### For Users (Executable)
1.  Go to the [Releases](https://github.com/NITHEESH-14/LeetCode_Stats_Generator/releases) page.
2.  Download the latest `leetcode_stats_generator.exe`.
3.  Run the application (No installation required).

### For Developers, you can clone it.. (Source Code)
1.  **Clone the repository**:
    ```bash
    git clone https://github.com/NITHEESH-14/LeetCode_Stats_Generator.git
    cd LeetCode_Stats_Generator
    ```
2.  **Create a Virtual Environment**:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Run Locally**:
    ```bash
    python app.py
    ```

## ⚙️ Configuration

- **Usernames**: Add LeetCode usernames in the application Setup Wizard or manually edit `config.json` (created after first run).
- **Email Settings**: Click the `[ SETTINGS ]` button in the dashboard to configure your Gmail App Password for sending reports.

## 📄 License

**Copyright (c) 2025 NITHEESH-14 (nitsXcreation). All Rights Reserved.**

See the [LICENSE](LICENSE) file for more details.

---
<div align="center">
  <i>Built with ❤️ by nitsXcreation</i>
</div>
