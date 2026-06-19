# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from app.database import get_db 
from app.schemas import PharmacyNearbyResponse

router = APIRouter(prefix="/pharmacies", tags=["pharmacies"])

@router.get("/nearby", response_model=List[PharmacyNearbyResponse])
def get_nearby_pharmacies(
    medicine_id: int = Query(..., description="ID of the medicine"),
    lat: float = Query(..., ge=-90.0, le=90.0, description="Patient's latitude coordinate"),
    lng: float = Query(..., ge=-180.0, le=180.0, description="Patient's longitude coordinate"),
    radius: float = Query(10.0, gt=0.0, description="Search radius distance"),
    unit: str = Query("miles", pattern="^(miles|km)$", description="Unit of distance (miles or km)"),
    db: Session = Depends(get_db)
):
    """
    Find pharmacies within a given radius of coordinates that have stock > 0 for a medicine.
    Calculates the distance mathematically in SQL using the Spherical Law of Cosines.
    """
    # Earth radius in selected unit
    earth_radius = 3959.0 if unit == "miles" else 6371.0

    # Spherical Law of Cosines to calculate great-circle distance.
    # Uses LEAST(GREATEST(..., -1.0), 1.0) to prevent precision-based domain errors in acos().
    query_str = text("""
        SELECT 
            p.id, 
            p.name, 
            p.latitude, 
            p.longitude, 
            p.address, 
            p.phone, 
            i.stock_count,
            ( :earth_radius * acos(
                LEAST(GREATEST(
                    sin(radians(:lat)) * sin(radians(p.latitude)) + 
                    cos(radians(:lat)) * cos(radians(p.latitude)) * cos(radians(p.longitude) - radians(:lng)),
                    -1.0
                ), 1.0)
            ) ) AS distance
        FROM pharmacies p
        JOIN inventory i ON p.id = i.pharmacy_id
        WHERE i.medicine_id = :medicine_id
          AND i.stock_count > 0
          AND ( :earth_radius * acos(
                LEAST(GREATEST(
                    sin(radians(:lat)) * sin(radians(p.latitude)) + 
                    cos(radians(:lat)) * cos(radians(p.latitude)) * cos(radians(p.longitude) - radians(:lng)),
                    -1.0
                ), 1.0)
            ) ) <= :radius
        ORDER BY distance ASC;
    """)

    results = db.execute(query_str, {
        "earth_radius": earth_radius,
        "lat": lat,
        "lng": lng,
        "medicine_id": medicine_id,
        "radius": radius
    }).fetchall()

    # Map raw SQL query row values to the schema
    nearby_pharmacies = []
    for row in results:
        nearby_pharmacies.append(
            PharmacyNearbyResponse(
                id=row.id,
                name=row.name,
                latitude=row.latitude,
                longitude=row.longitude,
                address=row.address,
                phone=row.phone,
                stock_count=row.stock_count,
                distance=round(row.distance, 2),
                distance_unit=unit
            )
        )

    return nearby_pharmacies
