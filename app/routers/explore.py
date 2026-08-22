from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import ExploreDestinationCreate, ExploreDestinationUpdate, ExploreDestinationOut
from app.services.gallery_service import sync_gallery_for_row

router = APIRouter(prefix="/explore", tags=["Explore Destinations (Blog)"])
TABLE = "explore_destinations"


@router.post("", response_model=ExploreDestinationOut)
def create_destination(payload: ExploreDestinationCreate):
    """
    Admin: publish a new explore/blog destination page. If a Drive link is
    set, images are fetched right away -- and the background scheduler
    keeps re-checking it automatically after that.
    """
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    row = res.data[0]
    if row.get("gallery_drive_link"):
        try:
            row = sync_gallery_for_row(TABLE, row)
        except Exception:
            pass  # not fatal -- the background sync will retry within a few minutes
    return row


@router.get("", response_model=list[ExploreDestinationOut])
def list_destinations():
    """Public: list all explore destination blog cards."""
    res = supabase.table(TABLE).select("*").order("created_at", desc=True).execute()
    return res.data


@router.get("/{destination_id}", response_model=ExploreDestinationOut)
def get_destination(destination_id: str):
    res = supabase.table(TABLE).select("*").eq("id", destination_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Destination not found")
    return res.data[0]


@router.put("/{destination_id}", response_model=ExploreDestinationOut)
def update_destination(destination_id: str, payload: ExploreDestinationUpdate):
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    res = supabase.table(TABLE).update(updates).eq("id", destination_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Destination not found")
    row = res.data[0]
    if "gallery_drive_link" in updates:
        try:
            row = sync_gallery_for_row(TABLE, row)
        except Exception:
            pass
    return row


@router.post("/{destination_id}/sync-gallery", response_model=ExploreDestinationOut)
def resync_gallery(destination_id: str):
    """
    Optional: force an immediate re-sync instead of waiting for the next
    scheduled run. Not required for normal use -- the background job
    already covers this automatically every few minutes.
    """
    res = supabase.table(TABLE).select("*").eq("id", destination_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Destination not found")
    try:
        row = sync_gallery_for_row(TABLE, res.data[0])
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not sync gallery from Drive: {e}")
    return row


@router.delete("/{destination_id}")
def delete_destination(destination_id: str):
    res = supabase.table(TABLE).delete().eq("id", destination_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Destination not found")
    return {"deleted": True, "id": destination_id}