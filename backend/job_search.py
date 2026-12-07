"""Simple semantic search and ranking for the internship listings index."""
from datetime import date

from simple_rag import cosine_similarity, embed_text


def split_words(text):
    """Turn a comma-separated preference field into lower-case words/phrases."""
    return [item.strip().lower() for item in (text or "").split(",") if item.strip()]


def listing_text(listing):
    return f"{listing.role} at {listing.company}. {listing.description}. Skills: {', '.join(listing.required_skills)}"


def rank_listings(listings, query, preferences, location=None, graduation_year=None, minimum_stipend=None, limit=5):
    """Rank in Python: 60 semantic + 25 skills + 15 preferences = 100 points."""
    query_embedding = embed_text(query)
    user_skills = set(split_words(preferences.skills if preferences else ""))
    preferred_roles = split_words(preferences.preferred_roles if preferences else "")
    preferred_locations = split_words(preferences.preferred_locations if preferences else "")
    saved_minimum = preferences.minimum_stipend if preferences else None
    results = []

    for listing in listings:
        if listing.deadline and listing.deadline < date.today():
            continue
        # These filters are applied only when the user explicitly asks for them.
        if location and location.lower() not in listing.location.lower():
            continue
        if graduation_year and listing.graduation_year and listing.graduation_year != graduation_year:
            continue
        if minimum_stipend and listing.stipend < minimum_stipend:
            continue
        if not listing.embedding:
            continue

        semantic_points = max(0, cosine_similarity(query_embedding, listing.embedding)) * 60
        required_skills = {skill.lower() for skill in listing.required_skills}
        matching_skills = sorted(user_skills.intersection(required_skills))
        skill_points = (len(matching_skills) / len(required_skills) * 25) if required_skills else 0
        preference_points = 0
        if any(role in listing.role.lower() for role in preferred_roles):
            preference_points += 5
        if any(place in listing.location.lower() for place in preferred_locations):
            preference_points += 5
        if saved_minimum is not None and listing.stipend >= saved_minimum:
            preference_points += 5

        score = round(min(100, semantic_points + skill_points + preference_points))
        explanation = f"{round(semantic_points)} semantic points, {round(skill_points)} skill points, and {round(preference_points)} preference points."
        results.append({"listing": listing, "match_score": score, "matching_skills": matching_skills, "explanation": explanation})

    return sorted(results, key=lambda item: item["match_score"], reverse=True)[:limit]


def listing_to_dict(result):
    listing = result["listing"]
    return {
        "id": listing.id, "company": listing.company, "role": listing.role,
        "description": listing.description, "required_skills": listing.required_skills,
        "location": listing.location, "graduation_year": listing.graduation_year,
        "stipend": listing.stipend, "deadline": listing.deadline.isoformat() if listing.deadline else None,
        "is_demo_data": listing.is_demo_data, "match_score": result["match_score"],
        "matching_skills": result["matching_skills"], "explanation": result["explanation"],
    }
