"""Manual evaluation for the seeded demo index. Run after seed_demo_jobs.py."""
from database import SessionLocal
from job_search import rank_listings
from models import InternshipListing

TEST_QUERIES = [
    {"query": "Python FastAPI backend development", "skills": {"python", "fastapi"}},
    {"query": "React JavaScript frontend internship", "skills": {"react", "javascript"}},
    {"query": "machine learning with scikit-learn", "skills": {"machine learning", "scikit-learn"}},
    {"query": "data ETL using SQL", "skills": {"sql", "etl"}},
    {"query": "DevOps Docker and Linux", "skills": {"docker", "linux"}},
    {"query": "full stack React PostgreSQL", "skills": {"react", "postgresql"}},
    {"query": "FastAPI internships for 2028 graduates", "skills": {"fastapi"}, "graduation_year": 2028},
    {"query": "remote Python jobs", "skills": {"python"}, "location": "Remote"},
    {"query": "Bengaluru frontend internship", "skills": {"react"}, "location": "Bengaluru"},
    {"query": "PostgreSQL backend internship", "skills": {"postgresql"}},
]


def evaluate():
    db = SessionLocal()
    try:
        listings = db.query(InternshipListing).all()
        if not listings:
            print("No listings found. Run seed_demo_jobs.py first.")
            return
        precision_scores, recall_scores, eligibility_scores = [], [], []
        for test in TEST_QUERIES:
            results = rank_listings(listings, test["query"], None, test.get("location"), test.get("graduation_year"), limit=5)
            returned = [result["listing"] for result in results]
            relevant_all = [listing for listing in listings if test["skills"].intersection({skill.lower() for skill in listing.required_skills})]
            relevant_returned = [listing for listing in returned if test["skills"].intersection({skill.lower() for skill in listing.required_skills})]
            precision_scores.append(len(relevant_returned) / 5)
            recall_scores.append(len(relevant_returned) / len(relevant_all))
            eligible = all((not test.get("graduation_year") or job.graduation_year == test["graduation_year"]) and
                           (not test.get("location") or test["location"].lower() in job.location.lower()) for job in returned)
            eligibility_scores.append(eligible)
        print(f"Precision@5: {sum(precision_scores) / len(precision_scores):.3f}")
        print(f"Recall@5: {sum(recall_scores) / len(recall_scores):.3f}")
        print(f"Eligibility constraints satisfied: {sum(eligibility_scores)}/{len(eligibility_scores)}")
    finally:
        db.close()


if __name__ == "__main__":
    evaluate()
