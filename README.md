# TourReview API 🌍

سیستم نظردهی توریستی برای هتل، ایرلاین، کشتی کروز و کشورها

---

## نصب و راه‌اندازی

### ۱. نصب Python
از سایت python.org نسخه ۳.10 یا بالاتر دانلود کنید.

### ۲. نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### ۳. اجرای سرور
```bash
uvicorn main:app --reload
```

سرور روی آدرس زیر در دسترس خواهد بود:
👉 http://localhost:8000

### ۴. مستندات خودکار API
👉 http://localhost:8000/docs

---

## ساختار API

### Auth (احراز هویت)
| متد | آدرس | توضیح |
|-----|------|-------|
| POST | /auth/register | ثبت‌نام کاربر جدید |
| POST | /auth/login | ورود و دریافت توکن |
| GET | /auth/me | اطلاعات کاربر فعلی |

### Places (مکان‌های توریستی)
| متد | آدرس | توضیح |
|-----|------|-------|
| GET | /places | لیست همه مکان‌ها |
| POST | /places | اضافه کردن مکان جدید |
| GET | /places/{id} | جزئیات یک مکان |
| GET | /search?q=... | جستجو در مکان‌ها |

### Reviews (نظرات)
| متد | آدرس | توضیح |
|-----|------|-------|
| GET | /places/{id}/reviews | نظرات یک مکان |
| POST | /places/{id}/reviews | ثبت نظر جدید |
| DELETE | /reviews/{id} | حذف نظر |

### Info
| متد | آدرس | توضیح |
|-----|------|-------|
| GET | /categories | دسته‌بندی‌ها |

---

## دسته‌بندی‌ها
- `hotel` - هتل
- `airline` - ایرلاین
- `cruise` - کشتی کروز
- `country` - کشور
- `restaurant` - رستوران
- `attraction` - جاذبه توریستی

---

## مثال استفاده

### ثبت‌نام
```json
POST /auth/register
{
  "name": "علی رضایی",
  "email": "ali@example.com",
  "password": "mypassword123"
}
```

### ورود
```json
POST /auth/login
{
  "username": "ali@example.com",
  "password": "mypassword123"
}
```

### اضافه کردن هتل
```json
POST /places
Authorization: Bearer <token>
{
  "name": "هتل اسپیناس پالاس",
  "category": "hotel",
  "country": "ایران",
  "city": "تهران",
  "description": "هتل لوکس پنج ستاره"
}
```

### ثبت نظر
```json
POST /places/1/reviews
Authorization: Bearer <token>
{
  "rating": 5,
  "comment": "فوق‌العاده بود! حتماً دوباره می‌روم",
  "visit_date": "2024-03"
}
```

---

## استقرار روی سرور (Deploy)

برای استقرار رایگان از [Railway](https://railway.app) یا [Render](https://render.com) استفاده کنید:

1. کد را روی GitHub آپلود کنید
2. در Railway یا Render حساب بسازید
3. ریپازیتوری را متصل کنید
4. به صورت خودکار deploy می‌شود!

---

## نکته مهم برای production
در فایل `auth.py` این خط را تغییر دهید:
```python
SECRET_KEY = "یک-کلید-تصادفی-طولانی-امن"
```
