from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def test_signup_rejects_duplicate_and_accepts_new_student(monkeypatch):
    # Arrange
    activity = activities["Chess Club"]
    monkeypatch.setitem(activity, "participants", ["student@mergington.edu"])

    # Act
    duplicate_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"},
    )
    new_signup_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "another.student@mergington.edu"},
    )

    # Assert
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"] == "Student is already signed up"
    assert new_signup_response.status_code == 200
    assert "another.student@mergington.edu" in activity["participants"]
    refreshed_activities = client.get("/activities").json()
    assert "another.student@mergington.edu" in refreshed_activities["Chess Club"]["participants"]


def test_additional_activities_are_available():
    # Arrange
    expected_activities = {
        "Basketball Team",
        "Swimming Club",
        "Art Studio",
        "Drama Club",
        "Debate Team",
        "Science Club",
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert expected_activities.issubset(response.json())


def test_unregister_removes_participant(monkeypatch):
    # Arrange
    activity = activities["Chess Club"]
    monkeypatch.setitem(activity, "participants", ["student@mergington.edu"])

    # Act
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == "Unregistered student@mergington.edu from Chess Club"
    assert "student@mergington.edu" not in activity["participants"]


def test_unregister_returns_404_for_missing_activity_or_participant():
    # Arrange
    email = "student@mergington.edu"

    # Act
    missing_activity_response = client.delete(
        "/activities/Unknown Club/signup",
        params={"email": email},
    )
    missing_participant_response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": email},
    )

    # Assert
    assert missing_activity_response.status_code == 404
    assert missing_activity_response.json()["detail"] == "Activity not found"
    assert missing_participant_response.status_code == 404
    assert missing_participant_response.json()["detail"] == (
        "Student is not signed up for this activity"
    )
