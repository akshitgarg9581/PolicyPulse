# PolicyPulse Deployment Guide

## 🚀 Live Server Deployment Options

### Option 1: Heroku (Recommended for quick deployment)

1. **Install Heroku CLI** and login:
   ```bash
   heroku login
   ```

2. **Create a new Heroku app**:
   ```bash
   heroku create your-policypulse-app
   ```

3. **Set environment variables**:
   ```bash
   heroku config:set GROQ_API_KEY=your_groq_api_key
   heroku config:set SECRET_KEY=your_secret_key_here
   heroku config:set ENVIRONMENT=production
   ```

4. **Deploy**:
   ```bash
   git add .
   git commit -m "Deploy PolicyPulse with authentication"
   git push heroku main
   ```

5. **Open your app**:
   ```bash
   heroku open
   ```

### Option 2: Railway

1. **Connect your GitHub repository** to Railway
2. **Set environment variables** in Railway dashboard:
   - `GROQ_API_KEY`
   - `SECRET_KEY`
   - `ENVIRONMENT=production`

3. **Deploy automatically** on git push

### Option 3: Render

1. **Create a new Web Service** on Render
2. **Connect your repository**
3. **Set environment variables**:
   - `GROQ_API_KEY`
   - `SECRET_KEY`
   - `ENVIRONMENT=production`
4. **Deploy**

## 🔐 Authentication Setup

The app now includes:
- **Firebase Authentication** for user management
- **Flask session management** for backend authentication
- **Protected routes** - all main pages require login
- **Logout functionality** with proper session cleanup

## 🎯 Features Fixed

1. **Word Cloud Numbers Issue**: Fixed to filter out numbers like "8.3" and clause references
2. **Login Integration**: Complete Firebase + Flask authentication system
3. **Live Deployment**: Ready for production deployment
4. **Session Management**: Proper user session handling

## 📱 Access Your Live App

Once deployed, your app will be available at:
- **Main Dashboard**: `https://your-app.herokuapp.com/`
- **Login Page**: `https://your-app.herokuapp.com/login`
- **API Health Check**: `https://your-app.herokuapp.com/api/health`

## 🔧 Local Development

To run locally:
```bash
python web_server.py
```

Then visit: `http://localhost:5000`

## 📊 Data Generation

The app will automatically generate data when you:
1. Login to the dashboard
2. Click "Run Analysis" button
3. View the generated insights and word clouds

## 🛠️ Troubleshooting

- **Word cloud showing numbers**: Fixed in the latest version
- **Login not working**: Check Firebase configuration
- **Data not loading**: Ensure GROQ_API_KEY is set
- **Deployment issues**: Check Heroku logs with `heroku logs --tail`
