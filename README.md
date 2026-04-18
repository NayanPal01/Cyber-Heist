# 🕵️‍♂️ The Cyber Heist: Interactive SQL Detective Game

An innovative, full-stack web application that gamifies SQL learning. Step into the shoes of a cybersecurity investigator and trace the tracks of a rogue employee through a simulated corporate database. 

Instead of multiple-choice questions or sterile environments, you interact with a premium, sleek hacker terminal to write **real SQL queries** (`SELECT`, `JOIN`, `WHERE`) against a live backend engine to solve a mystery.

## ✨ Standout Features

*   **🛡️ True DB Security:** The game connects to a live SQLite engine using a mathematical Read-Only lock (`file:heist.db?mode=ro`). The engine physically prevents malicious code (like `DROP TABLE` or `DELETE`), allowing players to experiment with queries safely.
*   **🧠 Dynamic Game Logic:** The custom backend doesn't lazily check if you just typed the "correct string". It evaluates the actual *JSON output* of your query. If you manage to extract the correct clue from the data (regardless of how you wrote the SQL), you pass the level!
*   **🔥 Efficiency Scoring:** An algorithm that tracks your investigative skill. Starting at a 100% detective rating, your score drops if you request hints or if you run sloppy queries (like relying on `SELECT *` without using `WHERE` clauses).
*   **🎨 Premium UI/UX:** A beautifully structured split-screen dashboard using modern glass-morphism, custom typography (`Fira Code`), and sleek dark-mode aesthetics.

## 🛠️ The Tech Stack

*   **Frontend Interface:** Pure HTML5, Vanilla JavaScript (ES6+), and Advanced CSS Grid/Flexbox.
*   **Backend API Bridge:** Python 3 + Flask API.
*   **Database Engine:** SQLite3.
*   **Communication:** Asynchronous `fetch` calls and RESTful JSON data transfers.

## 🚀 How to Run Locally

**Requirements:** Python 3.x installed on your system.

1. **Clone or Download** this directory.
2. **Install Backend Dependencies:**
   Open your terminal and run:
   ```bash
   pip install flask flask-cors
   ```
3. **Build the Database:**
   Generate the initial storyline data and noise tables:
   ```bash
   python generate_db.py
   ```
4. **Launch the API Server:**
   Start the Python Flask bridge:
   ```bash
   python app.py
   ```
   *(Keep this terminal window running!)*
5. **Open the Game:**
   Simply double-click `index.html` in your file explorer to open it in your web browser. 

Start hacking!
