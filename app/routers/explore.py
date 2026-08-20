from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import ExploreDestinationCreate, ExploreDestinationUpdate, ExploreDestinationOut
from app.services.drive_service import fetch_images_from_folder

router = APIRouter(prefix="/explore", tags=["Explore Destinations (Blog)"])
TABLE = "explore_destinations"


def _sync_gallery_if_link_present(row: dict) -> dict:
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
        return row


@router.post("", response_model=ExploreDestinationOut)
def create_destination(payload: ExploreDestinationCreate):
    """Admin: publish a new explore/blog destination page."""
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    row = res.data[0]
    row = _sync_gallery_if_link_present(row)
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
        row = _sync_gallery_if_link_present(row)
    return row


@router.post("/{destination_id}/sync-gallery", response_model=ExploreDestinationOut)
def resync_gallery(destination_id: str):
    res = supabase.table(TABLE).select("*").eq("id", destination_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Destination not found")
    row = _sync_gallery_if_link_present(res.data[0])
    return row


@router.delete("/{destination_id}")
def delete_destination(destination_id: str):
    res = supabase.table(TABLE).delete().eq("id", destination_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Destination not found")
    return {"deleted": True, "id": destination_id}
