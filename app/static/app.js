const state = {
  categories: [],
  tasks: [],
  notifications: [],
};

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  if (res.status === 204) return null;
  return res.json();
}

function buildFilterQuery() {
  const params = new URLSearchParams();
  const search = document.getElementById("filter-search").value.trim();
  const status = document.getElementById("filter-status").value;
  const priority = document.getElementById("filter-priority").value;
  const sortBy = document.getElementById("filter-sort").value;

  if (search) params.set("search", search);
  if (status) params.set("status", status);
  if (priority) params.set("priority", priority);
  if (sortBy) params.set("sort_by", sortBy);
  const qs = params.toString();
  return qs ? `?${qs}` : "";
}

async function refreshAll() {
  const [categories, tasks, analytics, notifications] = await Promise.all([
    api("/api/categories"),
    api(`/api/tasks${buildFilterQuery()}`),
    api("/api/analytics"),
    api("/api/notifications"),
  ]);
  state.categories = categories;
  state.tasks = tasks;
  state.notifications = notifications;
  renderCategories();
  renderTasks();
  renderAnalytics(analytics);
  renderNotifications();
}

function renderAnalytics(a) {
  document.getElementById("stat-total").textContent = a.total_tasks;
  document.getElementById("stat-completed").textContent = a.completed_tasks;
  document.getElementById("stat-pending").textContent = a.pending_tasks;
  document.getElementById("stat-rate").textContent = `${a.completion_rate}%`;
}

function renderCategories() {
  const list = document.getElementById("category-list");
  const select = document.getElementById("task-category");
  const prev = select.value;
  list.innerHTML = "";
  select.innerHTML = '<option value="">No Category</option>';

  for (const cat of state.categories) {
    const opt = document.createElement("option");
    opt.value = cat.id;
    opt.textContent = cat.name;
    select.appendChild(opt);

    const li = document.createElement("li");
    li.className = "category-item";
    li.innerHTML = `<span><span class="cat-dot" style="background:${cat.color}"></span>${escapeHtml(cat.name)}</span>`;
    const del = document.createElement("button");
    del.className = "btn btn-danger";
    del.textContent = "×";
    del.onclick = async () => {
      await api(`/api/categories/${cat.id}`, { method: "DELETE" });
      await refreshAll();
    };
    li.appendChild(del);
    list.appendChild(li);
  }
  select.value = prev;
}

function renderTasks() {
  const list = document.getElementById("task-list");
  const empty = document.getElementById("empty-state");
  list.innerHTML = "";

  if (!state.tasks.length) {
    empty.classList.remove("hidden");
    return;
  }
  empty.classList.add("hidden");

  const catMap = Object.fromEntries(state.categories.map((c) => [c.id, c]));

  for (const task of state.tasks) {
    const li = document.createElement("li");
    li.className = `task-item ${task.status === "completed" ? "completed" : ""}`;
    li.dataset.taskId = task.id;

    const cat = task.category_id ? catMap[task.category_id] : null;
    const info = document.createElement("div");
    info.innerHTML = `
      <strong class="task-title">${escapeHtml(task.title)}</strong>
      ${task.description ? `<p class="subtitle">${escapeHtml(task.description)}</p>` : ""}
      <div class="task-meta">
        <span class="pill ${task.priority}">${task.priority}</span>
        <span class="pill">${task.task_type}</span>
        ${cat ? `<span class="pill" style="border-left:4px solid ${cat.color}">${escapeHtml(cat.name)}</span>` : ""}
        ${task.due_date ? `<span class="pill">Due: ${task.due_date}</span>` : ""}
      </div>
    `;

    const actions = document.createElement("div");
    actions.className = "task-actions";

    const toggleBtn = document.createElement("button");
    toggleBtn.className = "btn btn-outline toggle-task-btn";
    toggleBtn.textContent = task.status === "completed" ? "Reopen" : "Complete";
    toggleBtn.onclick = async () => {
      const action = task.status === "completed" ? "reopen" : "complete";
      await api(`/api/tasks/${task.id}/${action}`, { method: "POST" });
      await refreshAll();
    };

    const deleteBtn = document.createElement("button");
    deleteBtn.className = "btn btn-danger delete-task-btn";
    deleteBtn.textContent = "Delete";
    deleteBtn.onclick = async () => {
      await api(`/api/tasks/${task.id}`, { method: "DELETE" });
      await refreshAll();
    };

    actions.append(toggleBtn, deleteBtn);
    li.append(info, actions);
    list.appendChild(li);
  }
}

function renderNotifications() {
  const list = document.getElementById("notification-list");
  const badge = document.getElementById("notif-badge");
  const unreadCount = state.notifications.filter((n) => !n.is_read).length;
  badge.textContent = unreadCount;
  list.innerHTML = "";

  for (const n of state.notifications.slice(0, 6)) {
    const li = document.createElement("li");
    li.className = `notification-item ${n.is_read ? "" : "unread"}`;
    li.innerHTML = `<span>${escapeHtml(n.message)}</span>`;
    if (!n.is_read) {
      const btn = document.createElement("button");
      btn.className = "btn btn-outline";
      btn.textContent = "Read";
      btn.onclick = async () => {
        await api(`/api/notifications/${n.id}/read`, { method: "POST" });
        await refreshAll();
      };
      li.appendChild(btn);
    }
    list.appendChild(li);
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

document.getElementById("task-type").addEventListener("change", (e) => {
  const recInput = document.getElementById("task-recurrence");
  recInput.classList.toggle("hidden", e.target.value !== "recurring");
});

document.getElementById("category-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = document.getElementById("category-name").value;
  const color = document.getElementById("category-color").value;
  await api("/api/categories", { method: "POST", body: JSON.stringify({ name, color }) });
  e.target.reset();
  document.getElementById("category-color").value = "#4f46e5";
  await refreshAll();
});

document.getElementById("task-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const taskType = document.getElementById("task-type").value;
  const recVal = document.getElementById("task-recurrence").value;
  const catVal = document.getElementById("task-category").value;
  const dueVal = document.getElementById("task-due-date").value;

  const body = {
    title: document.getElementById("task-title").value,
    description: document.getElementById("task-description").value,
    priority: document.getElementById("task-priority").value,
    task_type: taskType,
    category_id: catVal ? Number(catVal) : null,
    due_date: dueVal || null,
    recurrence_days: taskType === "recurring" ? Number(recVal || 7) : null,
  };
  await api("/api/tasks", { method: "POST", body: JSON.stringify(body) });
  e.target.reset();
  document.getElementById("task-recurrence").classList.add("hidden");
  await refreshAll();
});

for (const id of ["filter-search", "filter-status", "filter-priority", "filter-sort"]) {
  document.getElementById(id).addEventListener("input", refreshAll);
}

document.getElementById("export-json-btn").onclick = () => window.open("/api/export?format=json", "_blank");
document.getElementById("export-csv-btn").onclick = () => window.open("/api/export?format=csv", "_blank");

refreshAll();
