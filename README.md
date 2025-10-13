# PolicyPulse - AI-Powered Policy Analysis Platform

![PolicyPulse Logo](https://img.shields.io/badge/PolicyPulse-AI%20Powered%20Policy%20Analysis-blue?style=for-the-badge&logo=brain)

## 🎯 Overview

PolicyPulse is an intelligent platform that transforms public consultation data into actionable policy insights using advanced AI analysis. It helps government officials and policy makers systematically analyze public feedback and generate data-driven recommendations.

## ✨ Key Features

- **🤖 AI-Powered Analysis**: Uses Groq API (Llama 3.3) for intelligent sentiment analysis and controversy scoring
- **📊 Interactive Dashboard**: Modern web interface with real-time visualizations
- **🔥 Hot Clauses Detection**: Automatically identifies the most controversial policy provisions
- **👥 Stakeholder Insights**: AI-driven analysis of different stakeholder group concerns
- **💡 Smart Recommendations**: Generates 3 specific, actionable recommendations per provision
- **📈 Word Cloud Visualization**: Extracts meaningful policy keywords from comments
- **📋 Export Functionality**: CSV and PDF export for reports
- **🔐 Secure Authentication**: Firebase-based user authentication system

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/policypulse.git
   cd policypulse
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (Optional)**
   Create a `.env` file in the project root:
   ```bash
   GROQ_API_KEY=your_groq_api_key_here
   SECRET_KEY=your_secret_key_here
   ```

4. **Run the application**
   ```bash
   python web_server.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## 📁 Project Structure

```
PolicyPulse/
├── app.py                    # Main AI analysis engine
├── web_server.py            # Flask web server
├── requirements.txt          # Python dependencies
├── mock_data.csv            # Sample consultation data
├── web/                     # Frontend files
│   ├── index.html          # Main dashboard
│   ├── ai-insights.html    # AI insights page
│   ├── clause-details.html # Clause details page
│   ├── app.js              # Main JavaScript
│   ├── ai-insights.js      # AI insights JavaScript
│   ├── clause-details.js   # Clause details JavaScript
│   ├── comments.js         # Comments management
│   └── styles.css          # Styling
├── login/                   # Authentication files
│   ├── signup-login.html   # Login page
│   ├── auth.js            # Authentication JavaScript
│   └── auth.css           # Authentication styling
├── frontend/public/        # Generated data files
└── Procfile               # Heroku deployment config
```

## 🔧 API Endpoints

- `GET /api/provision-summary` - Get policy analysis data
- `GET /api/individual-comments` - Get individual comments
- `GET /api/word-cloud-data` - Get word cloud data
- `POST /api/run-analysis` - Run new analysis
- `GET /api/health` - Health check
- `POST /api/auth/login` - User authentication
- `POST /api/auth/logout` - User logout

## 🎨 Features in Detail

### AI Analysis Engine
- **Sentiment Analysis**: Classifies comments as positive/negative/neutral
- **Controversy Scoring**: AI calculates controversy scores for each provision
- **Smart Recommendations**: Generates 3 specific, actionable recommendations per provision
- **Stakeholder Analysis**: Analyzes different stakeholder group concerns
- **Word Cloud Generation**: Extracts meaningful policy keywords

### Interactive Dashboard
- **Priority Worklist**: Shows most controversial provisions first
- **Hot Clauses Cards**: Top 3 most controversial provisions
- **Sentiment Visualization**: Charts showing overall sentiment breakdown
- **Stakeholder Filtering**: Filter by stakeholder type
- **Export Options**: CSV and PDF export functionality

## 🚀 Deployment

### Heroku Deployment
1. Create a Heroku app
2. Set environment variables:
   ```bash
   heroku config:set GROQ_API_KEY=your_groq_api_key
   heroku config:set SECRET_KEY=your_secret_key
   heroku config:set ENVIRONMENT=production
   ```
3. Deploy:
   ```bash
   git push heroku main
   ```

### Other Platforms
- **Railway**: Connect GitHub repository and set environment variables
- **Render**: Create Web Service and connect repository
- **DigitalOcean**: Use App Platform with Python buildpack

## 🛠️ Development

### Adding New Features
1. Modify the analysis in `app.py`
2. Update the web interface in `web/` files
3. Add new API endpoints in `web_server.py`
4. Test the integration

### Customizing the Dashboard
- Edit `web/styles.css` for styling changes
- Modify `web/app.js` for functionality changes
- Update `web/index.html` for layout changes

## 📊 Data Format

The system processes CSV files with the following columns:
- `comment_text`: The actual comment content
- `stakeholder_type`: Type of stakeholder (e.g., "Tech Startup", "Citizens")
- `provision_number`: Policy provision being commented on
- `comment_id`: Unique identifier for each comment

## 🔐 Authentication

The platform uses Firebase Authentication for user management:
- Secure login/logout functionality
- Session management
- Protected routes
- User session handling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Python Flask
- AI powered by Groq API (Llama 3.3)
- Frontend uses Chart.js and WordCloud2.js
- Authentication by Firebase
- Icons by Font Awesome

## 📞 Support

If you encounter any issues:
1. Check the console output for error messages
2. Verify all dependencies are installed
3. Ensure environment variables are set correctly
4. Check the [Issues](https://github.com/yourusername/policypulse/issues) page

---

**PolicyPulse** - Transforming Public Consultation Analysis with AI 🚀
