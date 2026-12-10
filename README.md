# LiveCase.ai

LiveCase.ai is a React-based classroom case platform with a Flask API, Socket.IO live sessions, SQLite persistence, and Groq-powered case generation.

## Deployed services

- Frontend: `https://internship-kivp.onrender.com/LiveCase.ai.html`
- Backend: `https://internship1-4e5c.onrender.com`

Set these backend environment variables in the hosting dashboard:

- `FRONTEND_URL=https://internship-kivp.onrender.com`
- `FRONTEND_BASE_URL=https://internship-kivp.onrender.com`
- `GROQ_API_KEY=<your Groq API key>`

`GROQ_MODEL` defaults to `openai/gpt-oss-20b`. Retired Groq model IDs are mapped to their recommended replacements.

## Run locally

Install the backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Create `backend/.env` with a Groq API key and local frontend origin:

```text
GROQ_API_KEY=<your Groq API key>
FRONTEND_URL=http://localhost:5174
FRONTEND_BASE_URL=http://localhost:5174
```

Start the backend and frontend in separate terminals:

```powershell
Set-Location backend
..\.venv\Scripts\python.exe app.py
```

```powershell
Set-Location frontend
npm install
npm run dev
```

Open `http://localhost:5174/LiveCase.ai.html`. The frontend uses the local backend on localhost and the deployed backend on the hosted site.

## Useful checks

- Backend health: `https://internship1-4e5c.onrender.com/api/health`
- Local backend health: `http://127.0.0.1:5050/api/health`
