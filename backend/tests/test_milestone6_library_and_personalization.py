"""Milestone 6 tests for Scripture Library metadata, Character KG dossiers, and Journal CRUD."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.api.main import app


def test_library_collections_and_section_filtering() -> None:
    with TestClient(app) as client:
        resp = client.get("/v1/library/collections")
        assert resp.status_code == 200
        body = resp.json()
        assert body["corpus_verses"] == 60
        assert body["corpus_stories"] == 27
        items = {item["key"]: item for item in body["items"]}
        assert set(items.keys()) == {
            "Bhagavad Gita",
            "Valmiki Ramayana",
            "Mahabharata",
            "Pancha Mahakavyas",
        }
        gita = items["Bhagavad Gita"]
        assert gita["verified_verses"] == 32
        assert gita["expected_verses_total"] == 700
        assert gita["completeness_pct"] == 4.6
        assert gita["verification_status"] == "partial_starter_corpus"

        # Epics must never invent total expected verse counts or falsely claim complete
        for k in ("Valmiki Ramayana", "Mahabharata", "Pancha Mahakavyas"):
            assert items[k]["expected_verses_total"] is None
            assert items[k]["completeness_pct"] is None
            assert items[k]["verification_status"] == "partial_starter_corpus"

        # Section filter on /v1/verses
        sec_resp = client.get("/v1/verses?work=Bhagavad%20Gita&section=2&limit=50")
        assert sec_resp.status_code == 200
        sec_items = sec_resp.json()["items"]
        assert len(sec_items) >= 4
        assert all(v["work"] == "Bhagavad Gita" and v["section_number"] == "2" for v in sec_items)


def test_characters_include_kg_relations_and_reflection_delete() -> None:
    with TestClient(app) as client:
        ch_resp = client.get("/v1/characters")
        assert ch_resp.status_code == 200
        chars = {c["name"]: c for c in ch_resp.json()["items"]}
        assert "Arjuna" in chars
        assert len(chars["Arjuna"]["kg_relations"]) > 0
        assert len(chars["Arjuna"]["stories"]) >= 1

        # Create ephemeral session -> add reflection -> delete individual reflection -> verify isolation
        s_resp = client.post("/v1/session/create", json={"language": "en"})
        assert s_resp.status_code == 200
        sid = s_resp.json()["session_id"]

        add_r = client.post(
            f"/v1/session/{sid}/reflection",
            json={"note": "Milestone 6 test note", "category": "gratitude", "themes": []},
        )
        assert add_r.status_code == 200
        refs = add_r.json()["reflections"]
        assert len(refs) == 1
        rid = refs[0]["reflection_id"]

        del_r = client.delete(f"/v1/session/{sid}/reflection/{rid}")
        assert del_r.status_code == 200
        assert del_r.json()["reflections"] == []

        client.delete(f"/v1/session/{sid}")
