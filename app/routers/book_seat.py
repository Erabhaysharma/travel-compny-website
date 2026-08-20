from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.db import supabase
from app.schemas import BookSeatCreate, BookSeatOut

router = APIRouter(prefix="/book-seat", tags=["Book Seat Requests"])
TABLE = "book_seat_requests"


@router.post("", response_model=BookSeatOut)
def create_book_seat_request(payload: BookSeatCreate):
    """Called when a user clicks 'Book Seat' on a trip and submits their details."""
    if payload.trip_id:
        trip_check = supabase.table("upcoming_trips").select("id").eq("id", payload.trip_id).execute()
        if not trip_check.data:
            raise HTTPException(status_code=404, detail="trip_id does not match any upcoming trip")
    res = supabase.table(TABLE).insert(payload.model_dump()).execute()
    return res.data[0]


@router.get("", response_model=list[BookSeatOut])
def list_book_seat_requests(trip_id: Optional[str] = Query(None)):
    """Admin: view all seat booking submissions, optionally filtered by trip."""
    q = supabase.table(TABLE).select("*")
    if trip_id:
        q = q.eq("trip_id", trip_id)
    res = q.order("created_at", desc=True).execute()
    return res.data


@router.delete("/{request_id}")
def delete_book_seat_request(request_id: str):
    res = supabase.table(TABLE).delete().eq("id", request_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Request not found")
    return {"deleted": True, "id": request_id}
