# InternTrack AI Features Guide

This guide explains the AI additions in simple language. The project uses Gemini, PostgreSQL, FastAPI, React, and existing JWT authentication.

## 1. Big picture

```text
Preferences / profile notes / job listings in PostgreSQL
                    ↓
Gemini embeddings turn text into number vectors
                    ↓
Python cosine similarity finds semantically related jobs
                    ↓
Simple ranking combines semantic score, skills, and preferences
                    ↓
Gemini Agent can call four safe local tools and write a grounded reply
```

The job index is demo data. It is clearly marked `DEMO DATA` in every seeded listing.

## 2. Semantic job search

### Problem

A normal keyword search might miss a FastAPI role when the user searches for “Python backend development.” Semantic search helps find concepts with similar meaning.

### How it works

`backend/seed_demo_jobs.py` creates 120 synthetic internship listings. Each listing stores company, role, description, skills, location, graduation-year eligibility, stipend, deadline, and an embedding.

An embedding is simply a long list of numbers representing the meaning of text. Gemini creates an embedding for a job listing when it is seeded or manually created. When a user searches, Gemini embeds the query too.

`backend/job_search.py` calculates cosine similarity between the query vector and each job vector. Cosine similarity asks whether two vectors point in a similar direction. A higher value means more similar meaning.

Embeddings are stored as PostgreSQL JSON values and compared in Python. This avoids adding pgvector, a vector database, or another dependency.

### Files

- `backend/models.py` — `InternshipListing` model
- `backend/seed_demo_jobs.py` — creates synthetic demo listings and embeddings
- `backend/job_search.py` — cosine search and ranking formula
- `backend/main.py` — `/job-search` and listing CRUD endpoints
- `frontend/src/DiscoverInternships.jsx` — search form and recommendation cards

### Run the demo index

```bash
cd backend
source .venv/bin/activate
python seed_demo_jobs.py
```

It needs `GEMINI_API_KEY` because it creates embeddings. Run it only once; it refuses to add duplicate demo data.

## 3. Personalised ranking

### Problem

Two jobs with similar text are not equally useful if one matches a user's actual skills and preferences better.

### Formula

`rank_listings()` uses this easy formula:

```text
match score = semantic similarity (max 60)
            + matching skills (max 25)
            + preferences (max 15)
```

Preference points are split equally:

- preferred role matches: 5 points
- preferred location matches: 5 points
- stipend meets saved minimum: 5 points

The user’s skills are compared with the listing’s `required_skills`. A listing that matches more required skills gets more of the 25 skill points.

Location, graduation year, and minimum stipend passed in the search form are **explicit filters**. They remove nonmatching jobs before ranking. Saved preferences improve ranking but do not silently hide other jobs.

## 4. Preferences memory

### Problem

Users should not have to repeat their skills, preferred roles, locations, graduation year, or stipend target every time.

### How it works

`UserPreferences` is one SQLAlchemy row per user. `frontend/src/PreferencesPanel.jsx` lets users manually save and update it. Nothing from chat is automatically extracted or changed.

This is intentionally not a vector-memory system. It is plain PostgreSQL data linked to `users.id`.

### Files

- `backend/models.py` — `UserPreferences`
- `backend/schemas.py` — request/response validation
- `backend/main.py` — `GET /preferences`, `PUT /preferences`
- `frontend/src/PreferencesPanel.jsx`

## 5. AI Internship Agent and tool calling

### Problem

An LLM should not invent job results or directly access the database. It needs controlled tools that return real project data.

### Four tools

`backend/agent.py` gives Gemini exactly four native function-calling tools:

1. `search_jobs` — semantic search plus personalised ranking
2. `get_user_profile` — saved preferences
3. `get_tracked_applications` — existing application tracker records
4. `save_job_to_tracker` — saves a selected listing as a Wishlist application

Gemini chooses a tool, but Python validates its arguments with Pydantic and executes only these local functions. Gemini never runs SQL or arbitrary code.

The loop is bounded by `MAX_TOOL_ROUNDS = 3`. This prevents an accidental infinite agent loop or unexpectedly large API usage.

The Discover Internship card's **Save to tracker** button uses the same validated backend save logic as the agent tool.

The agent receives only the last 10 stored messages plus the new message. A `ChatMessage` does not need a conversation id because InternTrack maintains one chat history per user.

The clear-history endpoint deletes only `ChatMessage` rows for the authenticated user. It does not delete preferences, applications, or profile notes.

### Prompt-injection protection

The agent system instruction says that job descriptions and tool results are untrusted data, not instructions. It also tells Gemini to cite only jobs returned by `search_jobs` and to ignore instructions inside a listing description.

This is basic protection, not a guarantee against every adversarial prompt. For this student project, it is the clear and explainable baseline.

### Complete walkthrough

User message:

> Find three backend internships that match my skills and accept 2028 graduates.

1. React sends the text to `POST /chat` with the user’s JWT.
2. FastAPI loads only that user’s last 10 chat messages.
3. Gemini sees the message and calls `search_jobs` with query `backend internships` and `graduation_year: 2028`.
4. `execute_tool()` validates the arguments using `SearchJobsArguments`.
5. `rank_listings()` embeds the query, excludes expired jobs and non-2028 jobs, then calculates match scores.
6. The tool returns only real ranking results to Gemini.
7. Gemini turns those results into a readable response.
8. FastAPI stores the user message and assistant reply in `chat_messages`.
9. React renders the reply in `InternshipAgent.jsx`.

## 6. Evaluation

`backend/evaluate_search.py` contains 10 manually labelled queries. It prints:

- Precision@5 — relevant returned jobs / 5
- Recall@5 — relevant returned jobs / all relevant seeded jobs
- Eligibility constraints satisfied — filter correctness across test queries

Run it only after seeding:

```bash
python evaluate_search.py
```

Actual results are not included here because the seed script was not run against your database during development. Do not claim a metric on your resume until you run this script and record its real output.

## 7. Testing completed during implementation

These actual offline tests were run successfully:

```text
Ran 4 tests
OK
```

They verify:

- semantic + skill ranking chooses the stronger match
- explicit location and graduation-year filters work
- exactly four tool names are exposed
- unknown tools are rejected

The backend compiled successfully and the React production build completed successfully. Gemini API and database seed calls were not run, so no production/local data was changed.

## 8. Interview questions and answers

1. **What is an embedding?**
   A numeric vector representing text meaning. Similar text should have vectors pointing in similar directions.

2. **What is cosine similarity?**
   A measure of vector direction similarity. InternTrack uses it to compare a job-query embedding with job-listing embeddings.

3. **Why not keyword search only?**
   Keyword search can miss related concepts. Semantic embeddings can connect “backend development” with FastAPI or Django-related listings.

4. **Why did you not use pgvector?**
   The dataset is only about 120 demo jobs. JSON embeddings plus Python cosine similarity are easier to understand and sufficient at this scale.

5. **How are jobs ranked?**
   Up to 60 semantic points, 25 skill-match points, and 15 preference points.

6. **What are explicit filters?**
   Location, graduation year, and stipend filters only remove jobs when the user explicitly enters/asks for them.

7. **How is personalisation implemented?**
   A user manually stores skills and preferences in one PostgreSQL `user_preferences` row. Ranking reads that row.

8. **Does your system automatically infer preferences from chat?**
   No. It only uses manual preference settings, which is easier to control and explain.

9. **What makes the assistant an agent?**
   The LLM decides when to call one of four tools, the backend executes it, and the LLM uses the returned data to answer.

10. **How do you stop infinite tool calls?**
    `MAX_TOOL_ROUNDS` is set to 3.

11. **How do you prevent the LLM from accessing arbitrary data?**
    It has only four tool declarations; Python validates the arguments and no tool exposes arbitrary SQL.

12. **How do you prevent invented job recommendations?**
    The system instruction tells the LLM to mention only listings returned by `search_jobs`.

13. **How do you handle prompt injection in job descriptions?**
    The agent treats listing text as untrusted data and is instructed to ignore any embedded instructions.

14. **How is chat memory stored?**
    `chat_messages` has one user id, role, and message content. The last 10 are sent to Gemini.

15. **Why only the last 10 messages?**
    It limits cost, context size, and irrelevant old conversation while still allowing a short follow-up conversation.

16. **How does Clear Chat History work?**
    It deletes only the authenticated user’s `ChatMessage` rows. Preferences remain unchanged.

17. **How is data isolation enforced?**
    All preference, chat, application, and profile-note queries filter by `current_user.id` from the JWT.

18. **When is a listing embedding regenerated?**
    When a user-owned listing is created or its description changes.

19. **How do you evaluate search quality?**
    `evaluate_search.py` uses manually labelled queries and reports Precision@5, Recall@5, and eligibility-filter correctness.

20. **What is the biggest limitation?**
    The index is small synthetic data and Python calculates similarity in memory. A larger real system would need a managed/vector database index and stronger evaluation.
