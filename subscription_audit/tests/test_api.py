def test_create_and_list_subscription(client):
    resp = client.post("/api/subscriptions", json={"name": "Netflix", "cost": 15.49})
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "Netflix"
    assert body["status"] == "active"
    # known provider should prefill category and cancel info
    assert body["category"] == "streaming"
    assert body["cancel_url"]

    listed = client.get("/api/subscriptions").json()
    assert len(listed) == 1
    assert listed[0]["name"] == "Netflix"


def test_create_unknown_provider_has_no_prefill(client):
    resp = client.post(
        "/api/subscriptions", json={"name": "My Local Gym", "cost": 40, "category": "fitness"}
    )
    body = resp.json()
    assert body["cancel_url"] is None
    assert body["category"] == "fitness"


def test_one_tap_cancel_flow(client):
    created = client.post("/api/subscriptions", json={"name": "Spotify", "cost": 11.99}).json()
    sub_id = created["id"]

    cancel_resp = client.post(f"/api/subscriptions/{sub_id}/cancel")
    assert cancel_resp.status_code == 200
    cancel_body = cancel_resp.json()
    assert cancel_body["subscription"]["status"] == "cancel_requested"
    assert cancel_body["cancel_instructions"]

    confirm_resp = client.post(f"/api/subscriptions/{sub_id}/confirm-cancelled")
    assert confirm_resp.status_code == 200
    assert confirm_resp.json()["status"] == "cancelled"
    assert confirm_resp.json()["cancelled_at"] is not None


def test_cannot_cancel_already_cancelled_subscription(client):
    created = client.post("/api/subscriptions", json={"name": "Hulu", "cost": 7.99}).json()
    sub_id = created["id"]
    client.post(f"/api/subscriptions/{sub_id}/cancel")
    client.post(f"/api/subscriptions/{sub_id}/confirm-cancelled")

    resp = client.post(f"/api/subscriptions/{sub_id}/cancel")
    assert resp.status_code == 400


def test_reactivate_subscription(client):
    created = client.post("/api/subscriptions", json={"name": "Disney+", "cost": 9.99}).json()
    sub_id = created["id"]
    client.post(f"/api/subscriptions/{sub_id}/cancel")

    reactivated = client.post(f"/api/subscriptions/{sub_id}/reactivate").json()
    assert reactivated["status"] == "active"
    assert reactivated["cancel_requested_at"] is None


def test_audit_summary_reflects_active_subscriptions(client):
    client.post(
        "/api/subscriptions",
        json={"name": "Netflix", "cost": 15.0, "billing_cycle": "monthly"},
    )
    client.post(
        "/api/subscriptions",
        json={"name": "Adobe Creative Cloud", "cost": 240.0, "billing_cycle": "yearly"},
    )

    summary = client.get("/api/audit").json()
    assert summary["total_active"] == 2
    assert summary["total_monthly_cost"] == 35.0  # 15 + 240/12
    assert summary["total_yearly_cost"] == 420.0


def test_delete_subscription(client):
    created = client.post("/api/subscriptions", json={"name": "Temp", "cost": 5}).json()
    sub_id = created["id"]
    resp = client.delete(f"/api/subscriptions/{sub_id}")
    assert resp.status_code == 204
    assert client.get("/api/subscriptions").json() == []


def test_get_missing_subscription_404(client):
    resp = client.get("/api/subscriptions/999")
    assert resp.status_code == 404
