# LeetCode Stats Generator

A Flask application to generate LeetCode statistics and leaderboards.

## Prerequisites

- Python 3.8+
- Virtual Environment (recommended)

## Setup

1.  **Clone the repository** (if not already done).
2.  **Navigate to the project directory**:
    ```bash
    cd d:\leetcode_stats_generator
    ```
3.  **Activate the Virtual Environment**:
    - **Windows (PowerShell)**:
      ```powershell
      .\venv\Scripts\activate
      ```
    - **Windows (CMD)**:
      ```cmd
      venv\Scripts\activate
      ```
    - **macOS/Linux**:
      ```bash
      source venv/bin/activate
      ```
4.  **Install Dependencies** (if needed):
    ```bash
    pip install flask pandas python-dotenv requests
    ```

## Running the Server

1.  Ensure your `.env` file is set up (see `.env.example`).
2.  Run the application:
    ```bash
    python app.py
    ```
3.  The server will start at `http://127.0.0.1:5000/`.

## Features

- **Dashboard**: View statistics.
- **Leaderboard**: Generates Excel reports.
- **Email**: Send reports via email.
