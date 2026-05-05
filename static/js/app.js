/**
 * TaskManager – Lógica de frontend
 * Construcción de Software ASUC00947
 */

const API = "/api";

// ── DOM references ──────────────────────────────────────────
const titleInput    = document.getElementById("inp-title");
const priorityInput = document.getElementById("inp-priority");
const descInput     = document.getElementById("inp-description");
const addBtn        = document.getElementById("btn-add");
const taskList      = document.getElementById("task-list");
const formError     = document.getElementById("form-error");
const filterBtns    = document.querySelectorAll(".filter-btn");

let currentFilter = "";

// ── Helpers ─────────────────────────────────────────────────
function showError(msg) {
  formError.textContent = msg;
  formError.classList.remove("hidden");
}

function clearError() {
  formError.classList.add("hidden");
}

function updateStats(stats) {
  document.getElementById("stat-total").querySelector(".stat-number").textContent     = stats.total;
  document.getElementById("stat-pending").querySelector(".stat-number").textContent   = stats.pending;
  document.getElementById("stat-completed").querySelector(".stat-number").textContent = stats.completed;
}

async function fetchStats() {
  const res  = await fetch(`${API}/stats`);
  const data = await res.json();
  updateStats(data);
}

// ── Render ───────────────────────────────────────────────────
function priorityEmoji(p) {
  return p === "alta" ? "🔴" : p === "media" ? "🟡" : "🟢";
}

function buildTaskCard(task) {
  const article = document.createElement("article");
  article.className = `task-card priority-${task.priority}${task.completed ? " completed" : ""}`;
  article.dataset.id       = task.id;
  article.dataset.priority = task.priority;

  const completeBtn = task.completed
    ? `<span class="badge-done">✔ Completada</span>`
    : `<button class="btn btn-success btn-sm btn-complete" data-id="${task.id}">✔ Completar</button>`;

  article.innerHTML = `
    <div class="task-header">
      <span class="priority-badge ${task.priority}">${priorityEmoji(task.priority)} ${capitalize(task.priority)}</span>
      <span class="task-date">${task.created_at}</span>
    </div>
    <h3 class="task-title">${escapeHTML(task.title)}</h3>
    ${task.description ? `<p class="task-desc">${escapeHTML(task.description)}</p>` : ""}
    <div class="task-actions">
      ${completeBtn}
      <button class="btn btn-danger btn-sm btn-delete" data-id="${task.id}">✖ Eliminar</button>
    </div>
  `;
  return article;
}

function capitalize(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function escapeHTML(str) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(str));
  return div.innerHTML;
}

// ── Render task list ─────────────────────────────────────────
async function renderTasks(priority = "") {
  const url = priority ? `${API}/tasks?priority=${priority}` : `${API}/tasks`;
  const res  = await fetch(url);
  const tasks = await res.json();

  taskList.innerHTML = "";

  if (tasks.length === 0) {
    taskList.innerHTML = `<p class="empty-msg" id="empty-msg">No hay tareas${priority ? " con esa prioridad" : " aún"}. ¡Empieza agregando una!</p>`;
    return;
  }

  tasks.forEach(task => taskList.appendChild(buildTaskCard(task)));
  bindCardActions();
}

// ── Card action bindings ─────────────────────────────────────
function bindCardActions() {
  document.querySelectorAll(".btn-complete").forEach(btn => {
    btn.addEventListener("click", () => completeTask(parseInt(btn.dataset.id)));
  });
  document.querySelectorAll(".btn-delete").forEach(btn => {
    btn.addEventListener("click", () => deleteTask(parseInt(btn.dataset.id)));
  });
}

// ── CRUD operations ──────────────────────────────────────────
async function addTask() {
  clearError();
  const title       = titleInput.value.trim();
  const priority    = priorityInput.value;
  const description = descInput.value.trim();

  if (!title) {
    showError("El título no puede estar vacío.");
    titleInput.focus();
    return;
  }

  addBtn.disabled = true;
  try {
    const res = await fetch(`${API}/tasks`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ title, priority, description }),
    });

    if (!res.ok) {
      const err = await res.json();
      showError(err.error || "Error al crear la tarea.");
      return;
    }

    titleInput.value    = "";
    descInput.value     = "";
    priorityInput.value = "media";

    await renderTasks(currentFilter);
    await fetchStats();
  } finally {
    addBtn.disabled = false;
  }
}

async function completeTask(id) {
  const res = await fetch(`${API}/tasks/${id}/complete`, { method: "PATCH" });
  if (res.ok) {
    await renderTasks(currentFilter);
    await fetchStats();
  }
}

async function deleteTask(id) {
  const res = await fetch(`${API}/tasks/${id}`, { method: "DELETE" });
  if (res.ok) {
    await renderTasks(currentFilter);
    await fetchStats();
  }
}

// ── Filter buttons ───────────────────────────────────────────
filterBtns.forEach(btn => {
  btn.addEventListener("click", () => {
    filterBtns.forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentFilter = btn.dataset.priority;
    renderTasks(currentFilter);
  });
});

// ── Events ───────────────────────────────────────────────────
addBtn.addEventListener("click", addTask);

titleInput.addEventListener("keydown", e => {
  if (e.key === "Enter") addTask();
});

// ── Init ─────────────────────────────────────────────────────
bindCardActions();
