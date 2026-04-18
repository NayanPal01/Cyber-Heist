// --- GAME STATE ---
let currentLevel = 1;
let gameLevels = {};
let efficiencyScore = 100;

// --- DOM ELEMENTS ---
const sqlInput = document.getElementById('sqlInput');
const runBtn = document.getElementById('runBtn');
const outputArea = document.getElementById('outputArea');
const levelTitle = document.getElementById('levelTitle');
const levelObjective = document.getElementById('levelObjective');
const efficiencyScoreDisplay = document.getElementById('efficiencyScore');
const hintBtn = document.getElementById('hintBtn');

// --- INITIALIZATION ---
// When the page loads, fetch the level data from the Python backend
document.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await fetch('http://localhost:5000/game_state');
        gameLevels = await response.json();
        updateMissionUI();
    } catch (err) {
        outputArea.innerHTML = `<div class="empty-state error-text">CRITICAL SYSTEM FAILURE: Could not connect to Python Server at localhost:5000.<br>Make sure you run 'python app.py' in your terminal!</div>`;
    }
});

function updateMissionUI() {
    if (gameLevels[currentLevel]) {
        levelTitle.textContent = `LEVEL ${currentLevel}: ${gameLevels[currentLevel].title}`;
        levelObjective.textContent = gameLevels[currentLevel].objective;
    } else {
        levelTitle.textContent = "MISSION ACCOMPLISHED";
        levelObjective.textContent = "You successfully identified the rogue employee. The system is secure.";
        levelTitle.classList.add("success-text");
    }
}

// --- STANDOUT FEATURE: HINT & SCORE SYSTEM ---
hintBtn.addEventListener('click', () => {
    if (efficiencyScore < 10) return; // Prevent negative
    
    // Deduct points for relying on a hint
    efficiencyScore -= 10;
    updateScoreUI();
    
    // Provide dynamic hints based on the level
    let hintText = "";
    if (currentLevel === 1) hintText = "HINT: Look at the 'server_logs' table. Use a WHERE clause to filter for 'file_accessed = project_zenith_source.zip'.";
    if (currentLevel === 2) hintText = "HINT: Query the 'vpn_connections' table. Use WHERE assigned_ip = '10.0.0.99'.";
    if (currentLevel === 3) hintText = "HINT: SELECT employees.first_name, employees.last_name FROM employees JOIN vpn_connections ON employees.employee_id = vpn_connections.employee_id";
    
    sqlInput.value = `-- ${hintText}\n` + sqlInput.value;
});

function updateScoreUI() {
    efficiencyScoreDisplay.textContent = `${efficiencyScore}%`;
    if (efficiencyScore < 70) efficiencyScoreDisplay.style.color = '#e3b341'; // Yellow
    if (efficiencyScore < 40) efficiencyScoreDisplay.style.color = 'var(--accent-red)'; // Red
}

function penalizePoorQuery(queryStr) {
    // If they run a reckless query without filtering, drop efficiency by 2%
    let str = queryStr.toUpperCase();
    if (str.includes("SELECT *") && !str.includes("WHERE")) {
        efficiencyScore -= 2;
        updateScoreUI();
    }
}

// --- SQL EXECUTION ENGINE ---
runBtn.addEventListener('click', executeQuery);

// Allow Ctrl+Enter to execute for a premium IDE feel
sqlInput.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        executeQuery();
    }
});

async function executeQuery() {
    const rawSql = sqlInput.value.trim();
    if (!rawSql) return;

    // 1. Update UI to loading state
    runBtn.textContent = "EXECUTING...";
    runBtn.style.opacity = "0.7";
    outputArea.innerHTML = `<div class="empty-state">Querying database engine...</div>`;

    // 2. Penalize poor SQL practices
    penalizePoorQuery(rawSql);

    try {
        // 3. Send query to Python Flask Backend
        const response = await fetch('http://localhost:5000/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: rawSql, level: currentLevel })
        });
        
        const result = await response.json();
        
        // 4. Render Results
        if (result.status === "error") {
            // Render an error message
            outputArea.innerHTML = `<div class="empty-state error-text">>> DATABASE ERROR:<br>${result.message}</div>`;
            efficiencyScore -= 1; // Unsuccessful query penalty
            updateScoreUI();
        } else {
            // Render the HTML Table
            renderTable(result.data);
            
            // 5. Game Logic Validation (Did they pass?)
            if(result.level_passed) {
                setTimeout(() => {
                    alert('ACCESS GRANTED: Clue found! Advancing to next node...');
                    currentLevel++;
                    updateMissionUI();
                    sqlInput.value = ""; // clear terminal for next level
                }, 500); // Small delay so they can see the table rendering first
            }
        }
    } catch (err) {
        outputArea.innerHTML = `<div class="empty-state error-text">>> NETWORK ERROR:<br>Cannot reach backend. Is 'app.py' running?</div>`;
    } finally {
        runBtn.textContent = "EXECUTE QUERY";
        runBtn.style.opacity = "1";
    }
}

// --- HTML TABLE RENDERER ---
function renderTable(dataArray) {
    if (!dataArray || dataArray.length === 0) {
        outputArea.innerHTML = `<div class="empty-state">0 rows returned.</div>`;
        return;
    }

    // Extract columns from the first object keys
    const columns = Object.keys(dataArray[0]);

    let tableHTML = `<table class="sql-table"><thead><tr>`;
    // Build Headers
    columns.forEach(col => { tableHTML += `<th>${col}</th>`; });
    tableHTML += `</tr></thead><tbody>`;
    
    // Build Rows
    dataArray.forEach(row => {
        tableHTML += `<tr>`;
        columns.forEach(col => { tableHTML += `<td>${row[col]}</td>`; });
        tableHTML += `</tr>`;
    });
    
    tableHTML += `</tbody></table>`;
    outputArea.innerHTML = tableHTML;
}
