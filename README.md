# Gmail Email Tracking System

A professional email tracking system built with Flask that tracks when emails are opened and links are clicked. Perfect for marketers, businesses, and anyone who wants to understand their email effectiveness.

## 🚀 Features

### Core Functionality
- **📧 Email Open Tracking**: 1x1 pixel tracking for real-time email open detection
- **🔗 Link Click Tracking**: Redirect URLs for comprehensive click analytics
- **✉️ Gmail Integration**: OAuth2 authentication with Gmail API
- **📊 Analytics Dashboard**: Beautiful charts and real-time statistics
- **🎨 Rich Email Composer**: HTML editor with preview functionality

### Advanced Features
- **📱 Responsive Design**: Works perfectly on mobile and desktop
- **🛡️ Security**: Input validation, CSRF protection, and secure authentication
- **📈 Performance Metrics**: Open rates, click rates, and engagement analytics
- **🔄 Real-time Updates**: Live dashboard updates and notifications
- **📁 File Management**: Support for email attachments and media

## 🛠️ Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| **Backend** | Python Flask | 2.3.3+ |
| **Database** | SQLite/PostgreSQL | - |
| **Email API** | Gmail API | v1 |
| **Frontend** | HTML5, CSS3, JavaScript | - |
| **UI Framework** | Bootstrap 5 | 5.3.0+ |
| **Charts** | Chart.js | 3.9+ |
| **Authentication** | Google OAuth2 | - |
| **Image Processing** | Pillow (PIL) | 10.1.0+ |

## 📋 Prerequisites

- Python 3.9 or higher
- Gmail account with API access
- Google Cloud Platform project
- Modern web browser

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd gmail_tracker
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download `credentials.json` to project root

### 4. Configure Environment

Create a `.env` file in the project root:

```env
# Flask Configuration
SECRET_KEY=your-super-secret-key-here
FLASK_DEBUG=True
FLASK_ENV=development

# Gmail API Configuration
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:5000/gmail/callback

# Database Configuration
DATABASE_URL=sqlite:///gmail_tracking.db

# Security Configuration
SESSION_COOKIE_SECURE=False
SESSION_LIFETIME_HOURS=24
```

### 5. Initialize Database

```bash
python -c "from app import app, db; app.app_context().run(lambda: db.create_all())"
```

### 6. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📁 Project Structure

```
gmail_tracker/
├── app.py                 # Main Flask application
├── models.py             # Database models
├── gmail_service.py      # Gmail API integration
├── tracking.py           # Tracking logic
├── email_sender.py       # Email sending functionality
├── utils.py              # Helper functions
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Landing page
│   ├── login.html        # Login form
│   ├── register.html     # Registration form
│   ├── dashboard.html    # Main dashboard
│   ├── compose.html      # Email composer
│   ├── emails.html       # Email list
│   └── email_detail.html # Email details
├── static/               # Static assets
│   ├── css/
│   │   └── style.css     # Custom styles
│   └── js/
│       └── main.js       # JavaScript functions
└── database/             # Database files
    └── tracking.db       # SQLite database
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key | Required |
| `GOOGLE_CLIENT_ID` | Gmail API client ID | Required |
| `GOOGLE_CLIENT_SECRET` | Gmail API client secret | Required |
| `DATABASE_URL` | Database connection string | SQLite |
| `FLASK_DEBUG` | Enable debug mode | False |
| `MAX_EMAILS_PER_DAY` | Daily email limit | 1000 |
| `TRACKING_RETENTION_DAYS` | Data retention period | 365 |

### Gmail API Setup

1. **Enable Gmail API**:
   - Go to Google Cloud Console
   - Navigate to APIs & Services > Library
   - Search for "Gmail API" and enable it

2. **Create OAuth 2.0 Credentials**:
   - Go to APIs & Services > Credentials
   - Click "Create Credentials" > "OAuth 2.0 Client IDs"
   - Choose "Desktop application"
   - Download the JSON file

3. **Configure OAuth Consent Screen**:
   - Add your domain to authorized domains
   - Add test users if in testing mode

## 📊 Usage

### 1. User Registration & Login

- Users can register with email and password
- Secure password hashing and validation
- Session management with Flask-Login

### 2. Gmail Authentication

- Click "Connect Gmail" in user menu
- Complete OAuth2 flow
- Grant necessary permissions

### 3. Composing Emails

- Rich HTML editor with formatting tools
- Real-time preview functionality
- Support for multiple recipients
- Automatic tracking pixel insertion

### 4. Sending Campaigns

- Compose email content
- Add recipients (comma-separated)
- Send with tracking enabled
- Monitor delivery status

### 5. Analytics Dashboard

- Real-time email statistics
- Open and click rates
- Performance charts
- Recent activity feed

## 🔍 Tracking Features

### Email Open Tracking

- **Invisible Pixel**: 1x1 transparent tracking pixel
- **Real-time Detection**: Instant open notifications
- **Device Information**: Browser, OS, and device details
- **IP Address Logging**: Geographic tracking support

### Link Click Tracking

- **Automatic Processing**: All links automatically tracked
- **Redirect URLs**: Seamless user experience
- **Click Analytics**: Detailed click statistics
- **Performance Metrics**: Click-through rates

### Analytics & Reporting

- **Dashboard Overview**: Key metrics at a glance
- **Performance Charts**: Visual data representation
- **Email History**: Complete campaign tracking
- **Export Functionality**: Data export capabilities

## 🛡️ Security Features

- **Input Validation**: XSS and injection protection
- **CSRF Protection**: Cross-site request forgery prevention
- **Secure Sessions**: HTTP-only cookies and secure flags
- **Rate Limiting**: API abuse prevention
- **Password Security**: Secure hashing algorithms

## 📱 Responsive Design

- **Mobile-First**: Optimized for mobile devices
- **Bootstrap 5**: Modern, responsive UI framework
- **Touch-Friendly**: Mobile-optimized interactions
- **Cross-Browser**: Compatible with all modern browsers

## 🚀 Deployment

### Development

```bash
python app.py
```

### Production

```bash
# Using Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using Docker
docker build -t gmail-tracker .
docker run -p 5000:5000 gmail-tracker
```

### Environment Variables

Set production environment variables:

```bash
export FLASK_ENV=production
export SECRET_KEY=your-production-secret-key
export DATABASE_URL=postgresql://user:pass@host/db
export GOOGLE_CLIENT_ID=your-client-id
export GOOGLE_CLIENT_SECRET=your-client-secret
```

## 📈 Performance Optimization

- **Database Indexing**: Optimized queries for large datasets
- **Caching**: Redis integration for improved performance
- **Async Processing**: Background task processing
- **CDN Integration**: Static asset optimization

## 🧪 Testing

### Run Tests

```bash
# Unit tests
python -m pytest tests/

# Integration tests
python -m pytest tests/integration/

# Coverage report
python -m pytest --cov=app tests/
```

### Test Configuration

```bash
export FLASK_ENV=testing
export TESTING=True
```

## 📝 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Landing page |
| `GET` | `/dashboard` | User dashboard |
| `GET` | `/compose` | Email composer |
| `POST` | `/compose` | Send email |
| `GET` | `/emails` | Email list |
| `GET` | `/email/<id>` | Email details |
| `GET` | `/api/stats` | Analytics data |
| `GET` | `/tracking/pixel/<id>` | Tracking pixel |
| `GET` | `/tracking/link/<id>/<url>` | Link tracking |

### Authentication

All protected endpoints require user authentication via Flask-Login.

## 🔧 Troubleshooting

### Common Issues

1. **Gmail API Authentication Failed**
   - Verify credentials.json file
   - Check OAuth consent screen configuration
   - Ensure Gmail API is enabled

2. **Database Connection Error**
   - Verify database file permissions
   - Check DATABASE_URL configuration
   - Run database initialization

3. **Tracking Not Working**
   - Check firewall settings
   - Verify tracking pixel URLs
   - Ensure JavaScript is enabled

### Debug Mode

Enable debug mode for detailed error messages:

```bash
export FLASK_DEBUG=True
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Flask community for the excellent web framework
- Bootstrap team for the responsive UI components
- Chart.js for beautiful data visualization
- Google for the Gmail API

## 📞 Support

For support and questions:

- Create an issue on GitHub
- Check the documentation
- Review troubleshooting section

## 🔮 Future Enhancements

- **Advanced Analytics**: A/B testing and segmentation
- **Email Templates**: Pre-built campaign templates
- **Automation**: Scheduled email campaigns
- **Integration**: CRM and marketing tool connections
- **Mobile App**: Native mobile application
- **API Access**: RESTful API for external integrations

---

**Built with ❤️ using Flask and modern web technologies**
