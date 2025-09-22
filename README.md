# Electricity App

Manage class timetables and simulate power ON/OFF during class hours.

## Features
- Create, read, update, delete classes
- Add multiple schedules per class (day-of-week, start/end time)
- Compute power state for a class at a given timestamp
- Enhanced frontend: tabs (Manage/Simulation), validation, daily timeline view, live clock, time slider with autoplay

## Stack
- Backend: Python FastAPI, SQLAlchemy, SQLite
- Frontend: Vanilla HTML/CSS/JS

## Prerequisites
- Python 3.10+
- Windows PowerShell (commands below use Windows paths)

## Backend Setup
1) Create and activate virtual environment
```
python -m venv .venv
.\.venv\Scripts\activate
```

2) Install dependencies
```
pip install -r backend\requirements.txt
```

3) Run the API
```
uvicorn backend.main:app --reload
```
- API base: `http://127.0.0.1:8000`
- Docs: `http://127.0.0.1:8000/docs`

## Frontend Setup
Option A) Open the file directly
- Open `frontend/index.html` in your browser

Option B) Serve the folder (recommended for some browsers)
```
python -m http.server -d frontend 5173
```
Then open `http://127.0.0.1:5173`

Ensure the backend is running so the frontend can load/save data.

## Usage
### Manage tab
- Create a class with name/description
- Add schedules: day-of-week, start time, end time (24h format)
- Validation ensures each schedule end time is after start time
- Save to create/update; edit/delete from the list

### Simulation tab
- Select a class
- Choose a specific day (or Auto) and date/time
- Use the time slider to scrub through the day; the red line shows the current minute; green bars show ON intervals
- Click Play to animate through the day in 5-minute steps
- Status updates with Power ON/OFF for the chosen moment

## API Summary
- POST `/classes`
- GET `/classes`
- GET `/classes/{id}`
- PUT `/classes/{id}`
- DELETE `/classes/{id}`
- POST `/classes/{id}/schedules`
- PUT `/schedules/{id}`
- DELETE `/schedules/{id}`
- GET `/power_state?class_id={id}&timestamp={iso8601}`

Notes:
- Days: 0=Mon ... 6=Sun
- Time format: `HH:MM[:SS]` (24h)
- If `timestamp` is omitted in `/power_state`, server uses current time
