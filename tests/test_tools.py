"""Tests for all tool implementations."""

import pytest
from tools.calculator import CalculatorTool
from tools.datetime_tool import DateTimeTool
from tools.career_tool import CareerTool
from tools.web_search import WebSearchTool
from tools.memory_retrieval import MemoryRetrievalTool
from tools.registry import ToolRegistry


class TestCalculatorTool:
    def setup_method(self):
        self.calc = CalculatorTool()

    def test_basic_addition(self):
        result = self.calc.execute(expression="2 + 3")
        assert result["success"] is True
        assert result["result"] == 5

    def test_subtraction(self):
        result = self.calc.execute(expression="10 - 4")
        assert result["result"] == 6

    def test_multiplication(self):
        result = self.calc.execute(expression="6 * 7")
        assert result["result"] == 42

    def test_division(self):
        result = self.calc.execute(expression="15 / 4")
        assert result["success"] is True
        assert abs(result["result"] - 3.75) < 0.001

    def test_power(self):
        result = self.calc.execute(expression="2 ** 10")
        assert result["result"] == 1024

    def test_sqrt(self):
        result = self.calc.execute(expression="sqrt(144)")
        assert result["success"] is True
        assert abs(result["result"] - 12.0) < 0.001

    def test_division_by_zero(self):
        result = self.calc.execute(expression="1 / 0")
        assert result["success"] is False
        assert "zero" in result["error"].lower()

    def test_invalid_expression(self):
        result = self.calc.execute(expression="import os")
        assert result["success"] is False

    def test_empty_expression(self):
        result = self.calc.execute(expression="")
        assert result["success"] is False

    def test_complex_expression(self):
        result = self.calc.execute(expression="(100 + 200) * 3 / 6")
        assert result["success"] is True
        assert result["result"] == 150.0


class TestDateTimeTool:
    def setup_method(self):
        self.dt = DateTimeTool()

    def test_full_format(self):
        result = self.dt.execute(format="full")
        assert result["success"] is True
        assert "date" in result["result"]
        assert "time" in result["result"]

    def test_date_format(self):
        result = self.dt.execute(format="date")
        assert result["success"] is True
        assert "date" in result["result"]

    def test_iso_format(self):
        result = self.dt.execute(format="iso")
        assert result["success"] is True
        assert "T" in result["result"]["iso"]

    def test_result_has_day_of_week(self):
        result = self.dt.execute()
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        assert result["result"]["day_of_week"] in days


class TestCareerTool:
    def setup_method(self):
        self.tool = CareerTool()

    def test_career_path(self):
        result = self.tool.execute(query_type="career_path", career_role="ai_ml_engineer")
        assert result["success"] is True
        assert "AI/ML Engineer" in result["message"]

    def test_internship_tips(self):
        result = self.tool.execute(query_type="internship_tips")
        assert result["success"] is True
        assert isinstance(result["result"], list)
        assert len(result["result"]) > 0

    def test_resume_tips(self):
        result = self.tool.execute(query_type="resume_tips")
        assert result["success"] is True

    def test_skills_query(self):
        result = self.tool.execute(query_type="skills", career_role="python_developer")
        assert result["success"] is True
        assert "Python" in result["result"]

    def test_all_roles_return_data(self):
        for role in ["ai_ml_engineer", "python_developer", "data_scientist", "devops_engineer"]:
            result = self.tool.execute(query_type="career_path", career_role=role)
            assert result["success"] is True


class TestWebSearchTool:
    def setup_method(self):
        self.tool = WebSearchTool()

    def test_mock_mode_response(self):
        # Default mode is mock
        result = self.tool.execute(query="Python tutorial")
        assert result["success"] is True
        assert result["mode"] == "mock"
        assert "MOCK MODE" in result["message"]

    def test_empty_query(self):
        result = self.tool.execute(query="")
        assert result["success"] is False


class TestMemoryRetrievalTool:
    def test_no_results(self):
        from unittest.mock import patch
        tool = MemoryRetrievalTool()
        with patch.object(tool._ltm, "search", return_value=[]):
            result = tool.execute(query="nonexistent xyz")
            assert result["success"] is True
            assert result["result"] == []

    def test_with_results(self):
        from unittest.mock import patch
        tool = MemoryRetrievalTool()
        mock_mems = [{"id": 1, "key": "language", "value": "Python", "category": "preference", "tags": None}]
        with patch.object(tool._ltm, "search", return_value=mock_mems):
            result = tool.execute(query="language")
            assert result["success"] is True
            assert len(result["result"]) == 1


class TestToolRegistry:
    def setup_method(self):
        self.registry = ToolRegistry()

    def test_all_tools_registered(self):
        tools = self.registry.all_tools()
        names = [t["name"] for t in tools]
        assert "calculator" in names
        assert "get_datetime" in names
        assert "career_guidance" in names
        assert "web_search" in names
        assert "retrieve_memory" in names

    def test_execute_calculator(self):
        result = self.registry.execute("calculator", expression="5 + 5")
        assert result["success"] is True
        assert result["result"] == 10

    def test_execute_nonexistent_tool(self):
        result = self.registry.execute("nonexistent_tool_xyz")
        assert result["success"] is False

    def test_detect_tool_calculator(self):
        assert self.registry.detect_tool("calculate 5 + 3") == "calculator"

    def test_detect_tool_datetime(self):
        assert self.registry.detect_tool("What time is it today?") == "get_datetime"

    def test_detect_tool_career(self):
        assert self.registry.detect_tool("Give me career advice") == "career_guidance"

    def test_detect_tool_none(self):
        result = self.registry.detect_tool("Tell me a story about dragons")
        assert result is None
