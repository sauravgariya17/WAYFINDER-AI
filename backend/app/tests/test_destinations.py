def test_destination_write_requires_admin(client, user_headers):
    assert (
        client.post("/countries/", json={"name": "India", "code": "IN"}).status_code
        == 401
    )
    assert (
        client.post(
            "/countries/",
            json={"name": "India", "code": "IN"},
            headers=user_headers,
        ).status_code
        == 403
    )


def test_full_destination_hierarchy_and_search(client, admin_headers):
    # Create Country
    country = client.post(
        "/countries/",
        json={"name": "India", "code": "in", "currency_code": "inr", "continent": "Asia"},
        headers=admin_headers,
    )
    assert country.status_code == 201
    country_id = country.json()["id"]
    assert country.json()["code"] == "IN"

    # Duplicate country rejected
    dup = client.post(
        "/countries/",
        json={"name": "India", "code": "IN"},
        headers=admin_headers,
    )
    assert dup.status_code == 409

    # Create State
    state = client.post(
        "/states/",
        json={"name": "Uttarakhand", "code": "UK", "country_id": country_id},
        headers=admin_headers,
    )
    assert state.status_code == 201
    state_id = state.json()["id"]

    # Create City
    city = client.post(
        "/cities/",
        json={
            "name": "Rishikesh",
            "state_id": state_id,
            "latitude": 30.0869,
            "longitude": 78.2676,
            "is_popular": True,
        },
        headers=admin_headers,
    )
    assert city.status_code == 201
    city_id = city.json()["id"]

    # Create Destinations
    d1 = client.post(
        "/destinations/",
        json={
            "name": "Triveni Ghat",
            "category": "Spiritual",
            "description": "Sacred riverfront ghat",
            "latitude": 30.1033,
            "longitude": 78.2948,
            "entry_fee": "0.00",
            "is_featured": True,
            "city_id": city_id,
        },
        headers=admin_headers,
    )
    assert d1.status_code == 201
    d1_id = d1.json()["id"]

    d2 = client.post(
        "/destinations/",
        json={
            "name": "Neer Garh Waterfall",
            "category": "Nature",
            "latitude": 30.1449,
            "longitude": 78.3340,
            "entry_fee": "50.00",
            "is_hidden_gem": True,
            "city_id": city_id,
        },
        headers=admin_headers,
    )
    assert d2.status_code == 201

    # Public search & filters
    listed = client.get("/destinations/", params={"q": "Triveni"})
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["items"][0]["city_name"] == "Rishikesh"
    assert listed.json()["items"][0]["state_name"] == "Uttarakhand"

    featured = client.get("/destinations/featured")
    assert featured.status_code == 200
    assert len(featured.json()) == 1

    gems = client.get("/destinations/hidden-gems")
    assert gems.status_code == 200
    assert gems.json()[0]["name"] == "Neer Garh Waterfall"

    nearby = client.get(f"/destinations/{d1_id}/nearby", params={"radius_km": 20})
    assert nearby.status_code == 200
    assert len(nearby.json()) == 1
    assert nearby.json()[0]["distance_km"] > 0

    # Delete country cascades cleanly
    del_res = client.delete(f"/destinations/{d1_id}", headers=admin_headers)
    assert del_res.status_code == 204
    assert client.get(f"/destinations/{d1_id}").status_code == 404
