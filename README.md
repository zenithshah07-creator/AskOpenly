# AskOpenly Lite

AskOpenly Lite is a simple Q&A platform built with Python (Flask) and SQLite for the CS50 Final Project.

## Features
- **Anonymous Questions**: Post without logging in.
- **Answers**: Community answers (Anonymous or Authenticated).
- **Voting**: Upvote or downvote questions and answers.
- **Authentication**: Register and Login to track your contributions.
- **Sort**: View questions by Newest or Most Voted.

## Tech Stack
- Frontend: HTML, CSS (Bootstrap 5), JavaScript
- Backend: Python, Flask
- Database: SQLite

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install flask
   ```

2. **Initialize Database**:
   ```bash
   python init_db.py
   ```

3. **Run Application**:
   ```bash
   python app.py
   ```
   Or
   ```bash
   flask run
   ```

4. **Access**:
   Open browser at `http://192.168.18.25:5000`
