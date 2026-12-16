"""Career guidance routes — CIA integration."""

from fastapi import APIRouter
from backend.schemas import CareerRequest, CareerResponse
from cia_integration.career_guidance import CareerGuidanceService
from cia_integration.cia_adapter import CIAAdapter

router = APIRouter()
_guidance = CareerGuidanceService()
_adapter = CIAAdapter()


@router.post("/career-guidance", response_model=CareerResponse, summary="Get career guidance")
def career_guidance(request: CareerRequest):
    try:
        if request.resume_text:
            result = _guidance.analyze_resume(
                request.resume_text,
                request.target_role or "AI/ML Engineer"
            )
            answer = (
                f"**Resume Analysis Results**\n\n"
                f"Score: {result.get('score', 'N/A')}/100\n\n"
                f"**Strengths:**\n" +
                "\n".join(f"• {s}" for s in result.get("strengths", [])) +
                "\n\n**Improvements:**\n" +
                "\n".join(f"• {i}" for i in result.get("improvements", []))
            )
            return CareerResponse(
                success=True,
                mode=result.get("mode", "mock"),
                answer=answer,
                data=result,
            )

        answer = _guidance.answer_career_question(request.question)
        full_data = None

        if request.current_skills and request.target_role:
            full_data = _guidance.get_full_guidance(
                request.question,
                request.current_skills,
                request.target_role,
            )

        status = _adapter.get_status()
        return CareerResponse(
            success=True,
            mode=status["mode"],
            answer=answer,
            data=full_data,
        )
    except Exception as exc:
        return CareerResponse(
            success=False,
            mode="error",
            answer="",
            error=str(exc),
        )


@router.get("/career-guidance/status", summary="CIA integration status")
def cia_status():
    return _adapter.get_status()


@router.get("/career-guidance/paths", summary="Get career path recommendations")
def career_paths(entry_level: bool = True):
    return _adapter.career_recommendations(entry_level=entry_level)


@router.get("/career-guidance/internships", summary="Get internship listings")
def internships(role: str = None):
    return _adapter.internship_listings(role_filter=role)
