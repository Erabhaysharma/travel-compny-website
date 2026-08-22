from datetime import date, datetime
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field


# ============================================================
# 1) UPCOMING TRIPS
# ============================================================
# --- UpcomingTripCreate / UpcomingTripUpdate now include price + dates ---

class UpcomingTripCreate(BaseModel):
    destination_name: str
    description: Optional[str] = None
    registration_status: Literal["open", "closed"] = "open"
    category: str
    trip_timing: Literal["next", "later"] = "later"
    thumbnail_url: Optional[str] = None
    price: Optional[float] = None  # leave blank/0 for a free trip -- no payment step shown
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class UpcomingTripUpdate(BaseModel):
    destination_name: Optional[str] = None
    description: Optional[str] = None
    registration_status: Optional[Literal["open", "closed"]] = None
    category: Optional[str] = None
    trip_timing: Optional[Literal["next", "later"]] = None
    thumbnail_url: Optional[str] = None
    price: Optional[float] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

# UpcomingTripOut is unchanged -- it already inherits from UpcomingTripCreate
# and picks up price/start_date/end_date automatically.


# --- BookSeatCreate / BookSeatOut now carry payment fields ---

class BookSeatCreate(BaseModel):
    trip_id: Optional[str] = None
    name: str
    address: Optional[str] = None
    email: EmailStr
    phone: str = Field(min_length=7, max_length=15)
    # Only required when the selected trip has a price > 0. These come
    # straight from Razorpay's checkout success callback on the frontend;
    # the backend re-verifies the signature before trusting any of it.
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    razorpay_signature: Optional[str] = None


class BookSeatOut(BaseModel):
    id: str
    trip_id: Optional[str] = None
    name: str
    address: Optional[str] = None
    email: str
    phone: str
    trip_price: Optional[float] = None
    payment_status: Literal["not_required", "pending", "paid", "failed"] = "not_required"
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    created_at: datetime

class UpcomingTripOut(UpcomingTripCreate):
    id: str
    created_at: datetime
    updated_at: datetime


# ============================================================
# 2) PREVIOUS TRIPS
# ============================================================
class PreviousTripCreate(BaseModel):
    destination_name: str
    trip_date: Optional[date] = None
    summary: Optional[str] = None
    gallery_drive_link: Optional[str] = None


class PreviousTripUpdate(BaseModel):
    destination_name: Optional[str] = None
    trip_date: Optional[date] = None
    summary: Optional[str] = None
    gallery_drive_link: Optional[str] = None


class PreviousTripOut(BaseModel):
    id: str
    destination_name: str
    trip_date: Optional[date] = None
    summary: Optional[str] = None
    gallery_drive_link: Optional[str] = None
    gallery_images: list = []
    gallery_synced_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


# ============================================================
# 3) BOOK SEAT REQUESTS
# ============================================================
class BookSeatCreate(BaseModel):
    trip_id: Optional[str] = None
    name: str
    address: Optional[str] = None
    email: EmailStr
    phone: str = Field(min_length=7, max_length=15)
    # Only required when the selected trip has a price > 0. These come
    # straight from Razorpay's checkout success callback on the frontend;
    # the backend re-verifies the signature before trusting any of it.
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    razorpay_signature: Optional[str] = None


class BookSeatOut(BaseModel):
    id: str
    trip_id: Optional[str] = None
    name: str
    address: Optional[str] = None
    email: str
    phone: str
    trip_price: Optional[float] = None
    payment_status: Literal["not_required", "pending", "paid", "failed"] = "not_required"
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    created_at: datetime


# ============================================================
# 4) NOTIFY ME REQUESTS
# ============================================================
class NotifyMeCreate(BaseModel):
    trip_id: Optional[str] = None
    name: str
    address: Optional[str] = None
    email: EmailStr
    phone: str = Field(min_length=7, max_length=15)


class NotifyMeOut(NotifyMeCreate):
    id: str
    created_at: datetime


# ============================================================
# 5) EXPLORE DESTINATIONS
# ============================================================
class ExploreDestinationCreate(BaseModel):
    destination_name: str
    detail_description: Optional[str] = None
    gallery_drive_link: Optional[str] = None


class ExploreDestinationUpdate(BaseModel):
    destination_name: Optional[str] = None
    detail_description: Optional[str] = None
    gallery_drive_link: Optional[str] = None


class ExploreDestinationOut(BaseModel):
    id: str
    destination_name: str
    detail_description: Optional[str] = None
    gallery_drive_link: Optional[str] = None
    gallery_images: list = []
    gallery_synced_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


# ============================================================
# SERVICES ("More Than Just Travel" section)
# ============================================================
class ServiceCreate(BaseModel):
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None


class ServiceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None


class ServiceOut(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

# ============================================================
# FACILITIES ("Travel Made Comfortable" section)
# ============================================================
class FacilityCreate(BaseModel):
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: int = 0  # lower numbers show first


class FacilityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: Optional[int] = None


class FacilityOut(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: int
    created_at: datetime
    updated_at: datetime