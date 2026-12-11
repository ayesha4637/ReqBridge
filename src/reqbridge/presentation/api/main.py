
"""FastAPI application for ReqBridge."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from reqbridge.domain.entities.requirement import (
    Requirement,
    RequirementStatus,
)
from reqbridge.domain.entities.user import UserRole

from reqbridge.application.services.requirement_analysis_service import (
    RequirementAnalysisService,
)
from reqbridge.application.services.clarification_service import (
    ClarificationService,
)
from reqbridge.application.services.requirement_access_service import (
    RequirementAccessService,
)
from reqbridge.application.services.project_service import ProjectService

from reqbridge.infrastructure.database.requirement_repository import (
    RequirementRepository,
)
from reqbridge.infrastructure.document.srs_generator import SRSGenerator

from reqbridge.presentation.api.auth import router as auth_router
from reqbridge.presentation.api.user_router import router as user_router
from reqbridge.presentation.api.project_router import router as project_router
from reqbridge.presentation.api.meeting_router import (
    router as meeting_router,
)

from reqbridge.presentation.api.dependencies import (
    get_current_user,
    require_roles,
)


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(
    title="ReqBridge API",
    description="AI-Powered Requirements Engineering Assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://reqbridge.netlify.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ROUTERS
# ============================================================

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(project_router)
app.include_router(meeting_router)


# ============================================================
# SERVICES
# ============================================================

analysis_service = RequirementAnalysisService()
clarification_service = ClarificationService()
repository = RequirementRepository()
srs_generator = SRSGenerator()
access_service = RequirementAccessService()
project_service = ProjectService()


# ============================================================
# REQUEST MODELS
# ============================================================

class RequirementInput(BaseModel):
    description: str
    language: str
    project_id: str | None = None


class RequirementUpdate(BaseModel):
    description: str = Field(min_length=5)
    language: str


class ClarificationAnswer(BaseModel):
    answer: str = Field(min_length=1)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_user_id(user: dict) -> str:
    return str(user.get("id") or user.get("_id") or "")


def get_accessible_requirement(
    requirement_id: str,
    user: dict,
):
    requirement = repository.get_by_id(requirement_id)

    if requirement is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    if not access_service.can_view(user, requirement):
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    return requirement


def ensure_project_access(project_id: str, user: dict) -> dict:
    project = project_service.get_project(project_id)

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    role = str(user.get("role", "")).lower()
    user_id = get_user_id(user)

    if role in ("admin", "administrator"):
        return project

    if role == "client":
        allowed = str(project.get("client_id")) == user_id
    elif role in ("business_analyst", "business analyst", "analyst"):
        allowed = str(project.get("business_analyst_id")) == user_id
    else:
        allowed = False

    if not allowed:
        raise HTTPException(status_code=403, detail="Project access denied.")

    return project


def quality_response(quality) -> dict:
    """Convert requirement quality analysis into an API response."""

    return {
        "requirement_type": quality.requirement_type,
        "ethical_category": quality.ethical_category,
        "is_vague": quality.is_vague,
        "is_incomplete": quality.is_incomplete,
        "is_duplicate": quality.is_duplicate,
        "is_conflicting": quality.is_conflicting,
        "issues": quality.issues,
    }


# ============================================================
# GENERAL ENDPOINTS
# ============================================================

@app.get("/")
def home():
    return {
        "message": "Welcome to ReqBridge",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ReqBridge",
    }


# ============================================================
# REQUIREMENT MANAGEMENT
# ============================================================

@app.post("/requirements")
def submit_requirement(
    data: RequirementInput,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    try:
        requirement = Requirement(
            description=data.description,
            language=data.language,
            created_by=get_user_id(current_user),
        )

        # Validate minimum requirement length.
        if len(requirement.description) < 5:
            raise ValueError(
                "Requirement description must contain at least 5 characters."
            )

        if not data.project_id:
            raise ValueError("project_id is required for valid requirement submissions.")

        ensure_project_access(data.project_id, current_user)

        quality = analysis_service.submit_requirement(
            requirement,
            project_id=data.project_id,
        )

        return {
            "message": "Requirement submitted successfully",
            "requirement_id": str(requirement.id),
            "project_id": data.project_id,
            "submitted_by": current_user["full_name"],
            "description": requirement.description,
            "language": requirement.language,
            "status": requirement.status.value,
            **quality_response(quality),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get("/requirements")
def get_requirements(
    current_user: Annotated[dict, Depends(get_current_user)],
    project_id: str | None = None,
):
    # New project-specific retrieval.
    if project_id:
        ensure_project_access(project_id, current_user)
        return repository.get_all(project_id=project_id)

    # Preserve the existing API behavior for older clients.
    role = current_user["role"]

    if role == UserRole.CLIENT.value:
        return repository.get_all(
            owner_id=get_user_id(current_user)
        )

    if role in (
        UserRole.ADMINISTRATOR.value,
        UserRole.BUSINESS_ANALYST.value,
    ):
        return repository.get_all()

    raise HTTPException(
        status_code=403,
        detail="Access denied.",
    )


@app.get("/requirements/{requirement_id}")
def get_requirement(
    requirement_id: str,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    return get_accessible_requirement(
        requirement_id,
        current_user,
    )


@app.put("/requirements/{requirement_id}")
def edit_requirement(
    requirement_id: str,
    data: RequirementUpdate,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                UserRole.ADMINISTRATOR,
                UserRole.BUSINESS_ANALYST,
            )
        ),
    ],
):
    get_accessible_requirement(requirement_id, current_user)

    try:
        quality = analysis_service.edit_requirement(
            requirement_id=requirement_id,
            description=data.description,
            language=data.language,
        )

        if quality is None:
            raise HTTPException(
                status_code=404,
                detail="Requirement not found.",
            )

        return {
            "message": "Requirement updated successfully",
            "requirement_id": requirement_id,
            **quality_response(quality),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.patch("/requirements/{requirement_id}/status")
def update_requirement_status(
    requirement_id: str,
    new_status: str,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                UserRole.ADMINISTRATOR,
                UserRole.BUSINESS_ANALYST,
            )
        ),
    ],
):
    get_accessible_requirement(requirement_id, current_user)

    allowed = {
        status.value for status in RequirementStatus
    }

    if new_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Invalid requirement status.",
        )

    if not repository.update_status(requirement_id, new_status):
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    return {
        "message": "Requirement status updated",
        "requirement_id": requirement_id,
        "status": new_status,
    }


# ============================================================
# CLARIFICATION MANAGEMENT
# ============================================================

@app.post("/requirements/{requirement_id}/clarifications")
def generate_clarifications(
    requirement_id: str,
    current_user: Annotated[
        dict,
        Depends(require_roles(UserRole.CLIENT)),
    ],
):
    get_accessible_requirement(requirement_id, current_user)

    questions = clarification_service.generate_questions(
        requirement_id
    )

    if questions is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    return {
        "requirement_id": requirement_id,
        "questions": questions,
        "total_questions": len(questions),
    }


@app.post("/clarifications/{clarification_id}/verify")
def verify_clarification_answer(
    clarification_id: str,
    current_user: Annotated[
        dict,
        Depends(require_roles(UserRole.ADMINISTRATOR)),
    ],
):
    clarification = clarification_service.clarification_repository.get_by_id(
        clarification_id
    )

    if clarification is None:
        raise HTTPException(
            status_code=404,
            detail="Clarification not found.",
        )

    get_accessible_requirement(
        clarification["requirement_id"],
        current_user,
    )

    try:
        verified = clarification_service.verify_answer(
            clarification_id=clarification_id,
            verified_by=get_user_id(current_user),
        )

        if not verified:
            raise HTTPException(
                status_code=400,
                detail="Clarification cannot be verified. It may not be answered or is already verified.",
            )

        return {
            "success": True,
            "message": "Clarification answer verified successfully.",
            "clarification_id": clarification_id,
            "verified_by": get_user_id(current_user),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

@app.get("/requirements/{requirement_id}/clarifications")
def get_clarifications(
    requirement_id: str,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    get_accessible_requirement(requirement_id, current_user)

    questions = clarification_service.get_questions(
        requirement_id
    )

    if questions is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    return {
        "requirement_id": requirement_id,
        "clarifications": questions,
        "total_questions": len(questions),
    }


@app.get("/requirements/{requirement_id}/clarifications/pending")
def get_pending_clarifications(
    requirement_id: str,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    get_accessible_requirement(requirement_id, current_user)

    questions = clarification_service.get_pending_questions(
        requirement_id
    )

    if questions is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    return {
        "requirement_id": requirement_id,
        "pending_questions": questions,
        "total_pending": len(questions),
    }


@app.post("/clarifications/{clarification_id}/answer")
def submit_clarification_answer(
    clarification_id: str,
    data: ClarificationAnswer,
    current_user: Annotated[
        dict,
        Depends(require_roles(UserRole.CLIENT)),
    ],
):
    clarification = (
        clarification_service.clarification_repository.get_by_id(
            clarification_id
        )
    )

    if clarification is None:
        raise HTTPException(
            status_code=404,
            detail="Clarification not found.",
        )

    get_accessible_requirement(
        clarification["requirement_id"],
        current_user,
    )

    try:
        result = clarification_service.submit_answer(
            clarification_id=clarification_id,
            answer=data.answer,
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Clarification not found or already answered.",
            )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# ============================================================
# REQUIREMENT DELETION
# ============================================================

@app.delete("/requirements/{requirement_id}")
def delete_requirement(
    requirement_id: str,
    current_user: Annotated[
        dict,
        Depends(require_roles(UserRole.ADMINISTRATOR)),
    ],
):
    get_accessible_requirement(
        requirement_id,
        current_user,
    )

    if not repository.delete(requirement_id):
        raise HTTPException(
            status_code=404,
            detail="Requirement not found.",
        )

    return {
        "message": "Requirement deleted successfully",
        "requirement_id": requirement_id,
    }


# ============================================================
# IEEE SRS GENERATION
# ============================================================

# ============================================================
# PROJECT IEEE SRS GENERATION
# ============================================================

@app.post("/projects/{project_id}/generate-srs")
def generate_project_srs(
    project_id: str,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                UserRole.ADMINISTRATOR,
                UserRole.BUSINESS_ANALYST,
            )
        ),
    ],
):
    ensure_project_access(project_id, current_user)

    requirements = repository.get_all(project_id=project_id)
    approved = [
        item for item in requirements
        if item.get("status") == RequirementStatus.APPROVED.value
    ]

    if not approved:
        raise HTTPException(
            status_code=400,
            detail="This project has no approved requirements for SRS generation.",
        )

    combined = {
        "requirement_id": f"PROJECT_{project_id}",
        "description": "\\n\\n".join(
            f"{index}. {item.get('clarified_description') or item.get('description', '')}"
            for index, item in enumerate(approved, start=1)
        ),
        "status": RequirementStatus.APPROVED.value,
        "quality_analysis": {},
    }

    try:
        file_path = srs_generator.generate(combined)
        return FileResponse(
            path=str(file_path),
            filename=f"ReqBridge_SRS_Project_{project_id}.docx",
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Project SRS generation failed: {error}",
        ) from error


@app.post("/requirements/{requirement_id}/generate-srs")
def generate_srs(
    requirement_id: str,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                UserRole.ADMINISTRATOR,
                UserRole.BUSINESS_ANALYST,
            )
        ),
    ],
):
    requirement = get_accessible_requirement(
        requirement_id,
        current_user,
    )

    if requirement["status"] != RequirementStatus.APPROVED.value:
        raise HTTPException(
            status_code=403,
            detail="SRS can only be generated for approved requirements.",
        )

    try:
        file_path = srs_generator.generate(requirement)

        return FileResponse(
            path=str(file_path),
            filename=f"ReqBridge_SRS_{requirement_id}.docx",
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="SRS generation failed.",
        )
