
"""API routes for ReqBridge project management."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from reqbridge.application.services.project_service import ProjectService
from reqbridge.domain.entities.user import UserRole
from reqbridge.presentation.api.dependencies import (
    get_current_user,
    require_roles,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


def get_project_service() -> ProjectService:
    return ProjectService()


ProjectServiceDep = Annotated[
    ProjectService,
    Depends(get_project_service),
]

CurrentUserDep = Annotated[
    dict,
    Depends(get_current_user),
]


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: str = Field(..., min_length=5)


class AnalystAssignment(BaseModel):
    analyst_id: str


class ProjectStatusUpdate(BaseModel):
    status: str


def user_role(user: dict) -> str:
    role = user.get("role")
    return role.value if isinstance(role, UserRole) else str(role)


def user_id(user: dict) -> str:
    return str(user.get("id") or user.get("_id") or "")


def ensure_project_access(
    project: dict,
    current_user: dict,
):
    role = user_role(current_user)
    uid = user_id(current_user)

    if role == UserRole.ADMINISTRATOR.value:
        return

    if (
        role == UserRole.CLIENT.value
        and str(project.get("client_id")) == uid
    ):
        return

    if (
        role == UserRole.BUSINESS_ANALYST.value
        and str(project.get("business_analyst_id")) == uid
    ):
        return

    raise HTTPException(
        status_code=403,
        detail="You do not have access to this project.",
    )


@router.post(
    "/",
    dependencies=[Depends(require_roles(UserRole.CLIENT))],
)
def create_project(
    data: ProjectCreate,
    current_user: CurrentUserDep,
    service: ProjectServiceDep,
):
    client_id = user_id(current_user)

    if not client_id:
        raise HTTPException(401, "Invalid user identity.")

    try:
        project_id = service.create_project(
            name=data.name,
            description=data.description,
            client_id=client_id,
        )

        return {
            "message": "Project created successfully.",
            "project_id": project_id,
        }

    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/")
def get_all_projects(
    current_user: Annotated[
        dict,
        Depends(require_roles(UserRole.ADMINISTRATOR)),
    ],
    service: ProjectServiceDep,
):
    return service.get_all_projects()


@router.get("/my-projects")
def get_my_projects(
    current_user: CurrentUserDep,
    service: ProjectServiceDep,
):
    role = user_role(current_user)
    uid = user_id(current_user)

    if role == UserRole.CLIENT.value:
        return service.get_client_projects(uid)

    if role == UserRole.BUSINESS_ANALYST.value:
        return service.get_analyst_projects(uid)

    if role == UserRole.ADMINISTRATOR.value:
        return service.get_all_projects()

    raise HTTPException(403, "Access denied.")


@router.get("/{project_id}")
def get_project(
    project_id: str,
    current_user: CurrentUserDep,
    service: ProjectServiceDep,
):
    project = service.get_project(project_id)

    if project is None:
        raise HTTPException(404, "Project not found.")

    ensure_project_access(project, current_user)

    return project


@router.patch(
    "/{project_id}/assign-analyst",
    dependencies=[Depends(require_roles(UserRole.ADMINISTRATOR))],
)
def assign_analyst(
    project_id: str,
    data: AnalystAssignment,
    service: ProjectServiceDep,
):
    try:
        success = service.assign_analyst(
            project_id=project_id,
            analyst_id=data.analyst_id,
        )

        if not success:
            raise HTTPException(404, "Project or analyst not found.")

        return {
            "message": "Business analyst assigned successfully."
        }

    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.patch("/{project_id}/status")
def update_project_status(
    project_id: str,
    data: ProjectStatusUpdate,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                UserRole.ADMINISTRATOR,
                UserRole.BUSINESS_ANALYST,
            )
        ),
    ],
    service: ProjectServiceDep,
):
    project = service.get_project(project_id)

    if project is None:
        raise HTTPException(404, "Project not found.")

    ensure_project_access(project, current_user)

    try:
        success = service.update_status(
            project_id=project_id,
            status=data.status,
        )

        if not success:
            raise HTTPException(404, "Project not found.")

        return {
            "message": "Project status updated successfully.",
            "project_id": project_id,
            "status": data.status,
        }

    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.delete(
    "/{project_id}",
    dependencies=[Depends(require_roles(UserRole.ADMINISTRATOR))],
)
def delete_project(
    project_id: str,
    service: ProjectServiceDep,
):
    if not service.delete_project(project_id):
        raise HTTPException(404, "Project not found.")

    return {
        "message": "Project deleted successfully."
    }
