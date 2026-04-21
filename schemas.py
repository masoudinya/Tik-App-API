from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ─── USER ───────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, example="علی رضایی")
    email: EmailStr = Field(..., example="ali@example.com")
    password: str = Field(..., min_length=6, example="mypassword123")


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# ─── REVIEW ─────────────────────────────────────────────────────────────────

class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5, example=4)
    comment: Optional[str] = Field(None, max_length=2000, example="هتل عالی بود، کارکنان مهربان")
    visit_date: Optional[str] = Field(None, example="2024-03")


class ReviewOut(BaseModel):
    id: int
    rating: int
    comment: Optional[str]
    visit_date: Optional[str]
    created_at: datetime
    user: UserOut

    class Config:
        from_attributes = True


# ─── PLACE ──────────────────────────────────────────────────────────────────

class PlaceCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200, example="هتل اسپیناس پالاس")
    category: str = Field(..., example="hotel")
    country: str = Field(..., example="ایران")
    city: Optional[str] = Field(None, example="تهران")
    description: Optional[str] = Field(None, example="هتل لوکس پنج ستاره در قلب تهران")
    image_url: Optional[str] = Field(None)
    website: Optional[str] = Field(None)


class PlaceOut(BaseModel):
    id: int
    name: str
    category: str
    country: str
    city: Optional[str]
    description: Optional[str]
    image_url: Optional[str]
    website: Optional[str]
    avg_rating: float
    review_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class PlaceDetail(PlaceOut):
    reviews: List[ReviewOut] = []

    class Config:
        from_attributes = True
