def test_update_profile_partial(client, headers):
    r = client.put("/api/profile", headers=headers, json={"course": "M.Sc. Data Science", "daily_study_hours": 5})
    assert r.status_code == 200
    body = client.get("/api/profile", headers=headers).get_json()
    assert body["course"] == "M.Sc. Data Science" and body["daily_study_hours"] == 5.0 and body["name"] == "Asha"


def test_profile_cross_field_validation_and_rollback(client, headers):
    r = client.put("/api/profile", headers=headers, json={"preferred_start_time": "22:00"})
    assert r.status_code == 422
    assert client.get("/api/profile", headers=headers).get_json()["preferred_start_time"] == "09:00"
    r = client.put("/api/profile", headers=headers, json={"min_session_minutes": 90})  # min > session(60)
    assert r.status_code == 422


def test_profile_rejects_bad_types(client, headers):
    r = client.put("/api/profile", headers=headers, json={"daily_study_hours": "lots", "preferred_end_time": "25:99"})
    assert r.status_code == 422
    assert set(r.get_json()["details"]) == {"daily_study_hours", "preferred_end_time"}


def test_preferences_update(client, headers):
    r = client.put("/api/preferences", headers=headers, json={"theme": "dark", "reminder_lead_minutes": 30})
    assert r.get_json()["theme"] == "dark"
    assert client.put("/api/preferences", headers=headers, json={"theme": "neon"}).status_code == 422


def test_availability_crud_and_validation(client, headers):
    good = {"day_of_week": 0, "start_time": "09:00", "end_time": "13:00", "kind": "college", "label": "Lectures"}
    created = client.post("/api/availability", headers=headers, json=good)
    assert created.status_code == 201
    bid = created.get_json()["id"]
    assert client.post("/api/availability", headers=headers, json={**good, "end_time": "08:00"}).status_code == 422
    assert client.put(f"/api/availability/{bid}", headers=headers, json={"end_time": "08:00"}).status_code == 422
    assert client.put(f"/api/availability/{bid}", headers=headers, json={"end_time": "14:00"}).status_code == 200
    assert len(client.get("/api/availability", headers=headers).get_json()) == 1
    assert client.delete(f"/api/availability/{bid}", headers=headers).status_code == 204


def test_subject_and_topic_crud(client, headers):
    s = client.post("/api/subjects", headers=headers, json={"name": "Machine Learning", "difficulty": 4}).get_json()
    assert client.post("/api/subjects", headers=headers, json={"name": "Machine Learning"}).status_code == 409
    t = client.post(f"/api/subjects/{s['id']}/topics", headers=headers, json={"name": "SVMs"})
    assert t.status_code == 201
    listed = client.get("/api/subjects", headers=headers).get_json()
    assert listed[0]["topics"][0]["name"] == "SVMs"
    assert client.put(f"/api/topics/{t.get_json()['id']}", headers=headers, json={"status": "completed"}).status_code == 200
    assert client.post("/api/subjects", headers=headers, json={"name": "X", "difficulty": 9}).status_code == 422
    assert client.delete(f"/api/subjects/{s['id']}", headers=headers).status_code == 204


def test_users_cannot_access_each_others_data(client, headers, other_headers):
    s = client.post("/api/subjects", headers=headers, json={"name": "Maths"}).get_json()
    t = client.post(f"/api/subjects/{s['id']}/topics", headers=headers, json={"name": "Calculus"}).get_json()
    a = client.post("/api/availability", headers=headers,
                    json={"day_of_week": 1, "start_time": "10:00", "end_time": "11:00"}).get_json()
    # Reads, writes, deletes, and sub-resource creation by user B all 404.
    assert client.get(f"/api/subjects/{s['id']}", headers=other_headers).status_code == 404
    assert client.put(f"/api/subjects/{s['id']}", headers=other_headers, json={"name": "Hacked"}).status_code == 404
    assert client.delete(f"/api/subjects/{s['id']}", headers=other_headers).status_code == 404
    assert client.post(f"/api/subjects/{s['id']}/topics", headers=other_headers, json={"name": "x"}).status_code == 404
    assert client.put(f"/api/topics/{t['id']}", headers=other_headers, json={"name": "x"}).status_code == 404
    assert client.delete(f"/api/availability/{a['id']}", headers=other_headers).status_code == 404
    assert client.get("/api/subjects", headers=other_headers).get_json() == []
    assert client.get("/api/subjects", headers=headers).get_json()[0]["name"] == "Maths"
