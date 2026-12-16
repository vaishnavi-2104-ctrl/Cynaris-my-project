"""
CIA Adapter — translates raw CIAClient responses into clean,
frontend-ready structured data.
Acts as an anti-corruption layer between the CIA service and application logic.
"""

from typing import Optional
from .cia_client import CIAClient


class CIAAdapter:
    """Formats and normalises CIA API/mock responses for use in routes and UI."""

    def __init__(self, client: Optional[CIAClient] = None):
        self.client = client or CIAClient()

    def get_status(self) -> dict:
        raw = self.client.get_status()
        return {
            "mode": raw.get("mode", "unknown"),
            "status": raw.get("status", "unknown"),
            "message": raw.get("message", ""),
            "is_live": raw.get("mode") == "live" and raw.get("status") == "online",
            "is_mock": raw.get("mode") == "mock",
        }

    def career_recommendations(self, entry_level: bool = True) -> dict:
        raw = self.client.get_career_paths(filters={"entry_level": entry_level})
        if not raw.get("success"):
            return {"success": False, "error": raw.get("error", "Unknown error"), "paths": []}

        paths = raw.get("data", [])
        formatted = []
        for p in paths:
            formatted.append({
                "id": p.get("id"),
                "title": p.get("title"),
                "industry": p.get("industry"),
                "demand": p.get("demand_level"),
                "avg_salary": p.get("avg_salary_usd"),
                "growth": f"{p.get('growth_rate_pct', 0)}%",
                "skills": p.get("required_skills", []),
                "entry_level": p.get("entry_level", False),
            })

        return {
            "success": True,
            "mode": raw.get("mode"),
            "count": len(formatted),
            "paths": formatted,
        }

    def skill_gap_analysis(self, current_skills: list[str], target_role: str) -> dict:
        raw = self.client.get_skill_gap(current_skills, target_role)
        if not raw.get("success"):
            return {"success": False, "error": raw.get("error", ""), "gaps": []}

        data = raw.get("data", {})
        return {
            "success": True,
            "mode": raw.get("mode"),
            "target_role": data.get("target_role"),
            "current_skills": data.get("current_skills", []),
            "gaps": data.get("gap_areas", []),
            "recommendations": data.get("recommendations", []),
        }

    def internship_listings(self, role_filter: str = None) -> dict:
        raw = self.client.get_internships(role_filter)
        if not raw.get("success"):
            return {"success": False, "error": raw.get("error", ""), "internships": []}

        return {
            "success": True,
            "mode": raw.get("mode"),
            "count": raw.get("count", 0),
            "internships": raw.get("data", []),
        }

    def resume_feedback(self, resume_text: str, target_role: str = "AI/ML Engineer") -> dict:
        raw = self.client.analyze_resume_text(resume_text, target_role)
        if not raw.get("success"):
            return {"success": False, "error": raw.get("error", ""), "feedback": {}}

        data = raw.get("data", {})
        return {
            "success": True,
            "mode": raw.get("mode"),
            "score": data.get("overall_score"),
            "target_role": data.get("target_role"),
            "strengths": data.get("strengths", []),
            "improvements": data.get("improvements", []),
            "missing_keywords": data.get("missing_keywords", []),
        }

    def format_career_summary(self) -> str:
        """Return a formatted text summary of career paths for display."""
        result = self.career_recommendations()
        if not result.get("success"):
            return "Career data unavailable."

        mode_label = " [DEMO MODE]" if result.get("mode") == "mock" else ""
        lines = [f"**Career Path Recommendations{mode_label}**\n"]
        for p in result["paths"]:
            lines.append(f"### {p['title']}")
            lines.append(f"- Industry: {p['industry']}")
            lines.append(f"- Demand: {p['demand']}")
            lines.append(f"- Growth: {p['growth']}")
            lines.append(f"- Avg Salary: ${p['avg_salary']:,}/year")
            lines.append(f"- Key Skills: {', '.join(p['skills'])}")
            lines.append("")
        return "\n".join(lines)
