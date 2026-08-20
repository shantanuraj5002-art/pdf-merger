from flask import Flask, render_template, request, send_file, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from PyPDF2 import PdfMerger
import os
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Google OAuth configuration
app.config['GOOGLE_CLIENT_ID'] = os.getenv('GOOGLE_CLIENT_ID')
app.config['GOOGLE_CLIENT_SECRET'] = os.getenv('GOOGLE_CLIENT_SECRET')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
oauth = OAuth(app)

# Register Google OAuth
google = oauth.register(
    name='google',
    client_id=app.config['GOOGLE_CLIENT_ID'],
    client_secret=app.config['GOOGLE_CLIENT_SECRET'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

ALLOWED_EXTENSIONS = {'pdf'}

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(200), nullable=True)  # Nullable for OAuth users
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    oauth_provider = db.Column(db.String(50), nullable=True)  # 'google' or None

    def __repr__(self):
        return f'<User {self.email}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember-me') == 'on'

        user = User.query.filter_by(email=email).first()

        if user and user.password and check_password_hash(user.password, password):
            login_user(user, remember=remember)
            flash('Successfully logged in!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')

    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')

        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered', 'error')
            return render_template('signup.html')

        # Create new user
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(email=email, name=name, password=hashed_password)

        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        flash('Account created successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('signup.html')

@app.route('/login/google')
def google_login():
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/login/google/callback')
def google_callback():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')

    if user_info:
        email = user_info['email']
        name = user_info.get('name', email)

        # Check if user exists
        user = User.query.filter_by(email=email).first()

        if not user:
            # Create new user
            user = User(
                email=email,
                name=name,
                oauth_provider='google'
            )
            db.session.add(user)
            db.session.commit()

        login_user(user)
        flash('Successfully logged in with Google!', 'success')
        return redirect(url_for('dashboard'))

    flash('Failed to login with Google', 'error')
    return redirect(url_for('login'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Successfully logged out', 'success')
    return redirect(url_for('login'))

@app.route('/api/user')
@login_required
def get_user():
    return jsonify({
        'name': current_user.name,
        'email': current_user.email
    })

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/pricing')
def pricing():
    return render_template('pricing.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_id = str(uuid.uuid4())
        unique_filename = f"{file_id}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)

        # Get page count
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(filepath)
            page_count = len(reader.pages)
        except Exception as e:
            os.remove(filepath)
            return jsonify({'error': f'Error reading PDF: {str(e)}'}), 500

        return jsonify({
            'file_id': file_id,
            'original_name': filename,
            'page_count': page_count
        })
    else:
        return jsonify({'error': 'Only PDF files are allowed'}), 400

@app.route('/merge', methods=['POST'])
@login_required
def merge_pdfs():
    data = request.get_json()

    if not data or 'files' not in data:
        return jsonify({'error': 'No files provided'}), 400

    files_data = data['files']

    if len(files_data) < 1:
        return jsonify({'error': 'Please upload at least 1 PDF file'}), 400

    uploaded_files = []

    try:
        merger = PdfMerger()

        for file_info in files_data:
            file_id = file_info['file_id']
            original_name = file_info['original_name']
            pages = file_info.get('pages')  # List of page numbers or None for all pages

            # Find the file in uploads folder
            filepath = None
            for filename in os.listdir(app.config['UPLOAD_FOLDER']):
                if filename.startswith(file_id):
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    break

            if not filepath or not os.path.exists(filepath):
                raise Exception(f'File not found: {original_name}')

            uploaded_files.append(filepath)

            # Append pages (all or selected)
            if pages and len(pages) > 0:
                # Convert to 0-indexed for PyPDF2
                page_indices = [p - 1 for p in pages]
                merger.append(filepath, pages=page_indices)
            else:
                merger.append(filepath)

        output_filename = f"merged_{uuid.uuid4()}.pdf"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

        merger.write(output_path)
        merger.close()

        # Clean up uploaded files
        for file in uploaded_files:
            if os.path.exists(file):
                os.remove(file)

        return send_file(output_path, as_attachment=True, download_name='merged.pdf')

    except Exception as e:
        # Clean up on error
        for file in uploaded_files:
            if os.path.exists(file):
                os.remove(file)
        return jsonify({'error': f'Error merging PDFs: {str(e)}'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
