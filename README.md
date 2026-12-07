# InternTrack

InternTrack is a full-stack internship tracker. I built it to keep internship applications in one place and added a few AI features to make job searching more useful.

## Live project

- App: https://interntrack-umber.vercel.app
- API documentation: https://interntrack-gbx7.onrender.com/docs

The backend is hosted on Render's free tier. If it has been inactive, the first request can take around a minute while it starts again.

## What it can do

- Create an account and log in securely with JWT authentication
- Add, edit, delete, search, and filter internship applications
- See dashboard counts for each application status
- Save profile notes and check how well they match a pasted job description
- Save preferences such as skills, graduation year, preferred roles, locations, and minimum stipend
- Search 120 demo internship listings using semantic search
- Rank listings using meaning similarity, matching skills, and saved preferences
- Chat with an AI assistant to search jobs, view preferences, view tracked applications, and save a job to the tracker
- Clear chat history without deleting preferences

## Tech used

- Frontend: React, Vite, JavaScript, CSS, and `fetch()`
- Backend: FastAPI, SQLAlchemy, PostgreSQL, Pydantic, JWT, and bcrypt
- AI: Google Gemini API
- Deployment: Vercel (frontend), Render (backend), and Neon PostgreSQL

## Folder structure

```text
InternTrack/
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── job_search.py
│   ├── simple_rag.py
│   ├── models.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── Dashboard.jsx
│       ├── DiscoverInternships.jsx
│       ├── InternshipAgent.jsx
│       └── api.js
└── AI_FEATURES_GUIDE.md
```

## Run it locally

### 1. Start PostgreSQL

Create a PostgreSQL database named `interntrack` first.

### 2. Set up the backend

Create `backend/.env` with your own values:

```env
DATABASE_URL=postgresql://your_username@localhost:5432/interntrack
SECRET_KEY=replace_this_with_a_long_random_string
ACCESS_TOKEN_EXPIRE_MINUTES=60
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Then run:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed_demo_jobs.py
python -m uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### 3. Start the frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL Vite prints in the terminal, usually `http://localhost:5173`.

## How the AI parts work

The job-fit checker uses a simple RAG flow. It turns the user's saved notes and the pasted job description into embeddings, finds the most relevant note snippets, and asks Gemini for a match score and suggestions.

For internship search, each result gets a score out of 100:

- up to 60 points for semantic similarity
- up to 25 points for matching skills
- up to 15 points for matching saved preferences

The chat assistant can call four simple backend tools: search listings, read the user's preferences, read tracked applications, and save a listing. Only the latest 10 messages are sent back to Gemini, so the conversation stays small and predictable.

There is a more detailed explanation, including interview questions and answers, in [AI_FEATURES_GUIDE.md](AI_FEATURES_GUIDE.md).

## Useful commands

Run the offline AI feature tests:

```bash
cd backend
source .venv/bin/activate
python -m unittest discover -s tests -v
```

Run the small search evaluation script:

```bash
cd backend
source .venv/bin/activate
python evaluate_search.py
```

## Notes

- The 120 internship listings are synthetic demo data made for this project.
- Embeddings are stored as JSON and compared in Python. I did not use a vector database to keep the project easier to understand.
- `.env` files are ignored by Git, so API keys and database credentials are not pushed to GitHub.
