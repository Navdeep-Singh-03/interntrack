"""Offline tests: no Gemini key and no database are needed."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.append(str(Path(__file__).resolve().parents[1]))

import agent
import job_search


def listing(name, skills, embedding, year=2028, location="Bengaluru", stipend=50000):
    return SimpleNamespace(id=1, company=name, role="Backend Engineering Intern", description="Demo", required_skills=skills,
                           embedding=embedding, deadline=None, graduation_year=year, location=location, stipend=stipend, is_demo_data=True)


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.original_embed = job_search.embed_text
        job_search.embed_text = lambda text: [1, 0]

    def tearDown(self):
        job_search.embed_text = self.original_embed

    def test_semantic_and_skill_ranking(self):
        preferences = SimpleNamespace(skills="python, fastapi", preferred_roles="backend", preferred_locations="Bengaluru", minimum_stipend=30000)
        strong = listing("Strong Match", ["python", "fastapi"], [1, 0])
        weak = listing("Weak Match", ["react"], [0, 1])
        results = job_search.rank_listings([weak, strong], "backend python", preferences)
        self.assertEqual(results[0]["listing"].company, "Strong Match")
        self.assertEqual(results[0]["matching_skills"], ["fastapi", "python"])

    def test_explicit_graduation_and_location_filter(self):
        preferences = SimpleNamespace(skills="", preferred_roles="", preferred_locations="", minimum_stipend=None)
        allowed = listing("Allowed", ["python"], [1, 0], year=2028, location="Remote")
        blocked = listing("Blocked", ["python"], [1, 0], year=2027, location="Bengaluru")
        results = job_search.rank_listings([allowed, blocked], "python", preferences, location="Remote", graduation_year=2028)
        self.assertEqual([result["listing"].company for result in results], ["Allowed"])


class AgentSafetyTests(unittest.TestCase):
    def test_only_declared_tool_names_are_available(self):
        names = [item.name for item in agent.TOOLS[0].function_declarations]
        self.assertEqual(names, ["search_jobs", "get_user_profile", "get_tracked_applications", "save_job_to_tracker"])

    def test_unknown_tool_is_rejected(self):
        self.assertEqual(agent.execute_tool("not_a_tool", {}, None, None), {"error": "Unknown tool requested."})


if __name__ == "__main__":
    unittest.main()
