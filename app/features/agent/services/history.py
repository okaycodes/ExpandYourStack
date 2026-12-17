"""Read retained practice through owning goal and path service interfaces."""
from dataclasses import replace

from sqlalchemy.orm import Session

from app.features.agent.errors import PracticeError
from app.features.agent.repository import challenge_history, challenge_tasks
from app.features.agent.schemas import HistoryContext, HistoryDetail, HistoryEntry
from app.features.goals.service import get_goal
from app.features.learning_paths.service import get_saved_steps
from app.features.progress import get_current_learning_path
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import LearnerProfileView


def read_history(session: Session, graph: SkillGraph, profile: LearnerProfileView,
                 goal_id: str | None, skill_id: str | None, challenge_id: str | None) -> HistoryContext:
    def reference(value: str | None) -> int | None:
        if value is None:
            return None
        parsed = int(value)
        if not 0 < parsed <= 2**63 - 1:
            raise ValueError
        return parsed

    try:
        goal_reference = reference(goal_id)
        goal = get_goal(session, profile.id, goal_reference if goal_reference is not None else profile.active_goal_id)
        skill = reference(skill_id)
        selected = reference(challenge_id)
        steps = dict(get_saved_steps(session, goal.id))
        if skill is not None and skill not in steps.values():
            raise ValueError
        path = get_current_learning_path(session, graph, profile=replace(profile, active_goal_id=goal.id, goal=goal.description))
        statuses = {step.skill.id: step.status.value for step in path.steps}
        all_history: list[HistoryEntry] = [HistoryEntry(challenge=item, skill=graph.get_skill(steps[item.step_id]).name,
                              skill_id=steps[item.step_id], status=statuses.get(steps[item.step_id], 'Excluded'))
                         for item in challenge_history(session, tuple(steps))]
        if skill is not None:
            history_skill = skill
        elif selected is not None:
            selected_entry = next((item for item in all_history if item['challenge'].id == selected), None)
            if selected_entry is None:
                raise ValueError
            history_skill = selected_entry['skill_id']
        else:
            history_skill = path.active_step.skill.id if path.active_step else None
        history: list[HistoryEntry] = [item for item in all_history
                                      if history_skill is not None and item['skill_id'] == history_skill]
        if selected is not None:
            practice = next((item for item in history if item['challenge'].id == selected), None)
            if practice is None:
                raise ValueError
        else:
            practice = next((item for item in history if item['skill_id'] == history_skill), None)
        detail: HistoryDetail | None
        if practice is not None:
            tasks = challenge_tasks(session, practice['challenge'].id)
            detail = HistoryDetail(**practice, tasks=tasks, goal=goal.description,
                can_complete=goal.id == profile.active_goal_id and practice['status'] == 'Active'
                and bool(tasks) and all(task.done for task in tasks))
        else:
            detail = None
        return HistoryContext(history=history, history_goal=goal, history_skill=skill, practice=detail)
    except (ValueError, TypeError) as error:
        raise PracticeError('This saved practice is unavailable. Open Coach to choose another exercise.') from error
