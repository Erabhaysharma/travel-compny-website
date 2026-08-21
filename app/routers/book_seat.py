from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.db import supabase
from app.schemas import BookSeatCreate, BookSeatOut
from app.services.razorpay_service import verify_payment_signature

router = APIRouter(prefix="/book-seat", tags=["Book Seat Requests"])
TABLE = "book_seat_requests"


@router.post("", response_model=BookSeatOut)
def create_book_seat_request(payload: BookSeatCreate):
    """
    Called when a user submits the Book Seat form.

    - Free trips (no price set): booking is saved immediately, no payment step.
    - Paid trips: the frontend must have already completed a Razorpay checkout
      and pass back the order/payment/signature it received. That signature
      is re-verified here server-side -- a booking is only ever marked "paid"
      if this verification succeeds, so a user can't fake a paid booking by
      calling this endpoint directly with made-up IDs.
    """
    trip = None
    if payload.trip_id:
        trip_res = supabase.table("upcoming_trips").select("*").eq("id", payload.trip_id).execute()
        if not trip_res.data:
            raise HTTPException(status_code=404, detail="trip_id does not match any upcoming trip")
        trip = trip_res.data[0]

    price = float(trip["price"]) if trip and trip.get("price") else 0
    payment_status = "not_required"

    if price > 0:
        if not (payload.razorpay_order_id and payload.razorpay_payment_id and payload.razorpay_signature):
            raise HTTPException(status_code=400, detail="Payment is required to book this trip")

        is_valid = verify_payment_signature(
            payload.razorpay_order_id, payload.razorpay_payment_id, payload.razorpay_signature
        )
        if not is_valid:
            raise HTTPException(status_code=400, detail="Payment verification failed")

        payment_status = "paid"

    record = {
        "trip_id": payload.trip_id,
        "name": payload.name,
        "address": payload.address,
        "email": payload.email,
        "phone": payload.phone,
        "trip_price": price if price > 0 else None,
        "payment_status": payment_status,
        "razorpay_order_id": payload.razorpay_order_id,
        "razorpay_payment_id": payload.razorpay_payment_id,
    }
    res = supabase.table(TABLE).insert(record).execute()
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