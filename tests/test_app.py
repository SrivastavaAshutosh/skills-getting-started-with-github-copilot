from app import activities

CHESS = "Chess Club"


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_with_expected_fields(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert {"Chess Club", "Programming Class", "Gym Class"} <= set(data)
    for details in data.values():
        assert set(details) == {
            "description", "schedule", "max_participants", "participants"}


def test_signup_adds_participant(client):
    response = client.post(
        f"/activities/{CHESS}/signup", params={"email": "new@mergington.edu"})

    assert response.status_code == 200
    assert "new@mergington.edu" in activities[CHESS]["participants"]


def test_signup_unknown_activity_returns_404(client):
    response = client.post(
        "/activities/Nope/signup", params={"email": "a@mergington.edu"})

    assert response.status_code == 404


def test_signup_duplicate_returns_400(client):
    response = client.post(
        f"/activities/{CHESS}/signup", params={"email": "michael@mergington.edu"})

    assert response.status_code == 400
    assert activities[CHESS]["participants"].count("michael@mergington.edu") == 1


def test_signup_full_activity_returns_400(client):
    activities[CHESS]["max_participants"] = len(activities[CHESS]["participants"])

    response = client.post(
        f"/activities/{CHESS}/signup", params={"email": "late@mergington.edu"})

    assert response.status_code == 400
    assert "late@mergington.edu" not in activities[CHESS]["participants"]


def test_unregister_removes_participant(client):
    response = client.delete(
        f"/activities/{CHESS}/signup", params={"email": "michael@mergington.edu"})

    assert response.status_code == 200
    assert "michael@mergington.edu" not in activities[CHESS]["participants"]


def test_unregister_unknown_activity_returns_404(client):
    response = client.delete(
        "/activities/Nope/signup", params={"email": "a@mergington.edu"})

    assert response.status_code == 404


def test_unregister_not_signed_up_returns_404(client):
    response = client.delete(
        f"/activities/{CHESS}/signup", params={"email": "ghost@mergington.edu"})

    assert response.status_code == 404


def test_signup_then_unregister_round_trip(client):
    email = "round@mergington.edu"

    client.post(f"/activities/{CHESS}/signup", params={"email": email})
    assert email in client.get("/activities").json()[CHESS]["participants"]

    client.delete(f"/activities/{CHESS}/signup", params={"email": email})
    assert email not in client.get("/activities").json()[CHESS]["participants"]
