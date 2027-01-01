from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_same_place_is_matched():
    pair = {
        "name_a": "Joe's Cafe", "address_a": "12 King St", "category_a": "food",
        "name_b": "Joes Cafe", "address_b": "12 King Street", "category_b": "food",
    }
    response = client.post("/match", json=pair)
    assert response.status_code == 200
    assert response.json()["same"] is True
    
def test_different_places_are_not_matched():
    pair = {
        "name_a": "Joe's Cafe", "address_a": "12 King St", "category_a": "food",
        "name_b": "City Bank", "address_b": "15 Main St", "category_b": "finance",
    }
    response = client.post("/match", json=pair)
    assert response.status_code == 200
    assert response.json()["same"] is False
    
def test_blank_category_is_accepted():
    pair = {
        "name_a": "Joe's Cafe", "address_a": "12 King St", "category_a": "food",
        "name_b": "City Bank", "address_b": "15 Main St", "category_b": " ",
    }
    response = client.post("/match", json=pair)
    assert response.status_code == 200
    assert response.json()["same"] is False

def test_missing_category_is_rejected():
    pair = {
            "name_a": "Joe's Cafe", "address_a": "12 King St", "category_a": "food",
            "name_b": "City Bank", "address_b": "15 Main St",
        }
    response = client.post("/match", json=pair)
    assert response.status_code == 422
   