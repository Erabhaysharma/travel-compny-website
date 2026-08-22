from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import PreviousTripCreate, PreviousTripUpdate, PreviousTripOut
from app.services.gallery_service import sync_gallery_for_row

router = APIRouter(prefix="/previous-trips", tags=["Previous Trips"])
TABLE = "previous_trips"


@router.post("", response_model=PreviousTripOut)
def create_previous_trip(payload: PreviousTripCreate):
    """
    Admin: log a completed trip. If a Drive link is set, images are fetched
    right away for immediate feedback -- and the background scheduler will
    keep re-checking it automatically after that, so new photos added to
    the folder later still show up without anyone touching the API again.
    """
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    row = res.data[0]
    if row.get("gallery_drive_link"):
        try:
            row = sync_gallery_for_row(TABLE, row)
        except Exception:
            pass  # not fatal -- the background sync will retry within a few minutes
    return row


@router.get("", response_model=list[PreviousTripOut])
def list_previous_trips():
    """Public: list past trips for the frontend."""
    res = supabase.table(TABLE).select("*").order("trip_date", desc=True).execute()
    return res.data


@router.get("/{trip_id}", response_model=PreviousTripOut)
def get_previous_trip(trip_id: str):
    res = supabase.table(TABLE).select("*").eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Previous trip not found")
    return res.data[0]


@router.put("/{trip_id}", response_model=PreviousTripOut)
def update_previous_trip(trip_id: str, payload: PreviousTripUpdate):
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    res = supabase.table(TABLE).update(updates).eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Previous trip not found")
    row = res.data[0]
    if "gallery_drive_link" in updates:
        try:
            row = sync_gallery_for_row(TABLE, row)
        except Exception:
            pass
    return row


@router.post("/{trip_id}/sync-gallery", response_model=PreviousTripOut)
def resync_gallery(trip_id: str):
    """
    Optional: force an immediate re-sync instead of waiting for the next
    scheduled run. Not required for normal use -- the background job
    already covers this automatically every few minutes.
    """
    res = supabase.table(TABLE).select("*").eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Previous trip not found")
    try:
        row = sync_gallery_for_row(TABLE, res.data[0])
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not sync gallery from Drive: {e}")
    return row


@router.delete("/{trip_id}")
def delete_previous_trip(trip_id: str):
    res = supabase.table(TABLE).delete().eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Previous trip not found")
    return {"deleted": True, "id": trip_id}