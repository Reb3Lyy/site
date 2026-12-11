from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
import sqlite3
from typing import List, Tuple

router = APIRouter(prefix="/admin", tags=["admin"])

DB_NAME = "site.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@router.get("/", response_class=HTMLResponse)
def admin_panel():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Админка</title>
        <style>
            body { font-family: sans-serif; padding: 20px; background: #f5f5f5; }
            h1 { color: #333; }
            .section { background: white; padding: 20px; margin: 20px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #f8f9fa; font-weight: 600; }
            tr:hover { background: #f8f9fa; }
            .btn { padding: 8px 16px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
            .btn:hover { background: #0056b3; }
            .btn-danger { background: #dc3545; }
            .btn-danger:hover { background: #c82333; }
            .form-group { margin: 10px 0; }
            input { padding: 8px; border: 1px solid #ddd; border-radius: 4px; width: 200px; }
        </style>
    </head>
    <body>
        <h1>Админ-панель</h1>
        
        <div class="section">
            <h2>Пользователи</h2>
            <div id="users"></div>
        </div>
        
        <div class="section">
            <h2>События</h2>
            <div id="events"></div>
            <h3>Добавить событие</h3>
            <form id="addEvent">
                <div class="form-group"><input type="text" id="title" placeholder="Название" required></div>
                <div class="form-group"><input type="text" id="description" placeholder="Описание"></div>
                <div class="form-group"><input type="date" id="date_start" required></div>
                <div class="form-group"><input type="date" id="date_end" required></div>
                <div class="form-group"><input type="text" id="location" placeholder="Место" required></div>
                <div class="form-group"><input type="text" id="category" placeholder="Категория" required></div>
                <button type="submit" class="btn">Добавить</button>
            </form>
        </div>
        
        <script>
            const API = '/api/admin';
            
            async function loadUsers() {
                const res = await fetch(`${API}/users`);
                const users = await res.json();
                document.getElementById('users').innerHTML = `
                    <table>
                        <tr><th>ID</th><th>Имя</th><th>Фамилия</th><th>Отчество</th><th>Дата регистрации</th></tr>
                        ${users.map(u => `<tr><td>${u.id}</td><td>${u.first_name}</td><td>${u.last_name}</td><td>${u.middle_name || '-'}</td><td>${u.created_at}</td></tr>`).join('')}
                    </table>
                `;
            }
            
            async function loadEvents() {
                const res = await fetch(`${API}/events`);
                const events = await res.json();
                document.getElementById('events').innerHTML = `
                    <table>
                        <tr><th>ID</th><th>Название</th><th>Даты</th><th>Место</th><th>Категория</th><th>Действия</th></tr>
                        ${events.map(e => `<tr><td>${e.id}</td><td>${e.title}</td><td>${e.date_start} — ${e.date_end}</td><td>${e.location}</td><td>${e.category}</td><td><button class="btn btn-danger" onclick="deleteEvent(${e.id})">Удалить</button></td></tr>`).join('')}
                    </table>
                `;
            }
            
            async function deleteEvent(id) {
                if (!confirm('Удалить событие?')) return;
                await fetch(`${API}/events/${id}`, { method: 'DELETE' });
                loadEvents();
            }
            
            document.getElementById('addEvent').addEventListener('submit', async (e) => {
                e.preventDefault();
                const data = {
                    title: document.getElementById('title').value,
                    description: document.getElementById('description').value,
                    date_start: document.getElementById('date_start').value,
                    date_end: document.getElementById('date_end').value,
                    location: document.getElementById('location').value,
                    category: document.getElementById('category').value
                };
                await fetch(`${API}/events`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                e.target.reset();
                loadEvents();
            });
            
            loadUsers();
            loadEvents();
        </script>
    </body>
    </html>
    """

@router.get("/users")
def get_users():
    conn = get_db()
    users = conn.execute("SELECT id, first_name, last_name, middle_name, created_at FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(u) for u in users]

@router.get("/events")
def get_events():
    conn = get_db()
    events = conn.execute("SELECT * FROM events ORDER BY date_start").fetchall()
    conn.close()
    return [dict(e) for e in events]

@router.post("/events")
def create_event(event: dict):
    conn = get_db()
    conn.execute(
        "INSERT INTO events (title, description, date_start, date_end, location, category) VALUES (?, ?, ?, ?, ?, ?)",
        (event['title'], event['description'], event['date_start'], event['date_end'], event['location'], event['category'])
    )
    conn.commit()
    conn.close()
    return {"status": "ok"}

@router.delete("/events/{event_id}")
def delete_event(event_id: int):
    conn = get_db()
    conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()
    return {"status": "ok"}