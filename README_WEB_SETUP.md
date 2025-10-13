# PolicyPulse Web Dashboard Setup

This guide will help you set up and run the PolicyPulse web dashboard with proper backend integration.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up Environment Variables (Optional)
Create a `.env` file in the project root with your Groq API key:
```
GROQ_API_KEY=your_groq_api_key_here
```
*Note: The system will work without this, but AI features will be limited.*

### 3. Run the Complete System
```bash
python start_server.py
```

This will:
- Check all requirements
- Run the initial policy analysis
- Start the web server
- Open your browser to `http://localhost:5000`

## Manual Setup (Alternative)

### Step 1: Run Analysis
```bash
python app.py
```

### Step 2: Start Web Server
```bash
python web_server.py
```

### Step 3: Open Browser
Navigate to `http://localhost:5000`

## Features

### Web Dashboard
- **Main Dashboard**: View priority worklist with controversy scores
- **Hot Clauses**: Top 3 most controversial provisions
- **Sentiment Analysis**: Visual breakdown of comment sentiment
- **Word Cloud**: Key terms from all comments
- **Stakeholder Filtering**: Filter by stakeholder type
- **Export Options**: CSV and PDF export functionality

### API Endpoints
- `GET /api/provision-summary` - Get provision analysis data
- `GET /api/individual-comments` - Get individual comments
- `GET /api/word-cloud-data` - Get word cloud data
- `POST /api/run-analysis` - Run new analysis
- `GET /api/health` - Health check

### Interactive Features
- **Run Analysis Button**: Re-run the policy analysis from the web interface
- **Clause Details**: Click "View Details" to see individual comments for each provision
- **Real-time Updates**: Data refreshes automatically after analysis

## File Structure

```
├── app.py                 # Main analysis engine
├── web_server.py          # Flask web server
├── start_server.py        # Startup script
├── requirements.txt       # Python dependencies
├── mock_data.csv         # Sample data
├── web/                  # Web frontend files
│   ├── index.html        # Main dashboard
│   ├── clause-details.html # Clause details page
│   ├── app.js           # Main JavaScript
│   ├── clause-details.js # Details page JavaScript
│   └── styles.css       # Styling
├── frontend/public/      # Generated data files (React app)
└── web/                 # Generated data files (Web app)
```

## Troubleshooting

### Common Issues

1. **"Error loading data" message**
   - Ensure the web server is running
   - Check that analysis has been run (JSON files exist)
   - Try refreshing the page

2. **Analysis fails**
   - Check that `mock_data.csv` exists
   - Verify Python dependencies are installed
   - Check console for error messages

3. **Port 5000 already in use**
   - Change the PORT variable in `web_server.py`
   - Or kill the process using port 5000

4. **CORS errors**
   - The web server includes CORS headers
   - Make sure you're accessing via `http://localhost:5000`, not `file://`

### Data Flow

1. **Analysis**: `app.py` processes `mock_data.csv` and generates JSON files
2. **Storage**: JSON files are saved to both `web/` and `frontend/public/` directories
3. **Serving**: `web_server.py` serves the web files and provides API endpoints
4. **Frontend**: JavaScript fetches data via API endpoints with fallback to direct files

## Development

### Adding New Features
1. Modify the analysis in `app.py`
2. Update the web interface in `web/` files
3. Add new API endpoints in `web_server.py`
4. Test the integration

### Customizing the Dashboard
- Edit `web/styles.css` for styling changes
- Modify `web/app.js` for functionality changes
- Update `web/index.html` for layout changes

## Support

If you encounter issues:
1. Check the console output for error messages
2. Verify all files are in the correct locations
3. Ensure all dependencies are installed
4. Try running the analysis manually first

The system is designed to be robust with fallback mechanisms, so it should work even if some components fail.
