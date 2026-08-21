from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.db import supabase
from app.schemas import UpcomingTripCreate, UpcomingTripUpdate, UpcomingTripOut

router = APIRouter(prefix="/trips", tags=["Upcoming Trips (Next Trip)"]) 
TABLE = "upcoming_trips"


@router.post("", response_model=UpcomingTripOut)
def create_trip(payload: UpcomingTripCreate):
    """Admin: add a new upcoming trip card."""
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    return res.data[0]


@router.get("", response_model=list[UpcomingTripOut])
def list_trips(
    trip_timing: Optional[str] = Query(None, description="'next' or 'later'"),
    category: Optional[str] = Query(None),
    registration_status: Optional[str] = Query(None, description="'open' or 'closed'"),
):
    """Public: list trips for the frontend, with optional filters for the cards grid."""
    q = supabase.table(TABLE).select("*")
    if trip_timing:
        q = q.eq("trip_timing", trip_timing)
    if category:
        q = q.eq("category", category)
    if registration_status:
        q = q.eq("registration_status", registration_status)
    res = q.order("created_at", desc=True).execute()
    return res.data


@router.get("/{trip_id}", response_model=UpcomingTripOut)
def get_trip(trip_id: str):
    res = supabase.table(TABLE).select("*").eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Trip not found")
    return res.data[0]


@router.put("/{trip_id}", response_model=UpcomingTripOut)
def update_trip(trip_id: str, payload: UpcomingTripUpdate):
    """Admin: edit a trip (e.g. flip registration_status to 'closed', or trip_timing 'later' -> 'next')."""
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    res = supabase.table(TABLE).update(updates).eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Trip not found")
    return res.data[0]


@router.delete("/{trip_id}")
def delete_trip(trip_id: str):
    res = supabase.table(TABLE).delete().eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"deleted": True, "id": trip_id}
