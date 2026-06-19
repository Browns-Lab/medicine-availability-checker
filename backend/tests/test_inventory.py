# pyrefly: ignore [missing-import]
import pytest
from datetime import datetime, timezone
from app.models import Medicine, Pharmacy, Inventory

class MockRow:
    """
    Helper class to mock database row results.
    """
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

def test_search_medicine_success(client, mock_db):
    """
    Verify that GET /api/medicines/search returns 200 and matches the expected format.
    """
    # Arrange: Setup mock return values for query
    mock_medicine = Medicine(
        id=1,
        name="Amoxicillin",
        generic_name="Amoxicillin",
        manufacturer="Sandoz",
        created_at=datetime.now(timezone.utc)
    )
    # mock_db.query().filter().all()
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_medicine]

    # Act: Request endpoint
    response = client.get("/api/medicines/search?q=Amox")

    # Assert
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    assert json_data[0]["id"] == 1
    assert json_data[0]["name"] == "Amoxicillin"
    assert json_data[0]["generic_name"] == "Amoxicillin"
    assert json_data[0]["manufacturer"] == "Sandoz"
    
    # Verify DB was queried correctly
    mock_db.query.assert_called_with(Medicine)

def test_update_inventory_validation_error(client):
    """
    Verify that PUT /api/inventory fails with 422 if parameters are invalid.
    """
    # Case 1: Negative stock count
    invalid_payload_1 = {
        "pharmacy_id": 1,
        "medicine_id": 1,
        "stock_count": -5
    }
    response1 = client.put("/api/inventory", json=invalid_payload_1)
    assert response1.status_code == 422
    
    # Case 2: Missing medicine_id
    invalid_payload_2 = {
        "pharmacy_id": 1,
        "stock_count": 20
    }
    response2 = client.put("/api/inventory", json=invalid_payload_2)
    assert response2.status_code == 422

def test_nearby_pharmacies_proximity(client, mock_db):
    """
    Verify that GET /api/pharmacies/nearby returns 200 and maps nearby pharmacy objects properly.
    """
    # Arrange: Setup mock returned rows from the raw SQL execution
    mock_row = MockRow(
        id=4,
        name="SoHo Wellness Pharmacy",
        latitude=40.7215,
        longitude=-74.0018,
        address="462 Broadway, New York, NY 10013",
        phone="+1-212-555-0482",
        stock_count=60,
        distance=0.2625
    )
    mock_db.execute.return_value.fetchall.return_value = [mock_row]

    # Act: Request endpoint with valid lat/lng/radius coordinates
    response = client.get("/api/pharmacies/nearby?medicine_id=1&lat=40.7250&lng=-74.0000&radius=10&unit=miles")

    # Assert
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    
    pharmacy = json_data[0]
    assert pharmacy["id"] == 4
    assert pharmacy["name"] == "SoHo Wellness Pharmacy"
    assert pharmacy["latitude"] == 40.7215
    assert pharmacy["longitude"] == -74.0018
    assert pharmacy["address"] == "462 Broadway, New York, NY 10013"
    assert pharmacy["phone"] == "+1-212-555-0482"
    assert pharmacy["stock_count"] == 60
    assert pharmacy["distance"] == 0.26  # Verify rounding (round(0.2625, 2) = 0.26)
    assert pharmacy["distance_unit"] == "miles"

    # Verify SQL query executed on mock_db
    mock_db.execute.assert_called_once()
