from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json

app = Flask(__name__)
CORS(app) # Allow frontend to talk to backend

# --- OUR GAME LOGIC LAYER ---
# This maps the levels with a required string in the result.
# If the required substring is present in the final JSON response, the user passes the level!
GAME_LEVELS = {
    1: {
        "title": "The Initial Trace",
        "objective": "Find out what IP address downloaded 'project_zenith_source.zip'. Check the server_logs.",
        "expected_result_value": "10.0.0.99"
    },
    2: {
        "title": "Who holds the IP?",
        "objective": "We have the IP: 10.0.0.99. Who was assigned this IP around 2:14 AM? Check vpn_connections.",
        "expected_result_value": "142" 
    },
    3: {
        "title": "Unmask the Culprit",
        "objective": "You found Employee ID 142. JOIN the employees table with vpn_connections to find their real name.",
        "expected_result_value": "Victor" 
    }
}

# --- THE SECURITY LAYER ---
def execute_readonly_query(sql_query):
    # CRITICAL: Connect using URI mode=ro. 
    # This prevents ANY modification (DROP, DELETE, UPDATE, INSERT) at the SQLite engine level.
    try:
        # uri=True enables the file: syntax and mode=ro constraint
        conn = sqlite3.connect('file:heist.db?mode=ro', uri=True)
        # This makes the results dictionary-like (key-value pairs) instead of just raw tuples
        conn.row_factory = sqlite3.Row 
        cursor = conn.cursor()
        
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        
        # Convert sqlite3.Row objects to standard Python dicts
        results = [dict(row) for row in rows]
        conn.close()
        return {"status": "success", "data": results}
        
    except sqlite3.OperationalError as e:
        # If they try to write/modify, it throws an OperationalError: readonly database
        return {"status": "error", "message": str(e)}
    except sqlite3.Error as e:
        # Syntax errors or wrong table names
        return {"status": "error", "message": f"SQL Error: {str(e)}"}

@app.route('/query', methods=['POST'])
def handle_query():
    data = request.json
    sql_query = data.get('query', '')
    current_level = data.get('level', 1)
    
    # 1. Execute the query
    result = execute_readonly_query(sql_query)
    
    # 2. Game Logic Validation (Did they find the clue?)
    level_unlocked = False
    if result["status"] == "success" and current_level in GAME_LEVELS:
        target_value = GAME_LEVELS[current_level]["expected_result_value"]
        
        # Convert entire result dict array to string to quickly check if the value exists
        if target_value in json.dumps(result["data"]):
            level_unlocked = True
            
    # Include whether they passed the level in the response
    result["level_passed"] = level_unlocked
    
    return jsonify(result)

@app.route('/game_state', methods=['GET'])
def get_game_state():
    # Frontend calls this to get level objectives and titles to display in the UI
    return jsonify(GAME_LEVELS)

if __name__ == '__main__':
    print("Initializing The Cyber Heist API on http://localhost:5000 ...")
    app.run(debug=True, port=5000)
