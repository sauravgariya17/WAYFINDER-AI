from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.trip import GeneratedItineraryPlan


def _register_and_login(client, name: str, email: str, password: str = "StrongPass123"):
    client.post(
        "/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    data = res.json()
    return {"Authorization": f"Bearer {data['access_token']}"}, data["user"]


def test_trip_crud_and_strict_ownership(client):
    h1, _ = _register_and_login(client, "Alice", "alice@example.com")
    h2, _ = _register_and_login(client, "Bob", "bob@example.com")

    start = date.today() + timedelta(days=5)
    end = start + timedelta(days=2)

    created = client.post(
        "/trips/",
        json={
            "title": "Rishikesh Escape",
            "origin_city": "Delhi",
            "start_date": str(start),
            "end_date": str(end),
            "travelers_count": 2,
            "budget": "15000.00",
        },
        headers=h1,
    )
    assert created.status_code == 201
    trip_id = created.json()["id"]
    assert created.json()["duration_days"] == 3

    # Bob cannot read, modify, or delete Alice's private trip (IDOR check)
    assert client.get(f"/trips/{trip_id}", headers=h2).status_code == 403
    assert client.put(f"/trips/{trip_id}", json={"title": "Hacked"}, headers=h2).status_code == 403
    assert client.delete(f"/trips/{trip_id}", headers=h2).status_code == 403

    # Invalid date range rejected
    bad = client.post(
        "/trips/",
        json={
            "title": "Backwards",
            "start_date": str(end),
            "end_date": str(start),
        },
        headers=h1,
    )
    assert bad.status_code == 422

    # Duplicate trip works
    dup = client.post(f"/trips/{trip_id}/duplicate", headers=h1)
    assert dup.status_code == 201
    assert "(Copy)" in dup.json()["title"]


def test_itinerary_builder_overlap_and_reorder(client):
    h1, _ = _register_and_login(client, "Alice", "alice2@example.com")
    start = date.today() + timedelta(days=3)
    trip = client.post(
        "/trips/",
        json={
            "title": "Jaipur Plan",
            "start_date": str(start),
            "end_date": str(start + timedelta(days=1)),
            "budget": "10000.00",
        },
        headers=h1,
    ).json()
    tid = trip["id"]

    # Day outside range rejected
    assert (
        client.post(
            f"/trips/{tid}/itinerary/days/5/items",
            json={"title": "Impossible Day"},
            headers=h1,
        ).status_code
        == 400
    )

    i1 = client.post(
        f"/trips/{tid}/itinerary/days/1/items",
        json={
            "title": "Amber Fort",
            "time_slot": "morning",
            "start_time": "09:00:00",
            "duration_minutes": 180,
            "estimated_cost": "500.00",
        },
        headers=h1,
    )
    assert i1.status_code == 201
    i2 = client.post(
        f"/trips/{tid}/itinerary/days/1/items",
        json={
            "title": "Hawa Mahal",
            "time_slot": "morning",
            "start_time": "10:30:00",
            "duration_minutes": 90,
            "estimated_cost": "200.00",
        },
        headers=h1,
    )
    assert i2.status_code == 201

    itin = client.get(f"/trips/{tid}/itinerary", headers=h1).json()
    assert Decimal(itin["total_estimated_cost"]) == Decimal("700.00")
    assert any("overlap" in w.lower() for w in itin["warnings"])

    reordered = client.put(
        f"/trips/{tid}/itinerary/days/1/reorder",
        json={"item_ids": [i2.json()["id"], i1.json()["id"]]},
        headers=h1,
    )
    assert reordered.status_code == 200
    assert reordered.json()[0]["id"] == i2.json()["id"]


def test_budget_decimal_math_and_categories(client):
    h1, _ = _register_and_login(client, "BudgetUser", "budget@example.com")
    start = date.today()
    trip = client.post(
        "/trips/",
        json={
            "title": "Goa Budget",
            "start_date": str(start),
            "end_date": str(start + timedelta(days=2)),
            "budget": "10000.00",
        },
        headers=h1,
    ).json()
    tid = trip["id"]

    client.post(
        f"/trips/{tid}/expenses/",
        json={
            "title": "Train Ticket",
            "category": "Transportation",
            "amount": "2450.55",
            "expense_date": str(start),
        },
        headers=h1,
    )
    client.post(
        f"/trips/{tid}/expenses/",
        json={
            "title": "Beach Shack Dinner",
            "category": "Food",
            "amount": "1549.45",
            "expense_date": str(start),
        },
        headers=h1,
    )
    summary = client.get(f"/trips/{tid}/expenses/summary", headers=h1).json()
    assert Decimal(summary["total_actual_spent"]) == Decimal("4000.00")
    assert Decimal(summary["remaining_budget"]) == Decimal("6000.00")
    assert summary["budget_used_percent"] == 40.0


def test_ai_itinerary_generation_and_schema_validation(client):
    h1, _ = _register_and_login(client, "AIUser", "ai@example.com")
    start = date.today() + timedelta(days=10)
    trip = client.post(
        "/trips/",
        json={
            "title": "AI Test Trip",
            "start_date": str(start),
            "end_date": str(start + timedelta(days=2)),
            "budget": "18000.00",
        },
        headers=h1,
    ).json()

    res = client.post(
        "/ai/generate-itinerary",
        json={
            "origin_city": "Delhi",
            "destinations": ["Rishikesh"],
            "start_date": str(start),
            "end_date": str(start + timedelta(days=2)),
            "travelers_count": 2,
            "budget": "18000.00",
            "travel_style": "adventure",
            "interests": ["rafting", "temples"],
            "apply_to_trip_id": trip["id"],
        },
        headers=h1,
    )
    assert res.status_code == 200
    plan = res.json()
    assert len(plan["days"]) == 3
    assert Decimal(plan["budget_breakdown"]["total_estimated"]) == Decimal("18000.00")

    # Saved to trip itinerary
    itin = client.get(f"/trips/{trip['id']}/itinerary", headers=h1).json()
    assert len(itin["days"][0]["items"]) >= 2

    # Invalid AI JSON must be caught by Pydantic
    with pytest.raises(ValidationError):
        GeneratedItineraryPlan.model_validate({"title": "Broken"})


def test_group_collaboration_roles_and_expense_split(client):
    h_owner, _ = _register_and_login(client, "Owner", "owner@example.com")
    h_editor, u_editor = _register_and_login(client, "Editor", "editor@example.com")
    h_viewer, _ = _register_and_login(client, "Viewer", "viewer@example.com")

    start = date.today()
    trip = client.post(
        "/trips/",
        json={
            "title": "Group Hampi Trip",
            "start_date": str(start),
            "end_date": str(start + timedelta(days=2)),
            "budget": "30000.00",
        },
        headers=h_owner,
    ).json()
    tid = trip["id"]

    inv_e = client.post(
        f"/trips/{tid}/invitations",
        json={"invitee_email": "editor@example.com", "role": "editor"},
        headers=h_owner,
    )
    assert inv_e.status_code == 201
    inv_v = client.post(
        f"/trips/{tid}/invitations",
        json={"invitee_email": "viewer@example.com", "role": "viewer"},
        headers=h_owner,
    )
    assert inv_v.status_code == 201

    # Accept invites
    assert (
        client.post(f"/invitations/{inv_e.json()['id']}/respond?action=accept", headers=h_editor).status_code
        == 200
    )
    assert (
        client.post(f"/invitations/{inv_v.json()['id']}/respond?action=accept", headers=h_viewer).status_code
        == 200
    )

    # Viewer can read & comment, cannot edit or delete
    assert client.get(f"/trips/{tid}", headers=h_viewer).status_code == 200
    assert (
        client.put(f"/trips/{tid}", json={"title": "Viewer Hack"}, headers=h_viewer).status_code
        == 403
    )
    assert (
        client.post(f"/trips/{tid}/comments", json={"content": "Excited!"}, headers=h_viewer).status_code
        == 201
    )

    # Editor can add equal-split expense across 3 members
    exp = client.post(
        f"/trips/{tid}/expenses/",
        json={
            "title": "Homestay",
            "category": "Accommodation",
            "amount": "100.00",
            "expense_date": str(start),
            "split_equally": True,
        },
        headers=h_editor,
    )
    assert exp.status_code == 201
    splits = exp.json()["splits"]
    assert len(splits) == 3
    assert sum(Decimal(s["share_amount"]) for s in splits) == Decimal("100.00")

    # Editor cannot delete the trip (owner only)
    assert client.delete(f"/trips/{tid}", headers=h_editor).status_code == 403


def test_social_journal_and_admin_rbac(client, admin_headers, user_headers):
    # Admin creates geography + destination
    c = client.post("/countries/", json={"name": "India", "code": "IN"}, headers=admin_headers).json()
    s = client.post("/states/", json={"name": "Goa", "country_id": c["id"]}, headers=admin_headers).json()
    ci = client.post("/cities/", json={"name": "Panaji", "state_id": s["id"]}, headers=admin_headers).json()
    d = client.post(
        "/destinations/",
        json={"name": "Fontainhas", "category": "Culture", "city_id": ci["id"]},
        headers=admin_headers,
    ).json()

    # Regular user can save destination and review
    assert (
        client.post("/saved-destinations", json={"destination_id": d["id"]}, headers=user_headers).status_code
        == 201
    )
    rev = client.post(
        "/reviews",
        json={"destination_id": d["id"], "rating": 5, "comment": "Colorful heritage lanes!"},
        headers=user_headers,
    )
    assert rev.status_code == 201
    summary = client.get(f"/reviews/destination/{d['id']}").json()
    assert summary["average_rating"] == 5.0

    # Journal rejects fake image mime/content
    bad_upload = client.post(
        "/journal/",
        data={
            "title": "Test Memory",
            "story": "Great sunset at the beach.",
            "memory_date": str(date.today()),
        },
        files={"photo": ("evil.txt", b"not an image", "text/plain")},
        headers=user_headers,
    )
    assert bad_upload.status_code == 400

    # Valid memory with minimal PNG magic bytes
    ok_mem = client.post(
        "/journal/",
        data={
            "title": "Panaji Morning",
            "story": "Walked through pastel Portuguese lanes.",
            "memory_date": str(date.today()),
            "mood": "Inspired",
        },
        files={"photo": ("pic.png", b"\x89PNG\r\n\x1a\nfakebody", "image/png")},
        headers=user_headers,
    )
    assert ok_mem.status_code == 201
    mem_id = ok_mem.json()["id"]
    assert ok_mem.json()["has_image"] is True

    # Delete memory removes record & file
    assert client.delete(f"/journal/{mem_id}", headers=user_headers).status_code == 204

    # Admin stats RBAC
    assert client.get("/admin/stats", headers=user_headers).status_code == 403
    stats = client.get("/admin/stats", headers=admin_headers)
    assert stats.status_code == 200
    assert stats.json()["total_destinations"] == 1


def test_chat_assistant_history(client):
    h1, _ = _register_and_login(client, "ChatUser", "chat@example.com")
    res = client.post(
        "/ai/chat",
        json={"message": "How can I save money on my trip?"},
        headers=h1,
    )
    assert res.status_code == 200
    sid = res.json()["session_id"]
    assert "budget" in res.json()["assistant_message"]["content"].lower()

    hist = client.get("/ai/chat/history", params={"session_id": sid}, headers=h1)
    assert hist.status_code == 200
    assert len(hist.json()) == 2
