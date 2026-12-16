"""Tests for CIA integration — mock mode only, no live credentials required."""

import pytest
from cia_integration.cia_client import CIAClient
from cia_integration.cia_adapter import CIAAdapter
from cia_integration.career_guidance import CareerGuidanceService


class TestCIAClientMock:
    def setup_method(self):
        self.client = CIAClient()
        # Ensure mock mode
        self.client.mode = "mock"

    def test_get_status_mock(self):
        status = self.client.get_status()
        assert status["mode"] == "mock"
        assert status["status"] == "demo"
        assert "mock" in status["message"].lower() or "demo" in status["message"].lower()

    def test_get_career_paths_mock(self):
        result = self.client.get_career_paths()
        assert result["success"] is True
        assert result["mode"] == "mock"
        assert isinstance(result["data"], list)
        assert len(result["data"]) > 0

    def test_career_paths_entry_level_filter(self):
        result = self.client.get_career_paths(filters={"entry_level": True})
        for path in result["data"]:
            assert path["entry_level"] is True

    def test_get_skill_gap_mock(self):
        result = self.client.get_skill_gap(["Python", "SQL"], "AI/ML Engineer")
        assert result["success"] is True
        assert "gap_areas" in result["data"]
        assert "recommendations" in result["data"]

    def test_get_internships_mock(self):
        result = self.client.get_internships()
        assert result["success"] is True
        assert isinstance(result["data"], list)
        assert len(result["data"]) > 0

    def test_analyze_resume_mock(self):
        result = self.client.analyze_resume_text("My resume text here", "AI/ML Engineer")
        assert result["success"] is True
        data = result["data"]
        assert "overall_score" in data
        assert "improvements" in data
        assert isinstance(data["improvements"], list)


class TestCIAAdapter:
    def setup_method(self):
        self.adapter = CIAAdapter()
        self.adapter.client.mode = "mock"

    def test_get_status(self):
        status = self.adapter.get_status()
        assert "mode" in status
        assert "is_mock" in status
        assert status["is_mock"] is True

    def test_career_recommendations(self):
        result = self.adapter.career_recommendations()
        assert result["success"] is True
        assert isinstance(result["paths"], list)
        assert len(result["paths"]) > 0
        # Check structure
        path = result["paths"][0]
        assert "title" in path
        assert "skills" in path
        assert "demand" in path

    def test_skill_gap_analysis(self):
        result = self.adapter.skill_gap_analysis(["Python"], "AI/ML Engineer")
        assert result["success"] is True
        assert "gaps" in result
        assert "recommendations" in result

    def test_internship_listings(self):
        result = self.adapter.internship_listings()
        assert result["success"] is True
        assert isinstance(result["internships"], list)

    def test_resume_feedback(self):
        result = self.adapter.resume_feedback("My resume", "AI/ML Engineer")
        assert result["success"] is True
        assert "score" in result
        assert "improvements" in result

    def test_format_career_summary(self):
        summary = self.adapter.format_career_summary()
        assert isinstance(summary, str)
        assert len(summary) > 50
        assert "DEMO" in summary or "Career" in summary


class TestCareerGuidanceService:
    def setup_method(self):
        self.service = CareerGuidanceService()
        self.service.adapter.client.mode = "mock"

    def test_get_full_guidance(self):
        result = self.service.get_full_guidance("How do I become an ML engineer?")
        assert result["success"] is True
        assert "sections" in result
        assert len(result["sections"]) > 0

    def test_get_full_guidance_with_skills(self):
        result = self.service.get_full_guidance(
            "What skills am I missing?",
            current_skills=["Python", "SQL"],
            target_role="AI/ML Engineer",
        )
        assert result["success"] is True

    def test_analyze_resume(self):
        result = self.service.analyze_resume("My resume text", "Python Developer")
        assert result["success"] is True
        assert "score" in result

    def test_answer_career_question(self):
        answer = self.service.answer_career_question("What careers are in AI?")
        assert isinstance(answer, str)
        assert len(answer) > 20

    def test_answer_internship_question(self):
        answer = self.service.answer_career_question("Show me internship opportunities")
        assert "internship" in answer.lower() or "company" in answer.lower()
