from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import FacilityCreate, FacilityUpdate, FacilityOut

router = APIRouter(prefix="/facilities", tags=["Facilities"])
TABLE = "facilities"


@router.post("", response_model=FacilityOut)
def create_facility(payload: FacilityCreate):
    """Admin: add a new facility card (e.g. 'Air Conditioning')."""
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    return res.data[0]


@router.get("", response_model=list[FacilityOut])
def list_facilities():
    """Public: list all facilities for the 'Travel Made Comfortable' grid, in admin-defined order."""
    res = supabase.table(TABLE).select("*").order("sort_order").order("created_at").execute()
    return res.data


@router.get("/{facility_id}", response_model=FacilityOut)
def get_facility(facility_id: str):
    res = supabase.table(TABLE).select("*").eq("id", facility_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Facility not found")
    return res.data[0]


@router.put("/{facility_id}", response_model=FacilityOut)
def update_facility(facility_id: str, payload: FacilityUpdate):
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    res = supabase.table(TABLE).update(updates).eq("id", facility_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Facility not found")
    return res.data[0]


@router.delete("/{facility_id}")
def delete_facility(facility_id: str):
    res = supabase.table(TABLE).delete().eq("id", facility_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Facility not found")
    return {"deleted": True, "id": facility_id}