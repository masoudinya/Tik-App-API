from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas, auth
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TourReview API",
    description="سیستم نظردهی توریستی - هتل، ایرلاین، کشتی کروز و کشورها",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    return auth.get_current_user(token, db)


# ─── AUTH ───────────────────────────────────────────────────────────────────

@app.post("/auth/register", response_model=schemas.UserOut, tags=["Auth"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """ثبت‌نام کاربر جدید"""
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="این ایمیل قبلاً ثبت شده است")
    hashed = auth.hash_password(user.password)
    new_user = models.User(name=user.name, email=user.email, password=hashed)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """ورود به سیستم"""
    user = db.query(models.User).filter(models.User.email == form.username).first()
    if not user or not auth.verify_password(form.password, user.password):
        raise HTTPException(status_code=401, detail="ایمیل یا رمز عبور اشتباه است")
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def me(current_user: models.User = Depends(get_current_user)):
    """اطلاعات کاربر فعلی"""
    return current_user


# ─── PLACES ─────────────────────────────────────────────────────────────────

@app.get("/places", response_model=List[schemas.PlaceOut], tags=["Places"])
def list_places(
    category: Optional[str] = None,
    country: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """لیست همه مکان‌های توریستی (با فیلتر اختیاری)"""
    query = db.query(models.Place)
    if category:
        query = query.filter(models.Place.category == category)
    if country:
        query = query.filter(models.Place.country.ilike(f"%{country}%"))
    return query.all()


@app.post("/places", response_model=schemas.PlaceOut, tags=["Places"])
def create_place(
    place: schemas.PlaceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """اضافه کردن مکان جدید (فقط کاربران لاگین‌شده)"""
    new_place = models.Place(**place.dict(), created_by=current_user.id)
    db.add(new_place)
    db.commit()
    db.refresh(new_place)
    return new_place


@app.get("/places/{place_id}", response_model=schemas.PlaceDetail, tags=["Places"])
def get_place(place_id: int, db: Session = Depends(get_db)):
    """جزئیات یک مکان به همراه نظرات"""
    place = db.query(models.Place).filter(models.Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="مکان پیدا نشد")
    return place


@app.get("/search", response_model=List[schemas.PlaceOut], tags=["Places"])
def search(q: str, db: Session = Depends(get_db)):
    """جستجو در مکان‌ها"""
    results = db.query(models.Place).filter(
        models.Place.name.ilike(f"%{q}%") |
        models.Place.country.ilike(f"%{q}%") |
        models.Place.description.ilike(f"%{q}%")
    ).all()
    return results


# ─── REVIEWS ────────────────────────────────────────────────────────────────

@app.get("/places/{place_id}/reviews", response_model=List[schemas.ReviewOut], tags=["Reviews"])
def list_reviews(place_id: int, db: Session = Depends(get_db)):
    """نظرات یک مکان"""
    place = db.query(models.Place).filter(models.Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="مکان پیدا نشد")
    return place.reviews


@app.post("/places/{place_id}/reviews", response_model=schemas.ReviewOut, tags=["Reviews"])
def add_review(
    place_id: int,
    review: schemas.ReviewCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """ثبت نظر و امتیاز برای یک مکان"""
    place = db.query(models.Place).filter(models.Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="مکان پیدا نشد")

    # بررسی نظر تکراری
    existing = db.query(models.Review).filter(
        models.Review.place_id == place_id,
        models.Review.user_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="شما قبلاً برای این مکان نظر داده‌اید")

    new_review = models.Review(
        place_id=place_id,
        user_id=current_user.id,
        rating=review.rating,
        comment=review.comment,
        visit_date=review.visit_date
    )
    db.add(new_review)

    # آپدیت میانگین امتیاز مکان
    all_ratings = [r.rating for r in place.reviews] + [review.rating]
    place.avg_rating = round(sum(all_ratings) / len(all_ratings), 1)
    place.review_count = len(all_ratings)

    db.commit()
    db.refresh(new_review)
    return new_review


@app.delete("/reviews/{review_id}", tags=["Reviews"])
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """حذف نظر (فقط توسط نویسنده)"""
    review = db.query(models.Review).filter(models.Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="نظر پیدا نشد")
    if review.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="شما مجاز به حذف این نظر نیستید")
    db.delete(review)
    db.commit()
    return {"message": "نظر با موفقیت حذف شد"}


# ─── CATEGORIES ─────────────────────────────────────────────────────────────

@app.get("/categories", tags=["Info"])
def get_categories():
    """لیست دسته‌بندی‌های قابل نظردهی"""
    return {
        "categories": [
            {"id": "hotel", "name": "هتل", "icon": "🏨"},
            {"id": "airline", "name": "ایرلاین", "icon": "✈️"},
            {"id": "cruise", "name": "کشتی کروز", "icon": "🚢"},
            {"id": "country", "name": "کشور", "icon": "🌍"},
            {"id": "restaurant", "name": "رستوران", "icon": "🍽️"},
            {"id": "attraction", "name": "جاذبه توریستی", "icon": "🗺️"},
        ]
    }
