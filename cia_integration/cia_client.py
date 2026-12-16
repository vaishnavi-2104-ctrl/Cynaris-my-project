"""
CIA (Career Intelligence Assistant) HTTP Client.

Supports two modes:
  - mock:  Returns realistic demo data. No external calls. Clearly labelled.
  - live:  Calls the configured CIA API endpoint.

The module is structured so that swapping from mock to live requires
only setting CIA_MODE=live and providing a valid CIA_API_KEY in .env.
No code changes needed.
"""

import logging
import requests
from requests.exceptions import ConnectionError, Timeout, RequestException
from config import settings

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------ #
#  Mock Data
# ------------------------------------------------------------------ #

MOCK_CAREER_PATHS = [
    {
        "id": "cp_001",
        "title": "AI/ML Engineer",
        "industry": "Technology",
        "demand_level": "Very High",
        "avg_salary_usd": 120000,
        "growth_rate_pct": 35,
        "required_skills": ["Python", "PyTorch", "MLOps", "Statistics", "Git"],
        "entry_level": True,
    },
    {
        "id": "cp_002",
        "title": "Data Scientist",
        "industry": "Technology / Finance / Healthcare",
        "demand_level": "High",
        "avg_salary_usd": 105000,
        "growth_rate_pct": 28,
        "required_skills": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas"],
        "entry_level": True,
    },
    {
        "id": "cp_003",
        "title": "Python Developer",
        "industry": "Technology",
        "demand_level": "High",
        "avg_salary_usd": 95000,
        "growth_rate_pct": 22,
        "required_skills": ["Python", "FastAPI", "SQL", "Docker", "Git"],
        "entry_level": True,
    },
    {
        "id": "cp_004",
        "title": "DevOps / MLOps Engineer",
        "industry": "Technology",
        "demand_level": "Very High",
        "avg_salary_usd": 115000,
        "growth_rate_pct": 30,
        "required_skills": ["Docker", "Kubernetes", "CI/CD", "Linux", "Cloud"],
        "entry_level": False,
    },
]

MOCK_SKILL_GAPS = {
    "ai_ml": {
        "gap_areas": ["MLOps & deployment", "Large Language Models", "Cloud AI services"],
        "recommendations": [
            "Take an MLOps course (e.g., DeepLearning.AI MLOps Specialization)",
            "Build a project using Hugging Face Transformers",
            "Learn AWS SageMaker or Google Vertex AI basics",
        ],
    },
    "python_dev": {
        "gap_areas": ["Async programming", "API security", "Containerisation"],
        "recommendations": [
            "Study asyncio and async FastAPI endpoints",
            "Learn OAuth2 and JWT authentication",
            "Build and deploy a Dockerised application",
        ],
    },
}

MOCK_INTERNSHIPS = [
    {
        "company": "TechCorp AI Labs",
        "role": "ML Engineering Intern",
        "duration": "3 months",
        "skills_required": ["Python", "PyTorch", "Git"],
        "application_tips": "Submit by end of month. Include GitHub portfolio link.",
    },
    {
        "company": "DataFirst Analytics",
        "role": "Data Science Intern",
        "duration": "6 months",
        "skills_required": ["Python", "SQL", "Pandas", "Statistics"],
        "application_tips": "Kaggle competition experience is a strong differentiator.",
    },
]


# ------------------------------------------------------------------ #
#  Client Class
# ------------------------------------------------------------------ #

class CIAClient:
    """
    HTTP client for the CIA (Career Intelligence Assistant) service.
    Mode is controlled by CIA_MODE environment variable.
    """

    def __init__(self):
        self.mode = settings.cia_mode.lower()
        self.base_url = settings.cia_api_base_url.rstrip("/")
        self.api_key = settings.cia_api_key
        self.timeout = settings.cia_api_timeout
        self._session = requests.Session()
        self._session.headers.update({
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}" if self.api_key else "",
        })

    # ------------------------------------------------------------------ #
    #  Status
    # ------------------------------------------------------------------ #

    def get_status(self) -> dict:
        if self.mode == "mock":
            return {
                "mode": "mock",
                "status": "demo",
                "message": (
                    "CIA integration is running in MOCK/DEMO mode. "
                    "All career data is simulated. "
                    "To connect to a real CIA service, set CIA_MODE=live "
                    "and CIA_API_KEY in your .env file."
                ),
            }
        return self._live_health_check()

    def _live_health_check(self) -> dict:
        try:
            resp = self._session.get(f"{self.base_url}/health", timeout=5)
            resp.raise_for_status()
            return {"mode": "live", "status": "online", "message": "CIA API is reachable"}
        except (ConnectionError, Timeout):
            return {"mode": "live", "status": "offline",
                    "message": f"Cannot reach CIA API at {self.base_url}"}
        except RequestException as exc:
            return {"mode": "live", "status": "error", "message": str(exc)}

    # ------------------------------------------------------------------ #
    #  Career Paths
    # ------------------------------------------------------------------ #

    def get_career_paths(self, filters: dict = None) -> dict:
        if self.mode == "mock":
            paths = MOCK_CAREER_PATHS
            if filters and filters.get("entry_level"):
                paths = [p for p in paths if p.get("entry_level")]
            return {"success": True, "data": paths, "mode": "mock", "count": len(paths)}
        return self._live_request("GET", "/career-paths", params=filters or {})

    # ------------------------------------------------------------------ #
    #  Skill Gap Analysis
    # ------------------------------------------------------------------ #

    def get_skill_gap(self, current_skills: list[str], target_role: str) -> dict:
        if self.mode == "mock":
            role_key = "ai_ml" if "ml" in target_role.lower() or "ai" in target_role.lower() else "python_dev"
            gap_data = MOCK_SKILL_GAPS.get(role_key, MOCK_SKILL_GAPS["ai_ml"])
            return {
                "success": True,
                "data": {
                    "target_role": target_role,
                    "current_skills": current_skills,
                    "gap_areas": gap_data["gap_areas"],
                    "recommendations": gap_data["recommendations"],
                },
                "mode": "mock",
            }
        return self._live_request("POST", "/skill-gap", json={
            "current_skills": current_skills,
            "target_role": target_role,
        })

    # ------------------------------------------------------------------ #
    #  Internship Listings
    # ------------------------------------------------------------------ #

    def get_internships(self, role_filter: str = None) -> dict:
        if self.mode == "mock":
            internships = MOCK_INTERNSHIPS
            if role_filter:
                internships = [i for i in internships
                               if role_filter.lower() in i["role"].lower()]
            return {"success": True, "data": internships, "mode": "mock", "count": len(internships)}
        return self._live_request("GET", "/internships", params={"role": role_filter} if role_filter else {})

    # ------------------------------------------------------------------ #
    #  Resume Analysis
    # ------------------------------------------------------------------ #

    def analyze_resume_text(self, resume_text: str, target_role: str = "AI/ML Engineer") -> dict:
        if self.mode == "mock":
            return {
                "success": True,
                "mode": "mock",
                "data": {
                    "overall_score": 72,
                    "target_role": target_role,
                    "strengths": ["Technical skills listed", "Project experience present"],
                    "improvements": [
                        "Add quantifiable achievements (e.g. 'Improved accuracy by 15%')",
                        "Include GitHub/LinkedIn URLs",
                        "Use stronger action verbs",
                        "Tailor keywords to job descriptions",
                    ],
                    "missing_keywords": ["MLOps", "Docker", "FastAPI", "deployment"],
                },
            }
        return self._live_request("POST", "/resume/analyze", json={
            "resume_text": resume_text,
            "target_role": target_role,
        })

    # ------------------------------------------------------------------ #
    #  Live HTTP helper
    # ------------------------------------------------------------------ #

    def _live_request(self, method: str, endpoint: str, **kwargs) -> dict:
        try:
            resp = self._session.request(
                method,
                f"{self.base_url}{endpoint}",
                timeout=self.timeout,
                **kwargs,
            )
            resp.raise_for_status()
            return {"success": True, "data": resp.json(), "mode": "live"}
        except (ConnectionError, Timeout):
            return {"success": False, "error": f"Cannot reach CIA API at {self.base_url}", "mode": "live"}
        except requests.exceptions.HTTPError as exc:
            return {"success": False, "error": f"CIA API error {exc.response.status_code}: {exc}", "mode": "live"}
        except RequestException as exc:
            return {"success": False, "error": str(exc), "mode": "live"}
