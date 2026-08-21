"""
Thin wrapper around the Razorpay SDK: create an order server-side (so the
amount can never be tampered with from the browser), and verify the
signature Razorpay sends back after a successful payment before we ever
trust that a booking was actually paid for.
"""

import razorpay
from app.config import RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET

_client = None


def _get_client():
    global _client
    if _client is None:
        if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
            raise RuntimeError(
                "Razorpay is not configured. Set RAZORPAY_KEY_ID and "
                "RAZORPAY_KEY_SECRET in your .env to accept paid bookings."
            )
        _client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
    return _client


def create_order(amount_rupees: float, receipt: str) -> dict:
    """amount_rupees is converted to paise (Razorpay's smallest unit) here."""
    client = _get_client()
    return client.order.create(
        {
            "amount": int(round(amount_rupees * 100)),
            "currency": "INR",
            "receipt": receipt[:40],
            "payment_capture": 1,
        }
    )


def verify_payment_signature(order_id: str, payment_id: str, signature: str) -> bool:
    client = _get_client()
    try:
        client.utility.verify_payment_signature(
            {
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            }
        )
        return True
    except razorpay.errors.SignatureVerificationError:
        return False