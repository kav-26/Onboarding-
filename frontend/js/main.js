const API_BASE = "http://localhost:5000";

// ----------------- Registration -----------------
const registerForm = document.getElementById("registerForm");
if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const user = document.getElementById("user").value;
        const role = document.getElementById("role").value;
        const resume = document.getElementById("resume").files[0];

        const formData = new FormData();
        formData.append("user", user);
        formData.append("role", role);
        formData.append("resume", resume);

        const res = await fetch(`${API_BASE}/register`, { method: "POST", body: formData });
        const data = await res.json();
        document.getElementById("registerMsg").innerText = JSON.stringify(data);
    });
}

// ----------------- Upload -----------------
const uploadForm = document.getElementById("uploadForm");
if (uploadForm) {
    uploadForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const role = document.getElementById("uploadRole").value;
        const file = document.getElementById("uploadFile").files[0];

        const formData = new FormData();
        formData.append("role", role);
        formData.append("file", file);

        const res = await fetch(`${API_BASE}/upload`, { method: "POST", body: formData });
        const data = await res.json();
        document.getElementById("uploadMsg").innerText = JSON.stringify(data);
    });
}

// ----------------- View Docs -----------------
const viewDocsBtn = document.getElementById("viewDocsBtn");
if (viewDocsBtn) {
    viewDocsBtn.addEventListener("click", async () => {
        const role = document.getElementById("viewDocsRole").value;
        const res = await fetch(`${API_BASE}/view-docs/${role}`);
        const docs = await res.json();
        const list = document.getElementById("docsList");
        list.innerHTML = "";
        docs.forEach(d => {
            const li = document.createElement("li");
            li.className = "list-group-item";
            li.textContent = d;
            list.appendChild(li);
        });
    });
}

// ----------------- Task Manager -----------------
const loadTasksBtn = document.getElementById("loadTasksBtn");
if (loadTasksBtn) {
    loadTasksBtn.addEventListener("click", async () => {
        const user = document.getElementById("taskUser").value;
        const res = await fetch(`${API_BASE}/tasks/${user}`);
        const data = await res.json();

        const container = document.getElementById("tasksContainer");
        container.innerHTML = "";

        ["foundations", "role_specific"].forEach(cat => {
            if (data[cat]) {
                data[cat].forEach(task => {
                    const div = document.createElement("div");
                    div.className = "mb-2";
                    div.innerHTML = `
                        <span>${task}</span>
                        <button class="btn btn-sm btn-success ms-2" onclick="markDone('${user}','${task}')">Done</button>
                    `;
                    container.appendChild(div);
                });
            }
        });
    });
}

async function markDone(user, task) {
    const res = await fetch(`${API_BASE}/task/done`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user, task })
    });
    alert((await res.json()).status);
}

// ----------------- Quiz -----------------
const startQuizBtn = document.getElementById("startQuizBtn");
if (startQuizBtn) {
    startQuizBtn.addEventListener("click", async () => {
        const user = document.getElementById("quizUser").value;
        await fetch(`${API_BASE}/quiz/start`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user })
        });
        document.getElementById("quizContainer").style.display = "block";
    });
}

const submitQuizBtn = document.getElementById("submitQuizBtn");
if (submitQuizBtn) {
    submitQuizBtn.addEventListener("click", async () => {
        const user = document.getElementById("quizUser").value;
        const q1 = document.getElementById("q1").value;
        const q2 = document.getElementById("q2").value;

        const res = await fetch(`${API_BASE}/quiz/submit`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user, answers: { q1, q2 } })
        });
        const data = await res.json();
        document.getElementById("quizResult").innerText = `Score: ${data.score}, Time: ${data.time}s`;
    });
}

// ----------------- HR Dashboard -----------------
const loadDashboard = document.getElementById("loadDashboard");
if (loadDashboard) {
    loadDashboard.addEventListener("click", async () => {
        const res = await fetch(`${API_BASE}/hr/dashboard`);
        const data = await res.json();

        const tbody = document.querySelector("#dashboardTable tbody");
        tbody.innerHTML = "";
        data.forEach(u => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${u.user}</td>
                <td>${u.role}</td>
                <td>${u.tasks_done}</td>
                <td>${u.quiz.score || '-'}</td>
                <td>${u.quiz.time || '-'}</td>
                <td>${u.status}</td>
            `;
            tbody.appendChild(tr);
        });
    });
}
