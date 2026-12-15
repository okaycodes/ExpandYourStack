from html.parser import HTMLParser

from app.features.skill_catalog import Skill


class LearningPathParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.steps: list[tuple[str, str]] = []
        self._in_path = False
        self._current_step: dict[str, str] | None = None
        self._capturing: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "section" and attributes.get("id") == "learning-path":
            self._in_path = True
        elif self._in_path and tag == "li" and "learning-path-step" in classes:
            self._current_step = {"name": "", "status": ""}
        elif self._current_step is not None and tag == "h3":
            self._capturing = "name"
        elif self._current_step is not None and "step-status" in classes:
            self._capturing = "status"

    def handle_data(self, data: str) -> None:
        if self._current_step is not None and self._capturing is not None:
            self._current_step[self._capturing] += data

    def handle_endtag(self, tag: str) -> None:
        if tag in {"h3", "span"}:
            self._capturing = None
        elif tag == "li" and self._current_step is not None:
            self.steps.append(
                (
                    self._current_step["name"].strip(),
                    self._current_step["status"].strip(),
                )
            )
            self._current_step = None
        elif tag == "section" and self._in_path:
            self._in_path = False


class FakeGoalSkillSuggestionProvider:
    def __init__(self, result: object) -> None:
        self.result = result
        self.calls: list[tuple[str, tuple[tuple[int, str], ...]]] = []

    def suggest_goal_skill_ids(
        self, goal: str, catalog: tuple[Skill, ...]
    ) -> object:
        self.calls.append((goal, tuple((skill.id, skill.name) for skill in catalog)))
        if isinstance(self.result, Exception):
            raise self.result
        return self.result
