# Deployment Guide

## Quick Deploy to Render (Recommended - Free)

Your dashboard is a Python application that requires a server to run. GitHub Pages only serves static files, so you need to deploy to a service that supports Python.

### Step-by-Step: Deploy to Render

1. **Go to [render.com](https://render.com)** and sign up/login (free account)

2. **Click "New +" → "Web Service"**

3. **Connect your GitHub repository**:
   - Click "Connect GitHub"
   - Authorize Render
   - Select repository: `satvik-ahlawat-2004/E-commerce-Advertising-Analytics-Dashboard`

4. **Configure the service**:
   - **Name**: `ecommerce-dashboard` (or any name you like)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Plan**: Free

5. **Click "Create Web Service"**

6. **Wait for deployment** (takes 2-3 minutes)

7. **Your dashboard will be live at**: `https://ecommerce-dashboard.onrender.com` (or your custom name)

### Important Notes

- **Free tier limitations**: Render free tier spins down after 15 minutes of inactivity. First request after spin-down takes ~30 seconds to wake up.
- **Custom domain**: You can add a custom domain in Render settings
- **Environment variables**: If needed, add them in Render dashboard under "Environment"

## Alternative: Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway auto-detects Python and deploys automatically
6. Your app will be live in ~2 minutes

## Why Not GitHub Pages?

GitHub Pages only serves static HTML/CSS/JavaScript files. Your dashboard is a **Python application** that needs:
- A Python runtime environment
- Server-side processing
- Dynamic data handling

That's why you need Render, Railway, or similar services.

## Testing Locally Before Deployment

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py

# Visit http://localhost:8050
```

## Troubleshooting

### Build fails on Render
- Check that `requirements.txt` has all dependencies
- Ensure Python version in `runtime.txt` is supported

### App crashes after deployment
- Check Render logs in the dashboard
- Verify `app.py` uses environment variables for port (already configured)

### Slow first load
- Normal on free tier - Render spins down inactive services
- First request wakes up the service (~30 seconds)

