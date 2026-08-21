from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import supabase
from app.config import RAZORPAY_KEY_ID
from app.services.razorpay_service import create_order

router = APIRouter(prefix="/payments", tags=["Payments"])


class CreateOrderRequest(BaseModel):
    trip_id: str


@router.post("/create-order")
def create_payment_order(payload: CreateOrderRequest):
    """
    Called right before the Razorpay checkout popup opens. The amount is
    always read from the database (never trusted from the frontend), so
    there's no way for a user to alter the price they're charged.
    """
    trip_res = supabase.table("upcoming_trips").select("*").eq("id", payload.trip_id).execute()
    if not trip_res.data:
        raise HTTPException(status_code=404, detail="Trip not found")

    trip = trip_res.data[0]
    price = trip.get("price")
    if not price or float(price) <= 0:
        raise HTTPException(status_code=400, detail="This trip does not require payment")

    try:
        order = create_order(float(price), receipt=f"trip-{payload.trip_id}")
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "order_id": order["id"],
        "amount": order["amount"],  # in paise, exactly what Razorpay checkout expects
        "currency": order["currency"],
        "key_id": RAZORPAY_KEY_ID,
        "trip_id": payload.trip_id,
        "trip_name": trip["destination_name"],
    }