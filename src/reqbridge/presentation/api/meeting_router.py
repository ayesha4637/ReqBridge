
"""API routes for uploading and managing project meeting recordings."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from reqbridge.application.services.meeting_service import MeetingService
from reqbridge.application.services.project_service import ProjectService
from reqbridge.core.exceptions import AudioProcessingError, ConfigurationError
from reqbridge.presentation.api.dependencies import get_current_user


router = APIRouter(tags=["Meetings"])


# ---------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------

def get_meeting_service() -> MeetingService:
    return MeetingService()


def get_project_service() -> ProjectService:
    return ProjectService()


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def get_user_id(user) -> str:
    if isinstance(user, dict):
        return str(user.get("id") or user.get("_id") or "")

    return str(getattr(user, "id", None) or getattr(user, "_id", "") or "")


def get_user_role(user) -> str:
    if isinstance(user, dict):
        role = user.get("role")
    else:
        role = getattr(user, "role", None)

    return str(getattr(role, "value", role) or "").lower()


def get_project_value(project, field: str):
    if isinstance(project, dict):
        return project.get(field)

    return getattr(project, field, None)


def ensure_project_access(project_id: str, user, project_service: ProjectService):
    project = project_service.get_project(project_id)

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    role = get_user_role(user)
    current_user_id = get_user_id(user)

    if role in ("admin", "administrator"):
        return project

    if role == "client":
        if str(get_project_value(project, "client_id")) == current_user_id:
            return project

    if role in ("business_analyst", "business analyst", "analyst"):
        if str(get_project_value(project, "business_analyst_id")) == current_user_id:
            return project

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have access to this project.",
    )


def get_meeting_value(meeting, field: str):
    if isinstance(meeting, dict):
        return meeting.get(field)

    return getattr(meeting, field, None)


def ensure_meeting_access(meeting_id: str, user, project_service: ProjectService,
                          meeting_service: MeetingService):
    meeting = meeting_service.get_meeting(meeting_id)

    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found.",
        )

    project_id = get_meeting_value(meeting, "project_id")

    ensure_project_access(
        project_id=str(project_id),
        user=user,
        project_service=project_service,
    )

    return meeting


# ---------------------------------------------------------------------
# Upload and transcribe a meeting
# ---------------------------------------------------------------------

@router.post(
    "/projects/{project_id}/meetings",
    status_code=status.HTTP_201_CREATED,
)
def upload_meeting(
    project_id: str,
    audio_file: UploadFile = File(...),
    language: str | None = Form(default=None),
    current_user=Depends(get_current_user),
    meeting_service: MeetingService = Depends(get_meeting_service),
    project_service: ProjectService = Depends(get_project_service),
):
    ensure_project_access(project_id, current_user, project_service)

    if language not in (None, "en", "ur"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Language must be 'en', 'ur', or omitted for automatic detection.",
        )

    if not audio_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An audio filename is required.",
        )

    try:
        return meeting_service.upload_meeting(
            project_id=project_id,
            uploaded_by=get_user_id(current_user),
            filename=audio_file.filename,
            audio_file=audio_file.file,
            language=language,
        )

    except AudioProcessingError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except ConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Audio transcription is not configured correctly.",
        ) from exc


# ---------------------------------------------------------------------
# List meetings belonging to a project
# ---------------------------------------------------------------------

@router.get("/projects/{project_id}/meetings")
def get_project_meetings(
    project_id: str,
    current_user=Depends(get_current_user),
    meeting_service: MeetingService = Depends(get_meeting_service),
    project_service: ProjectService = Depends(get_project_service),
):
    ensure_project_access(project_id, current_user, project_service)

    return meeting_service.get_project_meetings(project_id)


# ---------------------------------------------------------------------
# Retrieve one meeting
# ---------------------------------------------------------------------

@router.get("/meetings/{meeting_id}")
def get_meeting(
    meeting_id: str,
    current_user=Depends(get_current_user),
    meeting_service: MeetingService = Depends(get_meeting_service),
    project_service: ProjectService = Depends(get_project_service),
):
    return ensure_meeting_access(
        meeting_id,
        current_user,
        project_service,
        meeting_service,
    )


# ---------------------------------------------------------------------
# Mark a meeting transcript as reviewed
# ---------------------------------------------------------------------

@router.patch("/meetings/{meeting_id}/review")
def review_meeting(
    meeting_id: str,
    current_user=Depends(get_current_user),
    meeting_service: MeetingService = Depends(get_meeting_service),
    project_service: ProjectService = Depends(get_project_service),
):
    ensure_meeting_access(
        meeting_id,
        current_user,
        project_service,
        meeting_service,
    )

    result = meeting_service.mark_as_reviewed(meeting_id)

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting could not be updated.",
        )

    return {
        "message": "Meeting marked as reviewed.",
        "meeting_id": meeting_id,
    }


# ---------------------------------------------------------------------
# Delete a meeting record
# ---------------------------------------------------------------------

@router.delete("/meetings/{meeting_id}")
def delete_meeting(
    meeting_id: str,
    current_user=Depends(get_current_user),
    meeting_service: MeetingService = Depends(get_meeting_service),
    project_service: ProjectService = Depends(get_project_service),
):
    ensure_meeting_access(
        meeting_id,
        current_user,
        project_service,
        meeting_service,
    )

    deleted = meeting_service.delete_meeting(meeting_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting could not be deleted.",
        )

    return {
        "message": "Meeting deleted successfully.",
        "meeting_id": meeting_id,
    }
