from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import PreviousTripCreate, PreviousTripUpdate, PreviousTripOut
from app.services.drive_service import fetch_images_from_folder

router = APIRouter(prefix="/previous-trips", tags=["Previous Trips"])
TABLE = "previous_trips"


def _sync_gallery_if_link_present(row: dict) -> dict:
    """If a gallery_drive_link exists, pull images from Drive and cache them."""
    link = row.get("gallery_drive_link")
    if not link:
        return row
    try:
        images = fetch_images_from_folder(link)
        update = {
            "gallery_images": images,
            "gallery_synced_at": datetime.now(timezone.utc).isoformat(),
        }
        res = supabase.table(TABLE).update(update).eq("id", row["id"]).execute()
        return res.data[0]
    except Exception:
        # Don't fail the whole request if Drive sync hiccups (bad link,
        # folder not shared with service account, quota, etc.) — the trip
        # record itself still saves fine, gallery just stays empty for now.
        return row


@router.post("", response_model=PreviousTripOut)
def create_previous_trip(payload: PreviousTripCreate):
    """Admin: log a completed trip. Gallery images auto-fetch from the Drive link."""
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    row = res.data[0]
    row = _sync_gallery_if_link_present(row)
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
        row = _sync_gallery_if_link_present(row)
    return row


@router.post("/{trip_id}/sync-gallery", response_model=PreviousTripOut)
def resync_gallery(trip_id: str):
    """Admin: manually re-pull images from Drive (e.g. after adding new photos to the folder)."""
    res = supabase.table(TABLE).select("*").eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Previous trip not found")
    row = _sync_gallery_if_link_present(res.data[0])
    return row


@router.delete("/{trip_id}")
def delete_previous_trip(trip_id: str):
    res = supabase.table(TABLE).delete().eq("id", trip_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Previous trip not found")
    return {"deleted": True, "id": trip_id}
