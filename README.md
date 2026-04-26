# 🌱 AgriExchange – Sustainable Resource Exchange Platform

A full-stack web application for agricultural resource exchange between crop farmers and animal husbandry units.

**Tech Stack:** Django (Python) · MongoDB · HTML/CSS/JavaScript · JWT Authentication

---

## 📁 Folder Structure

```
agriexchange/
│
├── backend/
│   ├── manage.py            ← Django management script
│   ├── agriexchange/        ← Django project settings
│   ├── api/                 ← Django app with API views
│   ├── requirements.txt     ← Python dependencies
│   └── (MongoDB database: agriexchange, auto-created on first run)
│
└── frontend/
    ├── index.html           ← Landing page
    ├── css/
    │   └── style.css        ← All styling (agriculture green theme)
    ├── js/
    │   └── api.js           ← Shared API calls & utilities
    └── pages/
        ├── login.html       ← Login page
        ├── signup.html      ← Signup page
        ├── dashboard.html   ← Main dashboard
        ├── resources.html   ← Browse + buy resources
        ├── post-resource.html  ← Post a new resource
        ├── transactions.html   ← Trade history + agreements
        └── match.html       ← Smart match page
```

---

## ⚙️ Step-by-Step Setup & Run Instructions

### Step 1: Install Python and MongoDB
Make sure Python 3.8+ is installed.
Also install MongoDB Community Server from https://www.mongodb.com/try/download/community
Start MongoDB service.

```bash
python --version
mongod --version  # Check MongoDB
```

### Step 2: Install Backend Dependencies
```bash
cd agriexchange/backend
pip install -r requirements.txt
```

### Step 3: Setup and Start the Backend Server
```bash
python manage.py migrate
python manage.py runserver 8000
```
You should see:
```
Django version 6.0.4, using settings 'agriexchange.settings'
Starting development server at http://127.0.0.1:8000/
```

### Step 4: Open the Frontend
**Option A – Direct open (simple):**
Open `frontend/index.html` directly in your browser.

**Option B – Live Server (recommended):**
If you have VS Code, install the "Live Server" extension.
Right-click `frontend/index.html` → "Open with Live Server"
This runs on `http://127.0.0.1:5500`

**Option C – Python HTTP server:**
```bash
cd agriexchange/frontend
python -m http.server 5500
```
Then open `http://localhost:5500`

---

## 🧪 How to Test Each Feature

### 1. Authentication
- Go to `http://localhost:5500`
- Click "Get Started Free" → Fill the signup form → Create account
- Login with your email and password
- You'll be redirected to the dashboard

### 2. Post a Resource
- Login → Click "+ Post" in navbar
- Fill in resource name, type, quantity, price, location
- Click "Post Resource" → See it in dashboard

### 3. Browse & Buy Resources
- Login as a second user (open incognito window)
- Go to "Resources" page
- Search, filter by type or location
- Click "Buy Now" on any resource
- Select UPI method → Confirm payment
- Agreement is auto-generated!

### 4. Trade Agreement
- After buying, click "View Agreement" in Transactions page
- Download as .txt file

### 5. Smart Match
- Login → click "Smart Match" in sidebar
- Shows resources from complementary role (farmer ↔ animal unit)

### 6. Rating System
- Go to "Trades" page after a transaction
- Click "Rate Seller" to submit feedback

### 7. API Documentation
- Open `http://localhost:8000/docs` for Swagger UI (interactive API docs)
- Try every endpoint directly from the browser!

---

## 🔌 API Endpoints Reference

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | /signup | Register new user | No |
| POST | /login | Login & get JWT token | No |
| GET | /me | Get current user profile | Yes |
| GET | /resources | List all resources (with filters) | No |
| POST | /resources | Post a new resource | Yes |
| GET | /resources/my | My posted resources | Yes |
| DELETE | /resources/{id} | Delete a resource | Yes |
| POST | /transactions | Create a trade transaction | Yes |
| GET | /transactions/my | My trade history | Yes |
| GET | /transactions/{id}/agreement | Get agreement text | Yes |
| POST | /ratings | Submit a rating | Yes |
| GET | /match | Smart match results | Yes |
| GET | /stats | Platform statistics | No |

---

## ⚠️ Troubleshooting

**"Failed to fetch" error:**
→ Make sure backend is running: `uvicorn main:app --reload --port 8000`
→ Check that `API_BASE` in `js/api.js` is `http://localhost:8000`

**"ModuleNotFoundError":**
→ Run `pip install -r requirements.txt` again

**"Email already registered":**
→ Use a different email or use login page

**Database errors:**
→ Delete `agriexchange.db` and restart backend – it will recreate

---

## 🎓 College Submission Notes

- Backend: FastAPI with SQLite, JWT authentication, full CRUD
- Frontend: Pure HTML/CSS/JS (no framework dependency)
- AI Feature: Auto-generated trade agreements with structured data
- Payment: UPI simulation (Google Pay / PhonePe / Other UPI)
- Roles: Farmer 🌾 and Animal Husbandry Unit 🐄
- Extra: Smart matching, rating system, downloadable agreements
