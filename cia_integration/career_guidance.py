"""
Career Guidance Service — high-level service layer combining
CIA integration, tool calling, and AI-generated guidance.
Used by both the FastAPI routes and the Streamlit frontend.
"""

from typing import Optional
from .cia_adapter import CIAAdapter


class CareerGuidanceService:
    """Orchestrates career guidance from CIA adapter."""

    def __init__(self):
        self.adapter = CIAAdapter()

    def get_full_guidance(self, user_query: str,
                          current_skills: Optional[list[str]] = None,
                          target_role: Optional[str] = None) -> dict:
        """
        Return a comprehensive career guidance response.
        Combines career path recommendations and skill gap analysis.
        """
        status = self.adapter.get_status()
        result = {
            "query": user_query,
            "cia_status": status,
            "sections": [],
        }

        # Career paths
        career_data = self.adapter.career_recommendations()
        result["sections"].append({
            "title": "Career Path Recommendations",
            "data": career_data,
        })

        # Skill gap if skills provided
        if current_skills and target_role:
            gap_data = self.adapter.skill_gap_analysis(current_skills, target_role)
            result["sections"].append({
                "title": "Skill Gap Analysis",
                "data": gap_data,
            })

        # Internships
        internships = self.adapter.internship_listings()
        result["sections"].append({
            "title": "Internship Opportunities",
            "data": internships,
        })

        result["success"] = True
        result["mode"] = status["mode"]
        return result

    def analyze_resume(self, resume_text: str,
                       target_role: str = "AI/ML Engineer") -> dict:
        return self.adapter.resume_feedback(resume_text, target_role)

    def get_skill_gap(self, current_skills: list[str], target_role: str) -> dict:
        return self.adapter.skill_gap_analysis(current_skills, target_role)

    def get_internships(self, role_filter: str = None) -> dict:
        return self.adapter.internship_listings(role_filter)

    def answer_career_question(self, question: str) -> str:
        """
        Return a formatted text answer to a career question.
        Combines CIA data with structured formatting.
        """
        q_lower = question.lower()

        if any(w in q_lower for w in ["resume", "cv", "application"]):
            return self.adapter.format_career_summary()

        if any(w in q_lower for w in ["internship", "placement", "job opening"]):
            data = self.get_internships()
            if data.get("success"):
                lines = ["**Available Internship Opportunities [DEMO]**\n"]
                for i in data.get("internships", []):
                    lines.append(f"**{i['company']}** — {i['role']}")
                    lines.append(f"Duration: {i['duration']}")
                    lines.append(f"Skills needed: {', '.join(i['skills_required'])}")
                    lines.append(f"Tip: {i['application_tips']}\n")
                return "\n".join(lines)

        # Default: return career path summary
        return self.adapter.format_career_summary()
