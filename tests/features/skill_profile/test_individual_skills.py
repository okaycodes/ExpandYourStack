import re

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.features.gap_analysis.test_gap_analysis import GoalRequirementParser
from tests.helpers import (
    FakeGoalSkillSuggestionProvider,
    LearningPathParser,
    SkillTableParser,
    dialog_contents,
)


@pytest.fixture
def provider():
    return FakeGoalSkillSuggestionProvider([])


def profile_client(database, provider):
    return TestClient(
        create_app(database_path=database, goal_skill_suggestion_provider=provider)
    )


def summary(response):
    return [value.strip() for value in re.findall(r"<dd>(.*?)</dd>", response.text, re.S)]


def test_skill_forms_document_required_fields_and_add_defaults(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        paths = client.get("/openapi.json").json()["paths"]
        add = paths["/profile/skills"]["post"]["requestBody"]["content"]
        edit = paths["/profile/skills/{skill_id}"]["put"]["requestBody"]["content"]
        form = "application/x-www-form-urlencoded"
        new = add[form]["schema"]
        assert new["required"] == ["skill_id"]
        assert new["properties"]["proficiency"]["default"] == "Basic"
        assert new["properties"]["years_experience"]["default"] == 0
        assert set(edit[form]["schema"]["required"]) == {"proficiency", "years_experience"}


def test_summary_includes_every_skill_and_zero_years(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        assert summary(client.get("/profile")) == ["3", "1", "2", "0.7 yrs"]
        client.post("/progress/75")
        client.post("/progress/221")
        assert summary(client.get("/profile")) == ["5", "1", "4", "0.4 yrs"]
        client.post("/profile/skills/7")
        assert summary(client.get("/profile")) == ["4", "0", "4", "0.0 yrs"]
        for skill_id in (9, 26, 75, 221):
            client.post(f"/profile/skills/{skill_id}")
        empty = client.get("/profile")
        assert summary(empty) == ["0", "0", "0", "—"]
        assert "Add your first skill" in empty.text


def test_add_saves_details_and_excludes_held_skills(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        added = client.post(
            "/profile/skills",
            data={"skill_id": 33, "proficiency": "Advanced", "years_experience": 4},
            headers={"HX-Request": "true"},
        )
        assert summary(added) == ["4", "2", "2", "1.5 yrs"]
        assert "Skill added." in added.text
        assert 'value="33">Node.js' not in added.text
        assert provider.calls == []


def test_edit_preserves_manual_requirements_and_survives_restart(tmp_path, provider):
    database = tmp_path / "learner.db"
    with profile_client(database, provider) as client:
        client.post("/goal/skills", data={"skill_id": 33})
        before = client.get("/goal/requirements").text
        edited = client.put(
            "/profile/skills/7",
            data={"proficiency": "Expert", "years_experience": 9},
            headers={"HX-Request": "true"},
        )
        assert edited.status_code == 200
        assert edited.headers["HX-Trigger-After-Swap"] == "profileChanged"
        assert "Skill updated." in edited.text
        assert summary(edited) == ["3", "1", "2", "3.0 yrs"]
        assert client.get("/goal/requirements").text == before
        assert provider.calls == []

    with profile_client(database, provider) as client:
        profile = client.get("/profile")
        assert summary(profile) == ["3", "1", "2", "3.0 yrs"]
        table = SkillTableParser()
        table.feed(profile.text)
        assert table.rows == [
            "JavaScript Expert 9 years",
            "React.js Basic 0 years",
            "TypeScript Basic 0 years",
        ]


def test_profile_offers_individual_dialogs_and_warns_only_for_requirements(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        for skill_id in (75, 386):
            client.post(f"/progress/{skill_id}")
        page = client.get("/profile").text
        assert "My Skill Profile" in page
        assert "Save profile" not in page
        assert 'name="goal"' not in page
        assert 'hx-put="/profile/skills/7"' in page
        for skill_id, name in [(75, "Python"), (386, "QA"), (7, "JavaScript")]:
            dialog = dialog_contents(page, f"remove-{skill_id}")
            assert name in dialog
            assert ("progress" in dialog and "learning path" in dialog) == (skill_id != 7)


def test_invalid_skills_are_retryable_without_partial_writes(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        before = client.get("/profile").text
        for years in ("-1", "1.5", "", str(2**63)):
            invalid = client.post(
                "/profile/skills",
                data={"skill_id": 33, "proficiency": "Advanced", "years_experience": years},
                headers={"HX-Request": "true"},
            )
            assert invalid.status_code == 422
            assert "HX-Trigger-After-Swap" not in invalid.headers
        assert client.get("/profile").text == before


def test_html_form_preserves_invalid_draft_then_redirects_after_retry(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        for url in ("/profile/skills", "/profile/skills/7/edit"):
            data = {"skill_id": 33, "proficiency": "Advanced", "years_experience": "1.5"}
            invalid = client.post(url, data=data, headers={"Accept": "text/html"})
            assert invalid.status_code == 422
            assert 'value="1.5"' in invalid.text
            assert 'value="Advanced" selected' in " ".join(invalid.text.split())
            assert "whole years" in invalid.text
            saved = client.post(url, data={**data, "years_experience": "1"})
            assert saved.history[0].status_code == 303
            assert saved.url.path == "/profile"
        assert "Skill updated." in saved.text
        assert summary(saved) == ["4", "2", "2", "0.5 yrs"]


@pytest.mark.parametrize(
    "form_url, method, action",
    [
        ("/profile/skills", "POST", "/profile/skills"),
        ("/profile/skills/7/edit", "PUT", "/profile/skills/7"),
    ],
)
def test_htmx_retry_after_html_error_restores_reloadable_profile(
    tmp_path, provider, form_url, method, action
):
    with profile_client(tmp_path / "learner.db", provider) as client:
        data = {"proficiency": "Advanced", "years_experience": "1.5"}
        if method == "POST":
            data["skill_id"] = "33"
        invalid = client.post(form_url, data=data, headers={"Accept": "text/html"})
        assert invalid.status_code == 422
        assert 'hx-replace-url="/profile"' in invalid.text
        saved = client.request(
            method, action, data={**data, "years_experience": "4"},
            headers={"HX-Request": "true", "HX-Current-URL": str(invalid.url)},
        )
        assert saved.status_code == 200
        assert saved.headers["HX-Trigger-After-Swap"] == "profileChanged"
        refreshed = client.get("/profile")
        assert refreshed.status_code == 200
        assert summary(refreshed) == summary(saved)
        assert "whole years" not in refreshed.text


def test_duplicate_add_and_stale_edit_do_not_replace_saved_data(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        before = client.get("/profile").text
        data = {"proficiency": "Expert", "years_experience": "9"}
        duplicate = client.post("/profile/skills", data={"skill_id": "7", **data})
        assert duplicate.status_code == 422
        missing = client.put("/profile/skills/33", data=data, headers={"HX-Request": "true"})
        assert missing.status_code == 422
        assert "HX-Trigger-After-Swap" not in missing.headers
        stale = client.post("/profile/skills/33/edit", data=data, headers={"Accept": "text/html"})
        assert stale.status_code == 422
        assert "no longer in your profile" in stale.text
        assert client.get("/profile").text == before
        assert provider.calls == []


def test_removal_reopens_required_steps_and_updates_other_views(tmp_path, provider):
    with profile_client(tmp_path / "learner.db", provider) as client:
        for skill_id in (75, 386):
            client.post("/profile/skills", data={"skill_id": skill_id})
        assert "2 of 9 skills" in client.get("/").text
        for skill_id in (75, 386, 7):
            response = client.delete(
                f"/profile/skills/{skill_id}", headers={"HX-Request": "true"}
            )
            assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
        assert summary(response) == ["2", "0", "2", "0.0 yrs"]
        assert "0 of 9 skills" in client.get("/").text
        graph = GoalRequirementParser()
        graph.feed(client.get("/skill-gap-analysis").text)
        for name, kind in (("Python", "Goal skill"), ("QA", "Prerequisite")):
            assert graph.requirements[name]["kind"] == kind
            assert graph.requirements[name]["status"] == "Missing"
        path = LearningPathParser()
        path.feed(client.get("/learning-path").text)
        assert path.steps[0] == ("Python", "Active")
        assert 'id="coach-recommendation">Python' in client.get("/ai-learning-coach").text
        assert provider.calls == []
