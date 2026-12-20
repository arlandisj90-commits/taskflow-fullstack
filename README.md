# TaskFlow — Full-Stack Task Manager

A responsive task management application demonstrating full-stack development and REST API integration.

## Features
- Create and view tasks
- Complete and uncomplete tasks
- Delete tasks
- Persistent SQLite storage
- Responsive React interface
- API error handling

## Technology Stack
- React and JavaScript
- Python and FastAPI
- SQLite
- HTML and CSS
- Vite
- Git

## Project Structure
- frontend/ — React application
- main.py — FastAPI backend
- test_backend.py — Backend tests

## Run the Application

Start the backend from the project root:

    .\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000

Start the frontend in another terminal:

    cd frontend
    npm run dev

Open http://localhost:5173

## API Documentation
http://127.0.0.1:8000/docs

## Run Backend Tests

    .\.venv\Scripts\python.exe .\test_backend.py

## Database
SQLite provides persistent task storage.

## Status
Working prototype — portfolio project.

## Application Preview

![TaskFlow application screenshot](taskflow.jpeg)
