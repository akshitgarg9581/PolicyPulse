#!/usr/bin/env python3
"""
PolicyPulse Web Server
Serves the web frontend and provides API endpoints for data
"""

from flask import Flask, send_from_directory, jsonify, request, session, redirect, url_for
from flask_cors import CORS
import os
import json
import sys
from pathlib import Path
from functools import wraps

# Add the current directory to Python path to import app.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
WEB_DIR = 'web'
FRONTEND_PUBLIC_DIR = 'frontend/public'
LOGIN_DIR = 'login'
PORT = int(os.environ.get('PORT', 5000))

# Set secret key for sessions
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login')
def login():
    """Serve the login page"""
    return send_from_directory(LOGIN_DIR, 'signup-login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.pop('user_id', None)
    return redirect('/login')

@app.route('/')
@login_required
def index():
    """Serve the main dashboard"""
    return send_from_directory(WEB_DIR, 'index.html')

@app.route('/clause-details.html')
@login_required
def clause_details():
    """Serve the clause details page"""
    return send_from_directory(WEB_DIR, 'clause-details.html')

@app.route('/ai-insights.html')
@login_required
def ai_insights():
    """Serve the AI insights page"""
    return send_from_directory(WEB_DIR, 'ai-insights.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, images, etc.)"""
    # Check if it's a login-related file
    if filename.endswith(('.css', '.js')) and 'auth' in filename:
        return send_from_directory(LOGIN_DIR, filename)
    return send_from_directory(WEB_DIR, filename)

# Authentication API endpoints
@app.route('/api/auth/check', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'user_id': session['user_id']})
    return jsonify({'authenticated': False})

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    """API endpoint for login (for Firebase integration)"""
    try:
        data = request.get_json()
        # For now, we'll just set a session - Firebase handles the actual auth
        # In production, you'd verify the Firebase token here
        session['user_id'] = data.get('uid', 'firebase_user')
        return jsonify({'status': 'success', 'message': 'Login successful'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
def api_logout():
    """API endpoint for logout"""
    session.pop('user_id', None)
    return jsonify({'status': 'success', 'message': 'Logout successful'})

@app.route('/api/provision-summary')
def api_provision_summary():
    """API endpoint for provision summary data"""
    try:
        # Try web directory first, then frontend/public
        for directory in [WEB_DIR, FRONTEND_PUBLIC_DIR]:
            file_path = os.path.join(directory, 'provision_summary.json')
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return jsonify(data)
        
        return jsonify({'error': 'Provision summary data not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/individual-comments')
def api_individual_comments():
    """API endpoint for individual comments data"""
    try:
        # Try web directory first, then frontend/public
        for directory in [WEB_DIR, FRONTEND_PUBLIC_DIR]:
            file_path = os.path.join(directory, 'individual_comments.json')
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return jsonify(data)
        
        return jsonify({'error': 'Individual comments data not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/word-cloud-data')
def api_word_cloud_data():
    """API endpoint for word cloud data"""
    try:
        # Try web directory first, then frontend/public
        for directory in [WEB_DIR, FRONTEND_PUBLIC_DIR]:
            file_path = os.path.join(directory, 'word_cloud_data.json')
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return jsonify(data)
        
        return jsonify({'error': 'Word cloud data not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run-analysis', methods=['POST'])
def run_analysis():
    """API endpoint to run the policy analysis"""
    try:
        # Import and run the analysis
        from app import FixedPolicyPulseAI
        
        processor = FixedPolicyPulseAI('mock_data.csv')
        success = processor.run_optimized_pipeline()
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'Analysis completed successfully',
                'data_available': True
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Analysis failed'
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Analysis error: {str(e)}'
        }), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'PolicyPulse Web Server is running',
        'web_dir': WEB_DIR,
        'frontend_dir': FRONTEND_PUBLIC_DIR
    })

def check_directories():
    """Check if required directories exist"""
    if not os.path.exists(WEB_DIR):
        print(f"Warning: {WEB_DIR} directory not found")
        return False
    
    if not os.path.exists(FRONTEND_PUBLIC_DIR):
        print(f"Warning: {FRONTEND_PUBLIC_DIR} directory not found")
        return False
    
    return True

def main():
    """Main function to run the web server"""
    print("="*60)
    print("POLICYPULSE WEB SERVER")
    print("="*60)
    
    if not check_directories():
        print("Some directories are missing. Please ensure the project structure is correct.")
        print("Required directories:")
        print(f"- {WEB_DIR}/ (for web frontend files)")
        print(f"- {FRONTEND_PUBLIC_DIR}/ (for generated data files)")
    
    print(f"\nStarting web server on http://localhost:{PORT}")
    print("Available endpoints:")
    print(f"- http://localhost:{PORT}/ (Main dashboard)")
    print(f"- http://localhost:{PORT}/clause-details.html (Clause details)")
    print(f"- http://localhost:{PORT}/api/provision-summary (API: Provision data)")
    print(f"- http://localhost:{PORT}/api/individual-comments (API: Comments data)")
    print(f"- http://localhost:{PORT}/api/word-cloud-data (API: Word cloud data)")
    print(f"- http://localhost:{PORT}/api/run-analysis (API: Run analysis)")
    print(f"- http://localhost:{PORT}/api/health (API: Health check)")
    print("\nPress Ctrl+C to stop the server")
    print("="*60)
    
    try:
        # Use gunicorn in production, Flask dev server in development
        if os.environ.get('ENVIRONMENT') == 'production':
            # This will be handled by gunicorn via Procfile
            pass
        else:
            app.run(host='0.0.0.0', port=PORT, debug=True)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Server error: {e}")

if __name__ == '__main__':
    main()
