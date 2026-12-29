from uuid import UUID

from fastapi import APIRouter, status

from app.core.db import SessionDep
from app.modules.identity.dependencies import CurrentUser
from app.modules.roadmap import service
from app.modules.roadmap.models import Activity, Goal, Milestone
from app.modules.roadmap.schemas import (
    ActivityRead,
    ActivityStatusWrite,
    ActivityWrite,
    GoalDetail,
    GoalRead,
    GoalStatus,
    GoalWithProgress,
    GoalWrite,
    MilestoneRead,
    MilestoneWithActivities,
    MilestoneWrite,
    ProgressRead,
    SkillTargetRead,
    SkillTargetWrite,
)

router = APIRouter(tags=["roadmap"])


# Goals


@router.get("/goals")
def list_goals(
    user: CurrentUser,
    session: SessionDep,
    status: GoalStatus | None = None,
) -> list[GoalWithProgress]:
    return [
        GoalWithProgress(
            **GoalRead.model_validate(goal).model_dump(),
            progress=ProgressRead.model_validate(progress),
        )
        for goal, progress in service.list_goals(session, user.id, status=status)
    ]


@router.post("/goals", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
def create_goal(body: GoalWrite, user: CurrentUser, session: SessionDep) -> Goal:
    return service.create_goal(session, user.id, body)


@router.get("/goals/{goal_id}")
def get_goal(goal_id: UUID, user: CurrentUser, session: SessionDep) -> GoalDetail:
    goal = service.get_goal(session, user.id, goal_id)
    targets = service.list_skill_targets(session, user.id, goal_id)
    milestones = service.list_milestones(session, user.id, goal_id)
    everything = [a for _, activities in milestones for a in activities]
    return GoalDetail(
        **GoalRead.model_validate(goal).model_dump(),
        progress=ProgressRead.model_validate(service.Progress.of(everything)),
        skills=[SkillTargetRead.model_validate(t) for t in targets],
        milestones=[
            MilestoneWithActivities(
                **MilestoneRead.model_validate(milestone).model_dump(),
                progress=ProgressRead.model_validate(service.Progress.of(activities)),
                activities=[ActivityRead.model_validate(a) for a in activities],
            )
            for milestone, activities in milestones
        ],
    )


@router.put("/goals/{goal_id}", response_model=GoalRead)
def update_goal(
    goal_id: UUID, body: GoalWrite, user: CurrentUser, session: SessionDep
) -> Goal:
    return service.update_goal(session, user.id, goal_id, body)


@router.delete("/goals/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: UUID, user: CurrentUser, session: SessionDep) -> None:
    service.delete_goal(session, user.id, goal_id)


# Skill targets


@router.put("/goals/{goal_id}/skills/{skill_id}", response_model=SkillTargetRead)
def set_skill_target(
    goal_id: UUID,
    skill_id: UUID,
    body: SkillTargetWrite,
    user: CurrentUser,
    session: SessionDep,
) -> service.SkillTarget:
    return service.set_skill_target(
        session, user.id, goal_id, skill_id, body.target_level
    )


@router.delete(
    "/goals/{goal_id}/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT
)
def remove_skill_target(
    goal_id: UUID, skill_id: UUID, user: CurrentUser, session: SessionDep
) -> None:
    service.remove_skill_target(session, user.id, goal_id, skill_id)


# Milestones


@router.post(
    "/goals/{goal_id}/milestones",
    response_model=MilestoneRead,
    status_code=status.HTTP_201_CREATED,
)
def add_milestone(
    goal_id: UUID, body: MilestoneWrite, user: CurrentUser, session: SessionDep
) -> Milestone:
    return service.add_milestone(session, user.id, goal_id, body)


@router.put("/milestones/{milestone_id}", response_model=MilestoneRead)
def update_milestone(
    milestone_id: UUID, body: MilestoneWrite, user: CurrentUser, session: SessionDep
) -> Milestone:
    return service.update_milestone(session, user.id, milestone_id, body)


@router.delete("/milestones/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_milestone(
    milestone_id: UUID, user: CurrentUser, session: SessionDep
) -> None:
    service.delete_milestone(session, user.id, milestone_id)


# Activities


@router.post(
    "/milestones/{milestone_id}/activities",
    response_model=ActivityRead,
    status_code=status.HTTP_201_CREATED,
)
def add_activity(
    milestone_id: UUID, body: ActivityWrite, user: CurrentUser, session: SessionDep
) -> Activity:
    return service.add_activity(session, user.id, milestone_id, body)


@router.put("/activities/{activity_id}", response_model=ActivityRead)
def update_activity(
    activity_id: UUID, body: ActivityWrite, user: CurrentUser, session: SessionDep
) -> Activity:
    return service.update_activity(session, user.id, activity_id, body)


@router.put("/activities/{activity_id}/status", response_model=ActivityRead)
def set_activity_status(
    activity_id: UUID,
    body: ActivityStatusWrite,
    user: CurrentUser,
    session: SessionDep,
) -> Activity:
    return service.set_activity_status(session, user.id, activity_id, body.status)


@router.delete("/activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(activity_id: UUID, user: CurrentUser, session: SessionDep) -> None:
    service.delete_activity(session, user.id, activity_id)
