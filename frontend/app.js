const API_BASE_URL = 'http://localhost:5000';

let robots = [];
let tasks = [];
let assignments = [];
let gridSize = { rows: 10, cols: 10 };

async function loadScenario(type) {
    // Treat 'balanced', 'battery', 'urgent' as optimization strategies, not data loaders
    // This allows the cards to work on CURRENT data in the DB
    showLoading(`Running ${type} optimization...`);
    try {
        await loadAndOptimize(type);
    } catch (err) {
        showError('Failed to optimize: ' + err.message);
    }
}

async function reloadFromDB() {
    showLoading('Refreshing from Database...');
    try {
        await loadAndOptimize('balanced');
    } catch (err) {
        showError('Failed to load data: ' + err.message);
    }
}


document.addEventListener('DOMContentLoaded', () => {
    renderPipelineSteps();
    loadAndOptimize();
});

// Load Data and Run Optimization
// Load Data and Run Optimization
async function loadAndOptimize(strategy = 'balanced') {
    // showLoading('Syncing with Database...'); // Don't wipe the grid immediately, overly flashy
    const gridContainer = document.getElementById('warehouseGrid');
    if (gridContainer.children.length === 0) gridContainer.innerHTML = '<div class="loading">Loading Grid...</div>';

    try {
        const [robotsRes, tasksRes] = await Promise.all([
            fetch(`${API_BASE_URL}/api/db/robots`),
            fetch(`${API_BASE_URL}/api/db/tasks`)
        ]);

        if (robotsRes.ok && tasksRes.ok) {
            robots = await robotsRes.json();
            tasks = await tasksRes.json();

            // Always calculate grid size and render immediately
            calculateGridSize();
            renderGrid();

            if (robots.length > 0 && tasks.length > 0) {
                runOptimization(strategy);
            } else {
                // Clear any leftover loading logic in panels
                document.getElementById('assignmentsList').innerHTML = '<div class="empty-state">No active tasks (Database Empty)</div>';
                if (document.getElementById('robotsList')) document.getElementById('robotsList').innerHTML = '';
            }
        } else {
            console.error('Failed to fetch data');
            gridContainer.innerHTML = '<div class="loading" style="color:var(--red)">Failed to load data</div>';
        }
    } catch (error) {
        console.error(error);
        gridContainer.innerHTML = '<div class="loading" style="color:var(--red)">Connection Error (Is Server Running?)</div>';
    }
}

// Run AI optimization
async function runOptimization(strategy) {
    showLoading(`Running AI Optimization (${strategy})...`);
    try {
        const response = await fetch(`${API_BASE_URL}/api/optimize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ robots, tasks, strategy })
        });
        const result = await response.json();

        if (result.success) {
            renderResults(result);
            updateGridWithAssignments(result.assignments);
        } else {
            showError(result.message || 'Optimization Failed');
        }
    } catch (error) {
        showError('Optimization Error: ' + error.message);
    }
}

// UI Rendering Functions
function renderGrid() {
    const gridContainer = document.getElementById('warehouseGrid');
    gridContainer.innerHTML = '';
    gridContainer.style.gridTemplateColumns = `repeat(${gridSize.cols}, 1fr)`;

    for (let row = 0; row < gridSize.rows; row++) {
        for (let col = 0; col < gridSize.cols; col++) {
            const cell = document.createElement('div');
            cell.className = 'grid-cell';
            gridContainer.appendChild(cell);
        }
    }

    robots.forEach(r => {
        const idx = (r.y - 1) * gridSize.cols + (r.x - 1);
        if (gridContainer.children[idx]) {
            gridContainer.children[idx].classList.add('robot');
            gridContainer.children[idx].textContent = r.id;
        }
    });

    tasks.forEach(t => {
        const idx = (t.y - 1) * gridSize.cols + (t.x - 1);
        if (gridContainer.children[idx]) {
            gridContainer.children[idx].classList.add(`task-${t.priority}`);
            gridContainer.children[idx].textContent = t.id;
        }
    });
}

function updateGridWithAssignments(assignments) {
    const gridContainer = document.getElementById('warehouseGrid');
    document.querySelectorAll('.path-cell').forEach(el => el.classList.remove('path-cell'));

    assignments.forEach(a => {
        const robot = robots.find(r => r.id === a.robot);
        const task = tasks.find(t => t.id === a.task);
        if (robot && task) drawPath(robot, task, gridContainer);
    });
}

function drawPath(robot, task, container) {
    let x = robot.x - 1;
    let y = robot.y - 1;
    const targetX = task.x - 1;
    const targetY = task.y - 1;

    let steps = 0;
    while ((x !== targetX || y !== targetY) && steps < 50) {
        if (x !== targetX) x += Math.sign(targetX - x);
        else if (y !== targetY) y += Math.sign(targetY - y);

        const idx = y * gridSize.cols + x;
        if (container.children[idx] && !container.children[idx].classList.contains('robot') && !container.children[idx].className.includes('task-')) {
            container.children[idx].classList.add('path-cell');
        }
        steps++;
    }
}

function calculateGridSize() {
    let maxX = 7, maxY = 8;
    [...robots, ...tasks].forEach(i => {
        if (i.x > maxX) maxX = i.x;
        if (i.y > maxY) maxY = i.y;
    });
    gridSize = { cols: maxX + 1, rows: maxY + 1 };
}

function renderResults(result) {
    const robotsList = document.getElementById('robotsList');
    const assignmentsList = document.getElementById('assignmentsList');

    // 1. Render Active Assignments (Tasks)
    // 1. Render Active Assignments (Tasks)
    // Preserve header by rebuilding it or appending
    if (!result.assignments || result.assignments.length === 0) {
        assignmentsList.innerHTML = `
            <h3 class="panel-title">Active Assignments</h3>
            <div class="empty-state">No tasks assigned</div>`;
    } else {
        const headerHtml = '<h3 class="panel-title">Active Assignments</h3>';
        const cardsHtml = result.assignments.map(a => {
            // Robust lookup: convert to string to ensure matching works even if types differ
            const task = tasks.find(t => String(t.id) === String(a.task));

            if (!task) {
                console.error(`Task mismatch: Assignment refers to task ${a.task} which is not found in loaded tasks.`);
                return `<div class="detail-card" style="border-left-color: var(--text-muted)">
                    <div class="detail-header"><span class="detail-id">Error: Task ${a.task} not found</span></div>
                </div>`;
            }

            const priorityColor = task.priority === 'high' ? 'var(--red)' : (task.priority === 'medium' ? 'var(--yellow)' : 'var(--green)');
            const badgeClass = task.priority === 'high' ? 'badge-high' : (task.priority === 'medium' ? 'badge-medium' : 'badge-low');

            return `
            <div class="detail-card" style="border-left-color: ${priorityColor}">
                <div class="detail-header">
                    <span class="detail-id" style="color: ${priorityColor}">${task.id}</span>
                    <span class="badge ${badgeClass}">${task.priority}</span>
                </div>
                <div class="detail-content">
                    <div class="detail-row">
                        <span class="label">Position</span>
                        <span class="value">(${task.x}, ${task.y})</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Weight</span>
                        <span class="value">${task.weight}kg</span>
                    </div>
                    <div class="detail-divider"></div>
                    <div class="detail-row">
                        <span class="label">Assigned Robot</span>
                        <span class="value" style="color: var(--cyan); font-weight: bold;">${a.robot}</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Distance</span>
                        <span class="value">${a.distance} units</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Battery needed</span>
                        <span class="value">${a.batteryNeeded}%</span>
                    </div>
                </div>
            </div>`;
        }).join('');

        assignmentsList.innerHTML = headerHtml + '<div class="tasks-list">' + cardsHtml + '</div>';
    }

    // 2. Render Robot Statuses
    if (robotsList) {
        robotsList.innerHTML = robots.map(r => {
            const assignment = result.assignments ? result.assignments.find(a => a.robot === r.id) : null;
            const status = assignment ? 'busy' : 'idle';
            const statusBadge = assignment ? 'badge-busy' : 'badge-idle';

            return `
            <div class="robot-status-card">
                <div class="robot-header">
                    <span class="robot-id">${r.id}</span>
                    <span class="badge ${statusBadge}">${status}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Position</span>
                    <span class="value">(${r.x}, ${r.y})</span>
                </div>
                <div class="detail-row" style="margin-top: 8px; display:block;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                        <span class="label">Battery</span>
                        <span class="value">${r.battery}%</span>
                    </div>
                    <div class="battery-track">
                        <div class="battery-fill" style="width: ${r.battery}%; background: ${getBatteryColor(r.battery)}"></div>
                    </div>
                </div>
            </div>
            `;
        }).join('');
    }

    // Add warnings if any
    if (result.warnings && result.warnings.length > 0) {
        const warningHtml = `
            <div class="warning-item" style="margin-top: 1rem;">
                <div class="result-label" style="color: var(--yellow); margin-bottom: 0.5rem;">⚠️ Warnings</div>
                <ul style="margin: 0; padding-left: 1.2rem; font-size: 0.85rem; color: #94a3b8;">
                    ${result.warnings.map(w => `<li>${w.message}</li>`).join('')}
                </ul>
            </div>
        `;
        assignmentsList.insertAdjacentHTML('beforeend', warningHtml);
    }
}

function getBatteryColor(level) {
    if (level > 60) return 'linear-gradient(90deg, #10b981, #34d399)';
    if (level > 20) return 'linear-gradient(90deg, #f59e0b, #fbbf24)';
    return 'linear-gradient(90deg, #ef4444, #f87171)';
}

function showLoading(msg) {
    const list = document.getElementById('assignmentsList');
    if (list) list.innerHTML = `<div class="loading">${msg}</div>`;
}

function showError(msg) {
    const list = document.getElementById('assignmentsList');
    if (list) list.innerHTML = `<div style="color: var(--red); padding: 1rem; text-align: center;">${msg}</div>`;
}

function renderPipelineSteps() {
    document.getElementById('pipelineSteps').innerHTML = `
        <div class="pipeline-step"><strong>1. CSP</strong><br><small>Validate constraints</small></div>
        <div class="pipeline-step"><strong>2. Genetic Algo</strong><br><small>Optimize routes</small></div>
        <div class="pipeline-step"><strong>3. Prolog</strong><br><small>Safety checks</small></div>
    `;
}
