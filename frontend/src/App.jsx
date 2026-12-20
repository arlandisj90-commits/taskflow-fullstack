import { useEffect, useState } from 'react'
import './App.css'

const API = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

function App() {
  const [tasks, setTasks] = useState([])
  const [title, setTitle] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function loadTasks() {
    try {
      setError('')
      const response = await fetch(`${API}/tasks`)
      if (!response.ok) throw new Error('Could not load tasks.')
      setTasks(await response.json())
    } catch (err) {
      setError(err.message || 'Unable to connect to the server.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadTasks()
  }, [])

  async function addTask(event) {
    event.preventDefault()
    const cleanTitle = title.trim()
    if (!cleanTitle || saving) return

    try {
      setSaving(true)
      setError('')
      const response = await fetch(`${API}/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: cleanTitle }),
      })
      if (!response.ok) throw new Error('Could not create task.')
      const newTask = await response.json()
      setTasks(current => [...current, newTask])
      setTitle('')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  async function toggleTask(task) {
    try {
      setError('')
      const response = await fetch(`${API}/tasks/${task.id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ completed: !task.completed }),
      })
      if (!response.ok) throw new Error('Could not update task.')
      const updatedTask = await response.json()
      setTasks(current =>
        current.map(item => item.id === task.id ? updatedTask : item)
      )
    } catch (err) {
      setError(err.message)
    }
  }

  async function deleteTask(id) {
    try {
      setError('')
      const response = await fetch(`${API}/tasks/${id}`, {
        method: 'DELETE',
      })
      if (!response.ok) throw new Error('Could not delete task.')
      setTasks(current => current.filter(task => task.id !== id))
    } catch (err) {
      setError(err.message)
    }
  }

  const completedCount = tasks.filter(task => task.completed).length
  const remainingCount = tasks.length - completedCount

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">TaskFlow<span>.</span></a>
        <span className="topbar-label">PERSONAL WORKSPACE</span>
      </header>

      <section className="dashboard">
        <div className="intro">
          <p className="eyebrow">YOUR WORKSPACE</p>
          <h1>Make today <span>count.</span></h1>
          <p className="subtitle">Keep your priorities clear and your progress moving.</p>
        </div>

        <div className="stats">
          <div className="stat-card">
            <span className="stat-label">TOTAL TASKS</span>
            <strong>{tasks.length}</strong>
          </div>
          <div className="stat-card">
            <span className="stat-label">REMAINING</span>
            <strong>{remainingCount}</strong>
          </div>
          <div className="stat-card">
            <span className="stat-label">COMPLETED</span>
            <strong>{completedCount}</strong>
          </div>
        </div>

        <section className="task-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">STAY ON TRACK</p>
              <h2>Your tasks</h2>
            </div>
            <span className="task-count">{tasks.length} total</span>
          </div>

          <form className="add-form" onSubmit={addTask}>
            <input
              value={title}
              onChange={event => setTitle(event.target.value)}
              placeholder="What needs to get done?"
              maxLength={200}
              aria-label="New task"
            />
            <button type="submit" disabled={!title.trim() || saving}>
              {saving ? 'Adding...' : 'Add task'}
            </button>
          </form>

          {error && (
            <div className="error-message" role="alert">
              {error}
              <button type="button" onClick={loadTasks}>Retry</button>
            </div>
          )}

          {loading ? (
            <p className="empty-state">Loading your tasks...</p>
          ) : tasks.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">✓</div>
              <h3>Nothing on your list yet</h3>
              <p>Add your first task above and get moving.</p>
            </div>
          ) : (
            <ul className="task-list">
              {tasks.map(task => (
                <li className={`task-item ${task.completed ? 'is-complete' : ''}`} key={task.id}>
                  <label className="task-label">
                    <input
                      type="checkbox"
                      checked={Boolean(task.completed)}
                      onChange={() => toggleTask(task)}
                    />
                    <span className="custom-check" aria-hidden="true"></span>
                    <span className="task-title">{task.title}</span>
                  </label>
                  <button
                    className="delete-button"
                    type="button"
                    onClick={() => deleteTask(task.id)}
                    aria-label={`Delete ${task.title}`}
                  >
                    Delete
                  </button>
                </li>
              ))}
            </ul>
          )}

          <div className="panel-footer">
            <span>{remainingCount} tasks left to complete</span>
            <button type="button" onClick={loadTasks}>Refresh list ↻</button>
          </div>
        </section>

        <footer className="footer">
          <span>TaskFlow</span>
          <span>Built with React, FastAPI & SQLite</span>
        </footer>
      </section>
    </main>
  )
}

export default App
