from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def test_signup_rejects_duplicate_and_accepts_new_student(monkeypatch):
    activity = activities["Chess Club"]
    monkeypatch.setitem(activity, "participants", ["student@mergington.edu"])

    duplicate_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"},
    )
    new_signup_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "another.student@mergington.edu"},
    )

    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"] == "Student is already signed up"
    assert new_signup_response.status_code == 200
    assert "another.student@mergington.edu" in activity["participants"]


def test_additional_activities_are_available():
    response = client.get("/activities")

    assert response.status_code == 200
    assert {
        "Basketball Team",
        "Swimming Club",
        "Art Studio",
        "Drama Club",
        "Debate Team",
        "Science Club",
    }.issubset(response.json())
