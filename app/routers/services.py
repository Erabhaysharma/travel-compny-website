from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import ServiceCreate, ServiceUpdate, ServiceOut

router = APIRouter(prefix="/services", tags=["Services"])
TABLE = "services"


@router.post("", response_model=ServiceOut)
def create_service(payload: ServiceCreate):
    """Admin: add a new service card (e.g. 'Wedding & Baraat Travel')."""
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    return res.data[0]


@router.get("", response_model=list[ServiceOut])
def list_services():
    """Public: list all services for the 'More Than Just Travel' grid."""
    res = supabase.table(TABLE).select("*").order("created_at").execute()
    return res.data


@router.get("/{service_id}", response_model=ServiceOut)
def get_service(service_id: str):
    res = supabase.table(TABLE).select("*").eq("id", service_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Service not found")
    return res.data[0]


@router.put("/{service_id}", response_model=ServiceOut)
def update_service(service_id: str, payload: ServiceUpdate):
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    res = supabase.table(TABLE).update(updates).eq("id", service_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Service not found")
    return res.data[0]


@router.delete("/{service_id}")
def delete_service(service_id: str):
    res = supabase.table(TABLE).delete().eq("id", service_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Service not found")
    return {"deleted": True, "id": service_id}