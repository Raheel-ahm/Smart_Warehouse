const API_BASE_URL = 'http://localhost:5000';

let robots = [];
let tasks = [];

document.addEventListener('DOMContentLoaded', () => {
    loadData();

    // Event Listeners
    document.getElementById('robotForm').addEventListener('submit', handleAddRobot);
    document.getElementById('taskForm').addEventListener('submit', handleAddTask);
    document.getElementById('refreshDbBtn').addEventListener('click', loadData);
    document.getElementById('resetDbBtn').addEventListener('click', handleResetDb);
});

async function loadData() {
    try {
        const [robotsRes, tasksRes] = await Promise.all([
            fetch(`${API_BASE_URL}/api/db/robots`),
            fetch(`${API_BASE_URL}/api/db/tasks`)
        ]);

        if (robotsRes.ok && tasksRes.ok) {
            robots = await robotsRes.json();
            tasks = await tasksRes.json();

            updateStats();
            renderTables();
        } else {
            console.error('Failed to fetch data');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

function updateStats() {
    document.getElementById('totalRobotsCount').textContent = robots.length;
    document.getElementById('totalTasksCount').textContent = tasks.length;
}

function renderTables() {
    // Robots Table
    const robotsBody = document.querySelector('#robotsTable tbody');
    robotsBody.innerHTML = robots.map(r => `
        <tr>
            <td><strong>${r.id}</strong></td>
            <td>(${r.x}, ${r.y})</td>
            <td>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <div style="width: 50px; height: 6px; background: #334155; border-radius: 3px; overflow: hidden;">
                        <div style="width: ${r.battery}%; height: 100%; background: ${r.battery > 20 ? 'var(--green)' : 'var(--red)'}"></div>
                    </div>
                    <span>${r.battery}%</span>
                </div>
            </td>
            <td>
                <span class="badge ${r.status !== 'idle' ? 'badge-high' : 'badge-blue'}" style="background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.4);">${r.status.toUpperCase()}</span>
            </td>
            <td>
                <button onclick="deleteRobot('${r.id}')" class="btn-delete-stylish">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                        <polyline points="3 6 5 6 21 6"></polyline>
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                    </svg>
                    Delete
                </button>
            </td>
        </tr>
    `).join('');

    // Tasks Table
    const tasksBody = document.querySelector('#tasksTable tbody');
    tasksBody.innerHTML = tasks.map(t => `
        <tr>
            <td><strong>${t.id}</strong></td>
            <td>(${t.x}, ${t.y})</td>
            <td><span class="badge priority-${t.priority}" style="padding: 0.35rem 0.75rem; border-radius: 999px; text-transform: uppercase; font-size: 0.75rem; font-weight: 700; ${getPriorityStyle(t.priority)}">${t.priority}</span></td>
            <td>${t.weight} kg</td>
            <td>
                 <button onclick="deleteTask('${t.id}')" class="btn-delete-stylish">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                        <polyline points="3 6 5 6 21 6"></polyline>
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                    </svg>
                    Delete
                 </button>
            </td>
        </tr>
    `).join('');
}

function getPriorityStyle(priority) {
    if (priority === 'high') return 'background: rgba(239, 68, 68, 0.2); color: var(--red); border: 1px solid rgba(239, 68, 68, 0.4);';
    if (priority === 'medium') return 'background: rgba(245, 158, 11, 0.2); color: var(--yellow); border: 1px solid rgba(245, 158, 11, 0.4);';
    return 'background: rgba(16, 185, 129, 0.2); color: var(--green); border: 1px solid rgba(16, 185, 129, 0.4);';

}

// Handler functions (Global scope for onclick)
window.deleteRobot = async (id) => {
    // Removed Confirm Check
    try {
        await fetch(`${API_BASE_URL}/api/db/robots/${id}`, { method: 'DELETE' });
        loadData();
    } catch (e) { console.error(e); }
};

window.deleteTask = async (id) => {
    // Removed Confirm Check
    try {
        await fetch(`${API_BASE_URL}/api/db/tasks/${id}`, { method: 'DELETE' });
        loadData();
    } catch (e) { console.error(e); }
};

async function handleAddRobot(e) {
    e.preventDefault();
    const data = {
        id: document.getElementById('robotId').value,
        x: parseInt(document.getElementById('robotX').value),
        y: parseInt(document.getElementById('robotY').value),
        battery: parseInt(document.getElementById('robotBattery').value),
        maxLoad: parseInt(document.getElementById('robotLoad').value),
        status: 'idle'
    };

    try {
        const res = await fetch(`${API_BASE_URL}/api/db/robots`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (res.ok) {
            document.getElementById('robotForm').reset();
            loadData();
        }
    } catch (e) { alert('Error adding robot'); }
}

async function handleAddTask(e) {
    e.preventDefault();
    const data = {
        id: document.getElementById('taskId').value,
        x: parseInt(document.getElementById('taskX').value),
        y: parseInt(document.getElementById('taskY').value),
        priority: document.getElementById('taskPriority').value,
        weight: parseInt(document.getElementById('taskWeight').value),
        status: 'pending'
    };

    try {
        const res = await fetch(`${API_BASE_URL}/api/db/tasks`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (res.ok) {
            document.getElementById('taskForm').reset();
            loadData();
        }
    } catch (e) { alert('Error adding task'); }
}

async function handleResetDb() {
    // Removed Confirm Check
    try {
        await fetch(`${API_BASE_URL}/api/db/reset`, { method: 'POST' });
        loadData();
    } catch (e) { alert('Error resetting database'); }
}


