"""Create 120 clearly labelled synthetic internship listings with Gemini embeddings.

Run manually: python seed_demo_jobs.py
This script never runs when FastAPI starts.
"""
from datetime import date, timedelta
import time

from database import Base, SessionLocal, engine
from models import InternshipListing
from simple_rag import embed_many

Base.metadata.create_all(bind=engine)

COMPANIES = ["BlueOrbit", "CloudCraft", "PixelMint", "DataNest", "CodeHarbor", "NovaStack", "ByteBridge", "LoopWorks", "SignalLabs", "Northstar Tech"]
ROLES = [
    ("Backend Engineering Intern", ["python", "fastapi", "postgresql", "rest api"]),
    ("Frontend Engineering Intern", ["javascript", "react", "css", "html"]),
    ("Full Stack Engineering Intern", ["react", "python", "fastapi", "postgresql"]),
    ("Machine Learning Intern", ["python", "scikit-learn", "pandas", "machine learning"]),
    ("Data Engineering Intern", ["python", "sql", "postgresql", "etl"]),
    ("DevOps Engineering Intern", ["docker", "linux", "github actions", "aws"]),
]
LOCATIONS = ["Bengaluru", "Gurugram", "Hyderabad", "Pune", "Remote"]


def make_jobs():
    jobs = []
    for index in range(120):
        company = COMPANIES[index % len(COMPANIES)]
        role, skills = ROLES[index % len(ROLES)]
        location = LOCATIONS[index % len(LOCATIONS)]
        graduation_year = 2027 if index % 4 == 0 else 2028
        stipend = 25000 + (index % 6) * 10000
        description = (
            f"DEMO DATA: {company} is hiring a {role} in {location}. "
            f"You will work with mentors on production-style projects involving {', '.join(skills)}. "
            f"This synthetic listing is for InternTrack semantic-search practice."
        )
        jobs.append({"company": company, "role": role, "description": description, "required_skills": skills,
                     "location": location, "graduation_year": graduation_year, "stipend": stipend,
                     "deadline": date.today() + timedelta(days=20 + index), "is_demo_data": True})
    return jobs


def seed():
    db = SessionLocal()
    try:
        if db.query(InternshipListing).filter(InternshipListing.is_demo_data.is_(True)).first():
            print("Demo listings already exist. Nothing was changed.")
            return
        jobs = make_jobs()
        texts = [f"{job['role']}. {job['description']}. Skills: {', '.join(job['required_skills'])}" for job in jobs]
        embeddings = []
        for start in range(0, len(texts), 20):
            # Gemini's free tier allows 100 embedding inputs per minute.
            # Pause before the final 40 jobs so this 120-job demo seed stays below it.
            if start == 80:
                print("Pausing 65 seconds to stay within Gemini's free embedding limit...")
                time.sleep(65)
            embeddings.extend(embed_many(texts[start:start + 20]))
        for job, embedding in zip(jobs, embeddings):
            db.add(InternshipListing(**job, embedding=embedding))
        db.commit()
        print(f"Seeded {len(jobs)} synthetic internship listings.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
