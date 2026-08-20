# PDF Merger Pro - Setup Instructions

## Overview
This is a Flask-based PDF merger application with authentication, featuring an animated sign-in/sign-up interface. Users can upload multiple PDFs, select specific pages, and merge them into a single document.

## Features
- ✨ Animated glassmorphic UI with 3D card effects
- 🔐 User authentication (email/password + Google OAuth)
- 📄 Upload multiple PDFs
- 🎯 Select specific pages from each PDF
- ⚡ Fast merging with PyPDF2
- 💾 SQLite database for user management

## Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- A Google Cloud project (for Google OAuth - optional)

## Installation

### 1. Clone/Download the Project
```bash
cd pdf-merger
```

### 2. Create a Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:

```bash
# Copy the template
cp .env.example .env
```

Edit `.env` with your values:
```env
SECRET_KEY=your-secret-key-here-change-this-in-production
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret
```

**Important:** 
- Change `SECRET_KEY` to a random string in production
- Google OAuth is optional - you can skip it and use email/password authentication

### 5. Set Up Google OAuth (Optional)

If you want to enable "Sign in with Google":

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google+ API
4. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
5. Set application type to "Web application"
6. Add authorized redirect URIs:
   - `http://localhost:5000/login/google/callback` (for local development)
   - `https://yourdomain.com/login/google/callback` (for production)
7. Copy the Client ID and Client Secret to your `.env` file

Detailed instructions are in `GOOGLE_OAUTH_SETUP.md`

### 6. Initialize the Database
The database will be created automatically on first run. The app uses SQLite with the file `instance/users.db`.

### 7. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage

### First Time Setup
1. Navigate to `http://localhost:5000`
2. You'll be redirected to the login page
3. Click "Sign up" to create an account
4. Fill in your name, email, and password (minimum 6 characters)
5. Or use "Sign in with Google" if configured

### Merging PDFs
1. After logging in, you'll see the main dashboard
2. Click the upload area or drag and drop PDF files
3. Each uploaded PDF will show its pages in a grid
4. Click on page numbers to select/deselect specific pages
   - If no pages are selected, all pages will be included
   - If some pages are selected, only those will be included
5. Click "Merge PDFs" to combine them
6. The merged PDF will download automatically

### Pricing Tiers (Display Only)
The app includes a pricing UI, but all features are currently available to all users. Implement tier restrictions in the backend if needed.

## Project Structure
```
pdf-merger/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── .env.example          # Environment template
├── templates/
│   ├── login.html        # Animated login page
│   ├── signup.html       # Animated signup page
│   └── index.html        # Main PDF merger interface
├── instance/
│   └── users.db          # SQLite database (auto-created)
├── uploads/              # Temporary PDF storage (auto-created)
└── outputs/              # Merged PDF storage (auto-created)
```

## Development

### Database Management
The app uses Flask-SQLAlchemy with SQLite. The database is created automatically on first run.

To reset the database:
```bash
# Stop the app, then delete the database file
rm instance/users.db

# Restart the app to create a fresh database
python app.py
```

### Environment Modes
- **Development:** Set `debug=True` in `app.py` (default)
- **Production:** Set `debug=False` and use a production WSGI server like Gunicorn

### Production Deployment Checklist
- [ ] Change `SECRET_KEY` to a strong random string
- [ ] Set `debug=False` in app.py
- [ ] Use a production database (PostgreSQL, MySQL) instead of SQLite
- [ ] Configure HTTPS for OAuth redirects
- [ ] Set up proper file storage (S3, etc.) for uploads/outputs
- [ ] Configure session timeouts and security headers
- [ ] Set up automatic cleanup of old uploaded/merged PDFs

## Troubleshooting

### "No module named 'flask'"
Install dependencies: `pip install -r requirements.txt`

### Google OAuth not working
1. Check that `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set in `.env`
2. Verify redirect URI in Google Cloud Console matches your app URL
3. Make sure Google+ API is enabled

### Database errors
Delete `instance/users.db` and restart the app to create a fresh database

### Port 5000 already in use
Change the port in `app.py`: `app.run(debug=True, port=5001)`

## Security Notes
- Never commit `.env` file to version control
- Use strong passwords (minimum 6 characters enforced)
- Passwords are hashed with pbkdf2:sha256
- Files are stored with unique UUIDs to prevent collisions
- Uploaded files are deleted after merging

## License
MIT License - feel free to use for personal or commercial projects

## Support
For issues or questions, please open an issue on GitHub or contact support.

---

Built with ❤️ using Flask, TailwindCSS, and pure CSS animations (no JavaScript frameworks!)
