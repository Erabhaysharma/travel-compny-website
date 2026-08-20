from datetime import date, datetime
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field


# ============================================================
# 1) UPCOMING TRIPS
# ============================================================
class UpcomingTripCreate(BaseModel):
    destination_name: str
    description: Optional[str] = None
    registration_status: Literal["open", "closed"] = "open"
    category: str
    trip_timing: Literal["next", "later"] = "later"
    thumbnail_url: Optional[str] = None


class UpcomingTripUpdate(BaseModel):
    destination_name: Optional[str] = None
    description: Optional[str] = None
    registration_status: Optional[Literal["open", "closed"]] = None
    category: Optional[str] = None
    trip_timing: Optional[Literal["next", "later"]] = None
    thumbnail_url: Optional[str] = None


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


class BookSeatOut(BookSeatCreate):
    id: str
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
