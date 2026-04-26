# 🚀 AgriExchange Deployment Guide

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│ Vercel / Netlify (Frontend)                             │
│ - Static HTML/CSS/JavaScript                            │
│ - Served from CDN globally                              │
│ - URL: https://agriexchange.vercel.app                  │
└───────────────────┬─────────────────────────────────────┘
                    │ API Calls
                    ▼
┌─────────────────────────────────────────────────────────┐
│ Railway / Render (Django Backend)                       │
│ - REST API endpoints                                    │
│ - MongoDB integration                                   │
│ - URL: https://agriexchange-api.railway.app             │
└─────────────────┬───────────────────────────────────────┘
                  │ Database Connection
                  ▼
        ┌──────────────────────┐
        │ MongoDB Atlas Cloud  │
        │ (Free Tier M0)       │
        └──────────────────────┘
```

## Option 1: Deploy on Railway (Recommended for Django)

### Step 1: Prepare Backend for Deployment
```bash
cd agriexchange/backend
# Already created: Procfile, runtime.txt, requirements.txt
```

### Step 2: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/agriexchange.git
git branch -M main
git push -u origin main
```

### Step 3: Deploy on Railway
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Create new project → Deploy from GitHub repo
4. Select agriexchange repository
5. Configure environment variables:
   ```
   MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/agriexchange
   ALLOWED_HOSTS=yourdomain.railway.app
   DEBUG=False
   SECRET_KEY=your-secret-key
   ```
6. Railway will auto-detect Procfile and deploy

### Step 4: Get Your Backend URL
- Railway assigns: `https://agriexchange-api.railway.app` (example)
- Update frontend api.js with this URL

---

## Option 2: Deploy Frontend on Vercel

### Step 1: Upload Frontend to GitHub
```bash
cd agriexchange/frontend
git init
git add .
git commit -m "Frontend deployment"
git remote add origin https://github.com/yourusername/agriexchange-frontend.git
git push -u origin main
```

### Step 2: Deploy on Vercel
1. Go to [vercel.com](https://vercel.com)
2. Sign up with GitHub
3. Click "Import Project"
4. Select agriexchange-frontend repository
5. Vercel will auto-configure
6. Deploy!

### Step 3: Update Frontend API URL
Edit `frontend/js/api.js`:
```javascript
const API_BASE = "https://agriexchange-api.railway.app";  // Your backend URL
```

---

## Option 3: Deploy on MongoDB Atlas (Free Tier)

### Step 1: Create MongoDB Cluster
1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create account and free M0 cluster
3. Create database user (username/password)
4. Get connection string

### Step 2: Update Backend Connection
In Django settings or environment:
```
MONGO_URI=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/agriexchange?retryWrites=true&w=majority
```

---

## Final Deployment URLs

After completing the above steps, you'll have:

**Frontend (Vercel):**
```
https://agriexchange.vercel.app
```

**Backend API (Railway):**
```
https://agriexchange-api.railway.app
```

**Database (MongoDB Atlas):**
```
Hosted in MongoDB cloud
```

---

## Local Development Setup

To test locally before deployment:

### Backend
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

### Frontend
```bash
cd frontend
python -m http.server 5500
# or use Live Server extension in VS Code
```

Access at: `http://localhost:5500`

---

## Environment Variables Checklist

### Backend (Django)
- [ ] `MONGO_URI` - MongoDB connection string
- [ ] `DEBUG` - Set to False in production
- [ ] `ALLOWED_HOSTS` - Your domain
- [ ] `SECRET_KEY` - Django secret key
- [ ] `CORS_ALLOWED_ORIGINS` - Frontend domain

### Frontend
- [ ] Update `API_BASE` in `js/api.js` with backend URL

---

## Testing Deployment

1. **Sign up**: Create new account on frontend
2. **Post resource**: Create a test resource
3. **Browse**: View resources from another account
4. **Transaction**: Complete a test transaction
5. **Check database**: Verify data in MongoDB Atlas

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| CORS errors | Update CORS_ALLOWED_ORIGINS in Django settings |
| 404 errors | Check API_BASE URL in frontend |
| Database connection fails | Verify MONGO_URI connection string |
| Frontend won't connect | Check ALLOWED_HOSTS in Django |

---

## Support Links

- [Railway Docs](https://docs.railway.app)
- [Vercel Docs](https://vercel.com/docs)
- [MongoDB Atlas Guide](https://docs.atlas.mongodb.com)
- [Django Deployment](https://docs.djangoproject.com/en/6.0/howto/deployment)