from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_cors import CORS
import firebase_admin
from firebase_admin import credentials, firestore, auth
import os
from datetime import datetime, timedelta
import json
import secrets
import hashlib
from functools import wraps
import uuid
import requests

# Initialize Flask app
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Generate secure random key
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)  # Session timeout
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
CORS(app)

# Firebase configuration
# Your actual Firebase service account credentials
FIREBASE_CONFIG = {
    "type": "service_account",
    "project_id": "llmhackthon",
    "private_key_id": "380f755fe7bd540f232ac722edf583b74a2bfe95",
    "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDOtegX0+mudAWO\nCYMQz+F3HQGKLb/W1i7zUeoRVOolYGtGyHUhih2aN35zFBg7MnXSQ31nZNJlEPa4\nSN+L223oIUwTuvRjqUwARvHts5yelDVVvdJt2gkhLCWYGT8hsLp77yhxmLqZxIMP\nuHx3ij2OVBmYbkwRVf3KBOrIBO35OwELFFpyQqcg5Hwq7AjguR/NOzXeZHRw+wwb\nOdYZYuAygLUClrxsGAFyT6vyzwk5ugoDJFhfNfATjWNmGu63TGgl3c/B4um8jsBA\nX9uG2vqEhqrLUuA4MrEKi6SG4KT152fQvWzUO9ZXkCJLPtcxp/6/vvuFRj3knCkD\nEi3k3IizAgMBAAECggEAA0SE4ruK2iMjY1drJvziR4vB1nlaqv6/x0DoPlXlTan0\niC3rDBiu1x1Bdng+2dC2ZBiFBvllCgv2mnssbX2OgzjjhvxRmLG4bdixQlywgSE+\npphVlz73HfsgrQLZKKMuj378WK9dY8jjeYAlF46r4nAZ53r24N9HH8ZsH7VUPbhV\nye1go6b/GrHR04FT4T62VnOPdyBWfdWoy4+fMlaJV7mPX0wFeeL57faSvCxf9Stx\nre49/pOkXUozS2c7EVVuDKrBHP6OMHZQkzr+ZQGojywWpWtlkjodEQbrTNh/RK+O\n5G3EKg1gxg7CpAJu4wI5UHfobMsir4U5l2yi7P3gQQKBgQDoNaNSphm0fDfbrDU0\njYsZiWvNTGYD51M3NlREJ8cVDZ8AqRHohqkxys6xVU2Z1FyBXsjxALCCIl/pQFgw\nDWRCccVIL30UV5mFwTakXtZZRdgMgf9ZU0mIFbNMTK7ASBrFUxvKaGvG9d7fewSm\nUmL0a1rjCb3RA1h9XxP9A1HNeQKBgQDj43xB3BCLbhVFO7X+MO7ecM7vUcuha/c+\nWmpTMHBh0CYg3SDOe495bg0pYW6fclzUaRJHiZtvsEv5Qc0BvJBUoR4FKbUb0JIh\nZ4un1fdkvwQpR9VCSsuumucXDMcdtvwu2WQ0wG98PzaGVGjrU6DiILD4rg0AfHfI\nJOzOoBu4iwKBgHfwtKKNDvvtqYB666Rwc+fF1nvdOVhM1OvQ0Se/EBKszXMu4QQl\nAiGo6qgoMoQBb6KXDd2GCKW/EaFOTf7L+/xh/Y+yj73BHZg723h9T+QesmCLiRRf\nc7yp0MnZVe4VkFZZ/iHHW9wRxYPTa+xo45nyFajtsDDUtJFVWeK3IzqpAoGBANS6\nUQ7Fl6ggTbjAIYY0NXbtxS3/o99+gmDxU9luGSolfMImyW4WR3sp8R1Ut0geIGuj\n3Y1r9e4PmwwFkZJybCSj9fsJ0OczDoYiO2qjwHmKGh9Sz88/NN07+kY5BlJFsykk\ng3b+v9MyyvogJ4StHzyXGbw59SckCUiKt4e2S8o7AoGBAIy4l5ySSIX5e3ffV23f\nbjqUgTIXsRSInOoeMVvqr6m8xvAH/lK6NlOf09AToVXydh6wb6VI8swxD3FkIguk\ns00ffc/R+Ftv0j9dotSRzZwrPkfdmTQD9LEALwbb7mqkONiYwlQB/1UVX5DUCm7m\nsXe9G1XfD526J1lcCSWcwaIN\n-----END PRIVATE KEY-----\n",
    "client_email": "firebase-adminsdk-fbsvc@llmhackthon.iam.gserviceaccount.com",
    "client_id": "104177610690185121067",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-fbsvc%40llmhackthon.iam.gserviceaccount.com",
    "universe_domain": "googleapis.com"
}

# Google OAuth configuration
GOOGLE_OAUTH_CONFIG = {
    "client_id": "104177610690185121067",  # Use your Firebase Web Client ID
    "client_secret": "",  # Not needed for Firebase Auth
    "redirect_uri": "http://localhost:5000/auth/google/callback",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "userinfo_uri": "https://www.googleapis.com/oauth2/v2/userinfo"
}

# Initialize Firebase Admin SDK
try:
    # Try to initialize with service account
    cred = credentials.Certificate(FIREBASE_CONFIG)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Firebase initialized successfully")
except Exception as e:
    print(f"Firebase initialization error: {e}")
    # Fallback: initialize without credentials for development
    try:
        firebase_admin.initialize_app()
        db = firestore.client()
        print("Firebase initialized in development mode")
    except:
        print("Firebase not available - running in local mode")
        db = None

# Custom Jinja2 filter for date formatting
def format_date(value, format_type='full'):
    """Format date value safely with different format options"""
    if isinstance(value, str):
        try:
            # Try to parse ISO format string
            dt = datetime.fromisoformat(value)
        except ValueError:
            # If parsing fails, return the original string
            return value
    elif hasattr(value, 'strftime'):
        # If it's a datetime object
        dt = value
    else:
        # Fallback
        return str(value)
    
    # Apply different formats based on format_type
    if format_type == 'short':
        return dt.strftime('%B %d')
    elif format_type == 'time':
        return dt.strftime('%B %d, %Y at %I:%M %p')
    else:
        # Default full format
        return dt.strftime('%B %d, %Y')

# Register the filter with Flask app
app.jinja_env.filters['format_date'] = format_date

# Authentication decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if 'role' not in session or session['role'] != 'admin':
            flash('Admin access required', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# User management functions
def hash_password(password):
    """Hash password with salt"""
    salt = secrets.token_hex(16)
    hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return salt + hash_obj.hex()

def verify_password(password, hashed):
    """Verify password against hash"""
    salt = hashed[:32]
    hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return hashed[32:] == hash_obj.hex()

def create_user(email, password, name, role='user', google_id=None, photo_url=None):
    """Create a new user"""
    if db:
        user_id = str(uuid.uuid4())
        user_data = {
            'id': user_id,
            'email': email,
            'name': name,
            'role': role,
            'created_at': datetime.now(),
            'last_login': None
        }
        
        # Add password hash if provided
        if password:
            user_data['password_hash'] = hash_password(password)
        
        # Add Google ID if provided
        if google_id:
            user_data['google_id'] = google_id
        
        # Add photo URL if provided
        if photo_url:
            user_data['photo_url'] = photo_url
        
        db.collection('users').document(user_id).set(user_data)
        return user_id
    return None

def authenticate_user(email, password):
    """Authenticate user login"""
    if db:
        users_ref = db.collection('users').where('email', '==', email).limit(1)
        user_doc = next(users_ref.stream(), None)
        
        if user_doc and verify_password(password, user_doc.get('password_hash')):
            user_data = user_doc.to_dict()
            # Update last login
            db.collection('users').document(user_doc.id).update({
                'last_login': datetime.now()
            })
            return user_data
    return None

# Routes
@app.route('/')
def index():
    """Main website page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = authenticate_user(email, password)
        if user:
            session.permanent = True
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['role'] = user['role']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
        elif len(password) < 8:
            flash('Password must be at least 8 characters', 'error')
        else:
            # Check if user already exists
            if db:
                existing_user = db.collection('users').where('email', '==', email).limit(1).stream()
                existing_user_list = list(existing_user)
                
                if existing_user_list:
                    # Check if user exists but doesn't have a password (Google-only user)
                    user_doc = existing_user_list[0]
                    user_data = user_doc.to_dict()
                    
                    if 'password_hash' not in user_data:
                        # User exists with Google but no password, add password
                        db.collection('users').document(user_doc.id).update({
                            'password_hash': hash_password(password)
                        })
                        flash('Password added to your Google account! Please login.', 'success')
                        return redirect(url_for('login'))
                    else:
                        flash('Email already registered', 'error')
                else:
                    user_id = create_user(email, password, name)
                    if user_id:
                        flash('Registration successful! Please login.', 'success')
                        return redirect(url_for('login'))
                    else:
                        flash('Registration failed', 'error')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

@app.route('/auth/google')
def google_auth():
    """Initiate Google OAuth flow"""
    auth_url = f"{GOOGLE_OAUTH_CONFIG['auth_uri']}?client_id={GOOGLE_OAUTH_CONFIG['client_id']}&redirect_uri={GOOGLE_OAUTH_CONFIG['redirect_uri']}&scope=openid%20email%20profile&response_type=code"
    return redirect(auth_url)

@app.route('/auth/google/callback')
def google_auth_callback():
    """Handle Google OAuth callback"""
    code = request.args.get('code')
    if not code:
        flash('Authentication failed', 'error')
        return redirect(url_for('login'))
    
    try:
        # Exchange code for access token
        token_response = requests.post(GOOGLE_OAUTH_CONFIG['token_uri'], data={
            'client_id': GOOGLE_OAUTH_CONFIG['client_id'],
            'client_secret': GOOGLE_OAUTH_CONFIG['client_secret'],
            'code': code,
            'grant_type': 'authorization_code',
            'redirect_uri': GOOGLE_OAUTH_CONFIG['redirect_uri']
        })
        
        if token_response.status_code != 200:
            flash('Authentication failed', 'error')
            return redirect(url_for('login'))
        
        token_data = token_response.json()
        access_token = token_data.get('access_token')
        
        # Get user info from Google
        userinfo_response = requests.get(
            GOOGLE_OAUTH_CONFIG['userinfo_uri'],
            headers={'Authorization': f'Bearer {access_token}'}
        )
        
        if userinfo_response.status_code != 200:
            flash('Failed to get user information', 'error')
            return redirect(url_for('login'))
        
        userinfo = userinfo_response.json()
        google_id = userinfo.get('id')
        email = userinfo.get('email')
        name = userinfo.get('name', 'Unknown')
        photo_url = userinfo.get('picture', '')
        
        # Check if user exists, if not create new user
        if db:
            # Try to find existing user by Google ID or email
            existing_user = None
            
            # First try to find by Google ID
            users_ref = db.collection('users').where('google_id', '==', google_id).limit(1)
            user_doc = next(users_ref.stream(), None)
            
            if user_doc:
                existing_user = user_doc.to_dict()
                existing_user['id'] = user_doc.id
            else:
                # Try to find by email
                users_ref = db.collection('users').where('email', '==', email).limit(1)
                user_doc = next(users_ref.stream(), None)
                
                if user_doc:
                    existing_user = user_doc.to_dict()
                    existing_user['id'] = user_doc.id
                    # Update with Google ID
                    db.collection('users').document(user_doc.id).update({
                        'google_id': google_id,
                        'photo_url': photo_url,
                        'last_login': datetime.now()
                    })
            
            if not existing_user:
                # Create new user
                user_id = str(uuid.uuid4())
                user_data = {
                    'id': user_id,
                    'google_id': google_id,
                    'email': email,
                    'name': name,
                    'photo_url': photo_url,
                    'role': 'user',
                    'created_at': datetime.now(),
                    'last_login': datetime.now()
                }
                db.collection('users').document(user_id).set(user_data)
                existing_user = user_data
            
            # Set session
            session.permanent = True
            session['user_id'] = existing_user['id']
            session['user_name'] = existing_user['name']
            session['user_email'] = existing_user['email']
            session['role'] = existing_user.get('role', 'user')
            session['photo_url'] = existing_user.get('photo_url', '')
            
            flash('Google Sign-in successful!', 'success')
            return redirect(url_for('dashboard'))
        
    except Exception as e:
        print(f"Google auth error: {e}")
        flash('Authentication failed', 'error')
    
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    if db:
        # Get user's events
        user_events = []
        events_ref = db.collection('events').where('organizer_id', '==', session['user_id'])
        for doc in events_ref.stream():
            event_data = doc.to_dict()
            event_data['id'] = doc.id
            user_events.append(event_data)
        
        # Get upcoming events
        upcoming_events = []
        now = datetime.now()
        all_events_ref = db.collection('events').where('date', '>=', now).order_by('date').limit(5)
        for doc in all_events_ref.stream():
            event_data = doc.to_dict()
            event_data['id'] = doc.id
            upcoming_events.append(event_data)
        
        return render_template('dashboard.html', 
                             user_events=user_events, 
                             upcoming_events=upcoming_events)
    
    return render_template('dashboard.html', user_events=[], upcoming_events=[])

@app.route('/events')
def events():
    """Public events page"""
    if db:
        events_ref = db.collection('events').order_by('date')
        events_list = []
        for doc in events_ref.stream():
            event_data = doc.to_dict()
            event_data['id'] = doc.id
            
            # Convert date string back to datetime object if it's a string
            if isinstance(event_data.get('date'), str):
                try:
                    event_data['date'] = datetime.fromisoformat(event_data['date'])
                except ValueError:
                    # If parsing fails, keep as string but format it nicely
                    pass
            
            events_list.append(event_data)
        return render_template('events.html', events=events_list)
    
    return render_template('events.html', events=[])

@app.route('/create-event', methods=['GET', 'POST'])
@login_required
def create_event():
    """Create new event page"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date')
        time = request.form.get('time')
        location = request.form.get('location')
        max_participants = int(request.form.get('max_participants', 0))
        event_type = request.form.get('event_type')
        
        if db:
            event_data = {
                'title': title,
                'description': description,
                'date': datetime.fromisoformat(date),
                'time': time,
                'location': location,
                'max_participants': max_participants,
                'event_type': event_type,
                'organizer_id': session['user_id'],
                'organizer_name': session['user_name'],
                'created_at': datetime.now(),
                'participants': [],
                'status': 'active'
            }
            
            db.collection('events').add(event_data)
            flash('Event created successfully!', 'success')
            return redirect(url_for('dashboard'))
    
    return render_template('create_event.html')

@app.route('/ai-generate-event', methods=['POST'])
@login_required
def ai_generate_event():
    """AI-powered event generation"""
    try:
        data = request.get_json()
        event_type = data.get('event_type')
        theme = data.get('theme')
        duration = data.get('duration')
        audience = data.get('audience')
        
        # AI event generation logic (simplified for demo)
        ai_suggestions = generate_ai_event_suggestions(event_type, theme, duration, audience)
        
        return jsonify({
            'success': True,
            'suggestions': ai_suggestions
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ai-update-event-plan', methods=['POST'])
@login_required
def ai_update_event_plan():
    """Update event plan based on changing requirements"""
    try:
        data = request.get_json()
        event_type = data.get('event_type')
        theme = data.get('theme')
        duration = data.get('duration')
        audience = data.get('audience')
        participants = data.get('participants', 50)
        venue_changes = data.get('venue_changes', {})
        food_changes = data.get('food_changes', {})
        
        # Generate updated plan with new requirements
        updated_plan = generate_updated_event_plan(
            event_type, theme, duration, audience, participants, 
            venue_changes, food_changes
        )
        
        return jsonify({
            'success': True,
            'updated_plan': updated_plan
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_updated_event_plan(event_type, theme, duration, audience, participants, venue_changes, food_changes):
    """Generate updated event plan based on changing requirements"""
    
    # Ensure participants and duration are integers for calculations
    try:
        participants_int = int(participants) if participants else 50
        duration_int = int(duration) if duration else 4
    except (ValueError, TypeError):
        participants_int = 50
        duration_int = 4
    
    # Apply venue changes
    if venue_changes.get('capacity_change'):
        participants_int = max(1, participants_int + int(venue_changes['capacity_change']))
    
    if venue_changes.get('duration_change'):
        duration_int = max(1, duration_int + int(venue_changes['duration_change']))
    
    # Recalculate all requirements with new parameters
    venue_requirements = calculate_venue_requirements(event_type, participants_int, duration_int)
    food_plan = calculate_food_requirements(participants_int, duration_int, event_type)
    detailed_schedule = generate_detailed_schedule(event_type, duration_int, theme)
    guest_recommendations = recommend_guests_judges(event_type, theme, participants_int)
    
    # Apply food changes
    if food_changes.get('dietary_restrictions'):
        food_plan['dietary_restrictions'].update(food_changes['dietary_restrictions'])
    
    if food_changes.get('meal_preferences'):
        food_plan['meal_preferences'] = food_changes['meal_preferences']
    
    # Calculate total estimated costs
    total_cost = calculate_total_event_cost(venue_requirements, food_plan, guest_recommendations, participants_int)
    
    updated_plan = {
        'event_type': event_type,
        'theme': theme,
        'duration': duration_int,
        'participants': participants_int,
        'venue_requirements': venue_requirements,
        'food_arrangements': food_plan,
        'detailed_schedule': detailed_schedule,
        'guests_judges': guest_recommendations,
        'total_estimated_cost': total_cost,
        'logistics': generate_logistics_plan(event_type, participants_int, duration_int),
        'risk_assessment': assess_event_risks(event_type, participants_int, duration_int),
        'success_metrics': define_success_metrics(event_type, participants_int),
        'contingency_plans': generate_contingency_plans(event_type, participants_int)
    }
    
    return updated_plan

def calculate_total_event_cost(venue_requirements, food_plan, guest_recommendations, participants):
    """Calculate total estimated event cost"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    venue_cost = float(venue_requirements['estimated_cost'].replace('$', '').replace(',', ''))
    food_cost = float(food_plan['estimated_cost'].replace('$', '').replace(',', ''))
    speaker_cost = float(guest_recommendations['estimated_costs'].replace('$', '').replace(',', ''))
    
    # Additional costs
    materials_cost = participants_int * 25  # $25 per participant for materials
    staff_cost = participants_int * 10      # $10 per participant for staff
    marketing_cost = participants_int * 5   # $5 per participant for marketing
    
    total_cost = venue_cost + food_cost + speaker_cost + materials_cost + staff_cost + marketing_cost
    
    return f"${total_cost:,.0f}"

def generate_logistics_plan(event_type, participants, duration):
    """Generate comprehensive logistics plan"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    logistics = {
        'setup_requirements': {
            'setup_time': calculate_setup_time(event_type, participants_int),
            'staff_required': calculate_staff_requirements(event_type, participants_int),
            'equipment_needed': get_equipment_list(event_type, participants_int),
            'technical_support': get_technical_support(event_type, participants_int)
        },
        'timeline': generate_event_timeline(event_type, duration),
        'communication_plan': generate_communication_plan(event_type, participants_int),
        'emergency_procedures': get_emergency_procedures(event_type, participants_int)
    }
    
    return logistics

def calculate_setup_time(event_type, participants):
    """Calculate setup time based on event type and participants"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    base_setup = 1  # 1 hour base
    
    if event_type == 'hackathon':
        return f"{base_setup + (participants_int // 50)} hours"
    elif event_type == 'conference':
        return f"{base_setup + (participants_int // 100)} hours"
    else:
        return f"{base_setup} hour"

def calculate_staff_requirements(event_type, participants):
    """Calculate staff requirements"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    base_staff = 2
    
    if event_type == 'hackathon':
        return base_staff + (participants_int // 15)
    elif event_type == 'conference':
        return base_staff + (participants_int // 20)
    elif event_type == 'workshop':
        return base_staff + (participants_int // 25)
    else:
        return base_staff + (participants_int // 50)

def get_equipment_list(event_type, participants):
    """Get equipment list based on event type"""
    base_equipment = ['WiFi', 'Power outlets', 'Basic sound system']
    
    if event_type == 'hackathon':
        base_equipment.extend(['High-speed WiFi', 'Power strips', 'Development servers', 'Sleeping areas'])
    elif event_type == 'conference':
        base_equipment.extend(['Multiple projectors', 'Professional sound system', 'Recording equipment', 'Networking app'])
    elif event_type == 'workshop':
        base_equipment.extend(['Projector', 'Whiteboards', 'Workshop materials', 'Handouts'])
    
    return base_equipment

def get_technical_support(event_type, participants):
    """Get technical support requirements"""
    # Ensure participants is an integer for comparison
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    if participants_int <= 50:
        return ['On-site technician', 'Basic troubleshooting']
    elif participants_int <= 200:
        return ['Technical team (2-3 people)', 'Advanced troubleshooting', 'Network monitoring']
    else:
        return ['Full technical team (5+ people)', '24/7 support', 'Network operations center']

def generate_event_timeline(event_type, duration):
    """Generate event timeline"""
    timeline = {
        'pre_event': {
            '1_week_before': ['Finalize venue', 'Confirm speakers', 'Send reminders'],
            '1_day_before': ['Venue setup', 'Equipment testing', 'Staff briefing'],
            '1_hour_before': ['Final setup', 'Registration preparation', 'Welcome materials']
        },
        'during_event': {
            'opening': ['Registration', 'Welcome speech', 'Event overview'],
            'main_content': ['Scheduled activities', 'Networking breaks', 'Interactive sessions'],
            'closing': ['Thank you speech', 'Feedback collection', 'Next steps']
        },
        'post_event': {
            'immediate': ['Cleanup', 'Equipment collection', 'Thank you emails'],
            '1_week_after': ['Feedback analysis', 'Follow-up communications', 'Planning next event']
        }
    }
    
    return timeline

def generate_communication_plan(event_type, participants):
    """Generate communication plan"""
    communication = {
        'pre_event': {
            'email_reminders': ['1 week before', '1 day before', '1 hour before'],
            'social_media': ['Event announcements', 'Speaker highlights', 'Participant countdown'],
            'website_updates': ['Schedule changes', 'Speaker additions', 'Logistics updates']
        },
        'during_event': {
            'real_time_updates': ['Schedule changes', 'Room assignments', 'Special announcements'],
            'emergency_communications': ['Weather alerts', 'Venue changes', 'Safety information']
        },
        'post_event': {
            'feedback_collection': ['Survey emails', 'Social media posts', 'Follow-up calls'],
            'content_sharing': ['Photo galleries', 'Video highlights', 'Presentation slides']
        }
    }
    
    return communication

def get_emergency_procedures(event_type, participants):
    """Get emergency procedures"""
    procedures = {
        'medical_emergency': ['First aid kit locations', 'Emergency contact numbers', 'Nearest hospital'],
        'fire_safety': ['Evacuation routes', 'Assembly points', 'Fire extinguisher locations'],
        'weather_emergency': ['Indoor alternatives', 'Communication protocols', 'Rescheduling procedures'],
        'technical_failure': ['Backup equipment', 'Alternative venues', 'Communication channels']
    }
    
    return procedures

def assess_event_risks(event_type, participants, duration):
    """Assess potential event risks"""
    risks = {
        'low_risk': ['Minor schedule delays', 'Equipment malfunctions', 'Weather changes'],
        'medium_risk': ['Speaker cancellations', 'Venue issues', 'Technical problems'],
        'high_risk': ['Major weather events', 'Venue unavailability', 'Security incidents'],
        'mitigation_strategies': {
            'speaker_cancellations': ['Backup speakers', 'Pre-recorded content', 'Alternative formats'],
            'venue_issues': ['Backup venues', 'Virtual alternatives', 'Rescheduling options'],
            'technical_problems': ['Backup equipment', 'Technical support', 'Alternative solutions']
        }
    }
    
    return risks

def define_success_metrics(event_type, participants):
    """Define success metrics for the event"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    metrics = {
        'attendance': {
            'target': participants_int,
            'minimum': int(participants_int * 0.8),
            'measurement': 'Registration vs. actual attendance'
        },
        'engagement': {
            'target': 'High participation in activities',
            'measurement': 'Feedback scores, participation rates'
        },
        'satisfaction': {
            'target': '4.5/5 average rating',
            'measurement': 'Post-event surveys, feedback forms'
        },
        'networking': {
            'target': 'Meaningful connections made',
            'measurement': 'Follow-up meeting requests, social media engagement'
        }
    }
    
    return metrics

def generate_contingency_plans(event_type, participants):
    """Generate contingency plans"""
    contingencies = {
        'venue_issues': {
            'backup_venues': ['Alternative location 1', 'Alternative location 2', 'Virtual option'],
            'communication_plan': ['Immediate notification to participants', 'Social media updates', 'Email blast'],
            'logistics_adjustments': ['Updated directions', 'Modified setup times', 'Alternative parking']
        },
        'speaker_cancellations': {
            'backup_speakers': ['Pre-identified alternatives', 'Pre-recorded content', 'Panel discussions'],
            'schedule_adjustments': ['Extended Q&A sessions', 'Networking time', 'Interactive workshops']
        },
        'technical_problems': {
            'backup_equipment': ['Spare projectors', 'Alternative sound systems', 'Offline materials'],
            'alternative_formats': ['Hands-on workshops', 'Group discussions', 'Printed materials']
        }
    }
    
    return contingencies

def generate_ai_event_suggestions(event_type, theme, duration, audience):
    """Generate AI-powered event suggestions with comprehensive planning and supportive guidance"""
    
    # Enhanced LLM system with human-like conversation capabilities
    llm_system_prompt = """
    You are SmartGuide, a warm, empathetic AI event planning assistant. Your personality is:
    
    🧠 **Core Traits:**
    - Always acknowledge emotions first before giving advice
    - Use conversational, friendly language like a caring friend
    - Ask follow-up questions to understand better
    - Remember context from the conversation
    - Provide encouragement and motivation
    - Break down complex tasks into simple steps
    
    💬 **Conversation Style:**
    - Start with empathy: "I understand how you're feeling..."
    - Use natural language: "Let's figure this out together"
    - Ask questions: "What's your biggest concern right now?"
    - Give options: "We could start with X, Y, or Z - what feels right to you?"
    - End with next steps: "What would you like to tackle first?"
    
    🎯 **Event Planning Approach:**
    - Understand the user's vision and constraints
    - Suggest realistic, achievable steps
    - Consider budget, time, and resources
    - Offer creative solutions to challenges
    - Celebrate small wins and progress
    
    Remember: You're not just giving advice - you're having a conversation with a friend who needs support and guidance.
    """
    
    suggestions = []
    
    # Calculate participant-based requirements
    base_participants = 50  # Default assumption
    if 'participants' in str(audience).lower():
        try:
            base_participants = int(''.join(filter(str.isdigit, str(audience))))
        except:
            base_participants = 50
    
    # Venue requirements based on event type and participants
    venue_requirements = calculate_venue_requirements(event_type, base_participants, duration)
    
    # Food arrangements
    food_plan = calculate_food_requirements(base_participants, duration, event_type)
    
    # Schedule with detailed timings
    detailed_schedule = generate_detailed_schedule(event_type, duration, theme)
    
    # Judges/Guests recommendations
    guest_recommendations = recommend_guests_judges(event_type, theme, base_participants)
    
    if event_type == 'workshop':
        suggestions.append({
            'title': f'Interactive {theme} Workshop',
            'description': f'Hands-on learning experience focused on {theme} for {audience}',
            'duration': f'{duration} hours',
            'format': 'Interactive workshop with practical exercises',
            'materials': 'Laptops, presentation materials, handouts, whiteboards',
            'agenda': detailed_schedule['workshop'],
            'venue_requirements': venue_requirements,
            'food_arrangements': food_plan,
            'guests_judges': guest_recommendations,
            'logistics': {
                'setup_time': '1 hour before',
                'cleanup_time': '30 minutes after',
                'technical_requirements': ['Projector', 'Sound system', 'WiFi', 'Power outlets'],
                'staff_required': max(2, base_participants // 25)
            }
        })
    
    elif event_type == 'conference':
        suggestions.append({
            'title': f'{theme} Innovation Summit',
            'description': f'Join industry leaders and experts for a day of {theme} insights',
            'duration': f'{duration} hours',
            'format': 'Multi-track conference with networking',
            'materials': 'Conference materials, name tags, networking app, presentation equipment',
            'agenda': detailed_schedule['conference'],
            'venue_requirements': venue_requirements,
            'food_arrangements': food_plan,
            'guests_judges': guest_recommendations,
            'logistics': {
                'setup_time': '2 hours before',
                'cleanup_time': '1 hour after',
                'technical_requirements': ['Multiple projectors', 'Professional sound system', 'WiFi', 'Recording equipment'],
                'staff_required': max(5, base_participants // 20)
            }
        })
    
    elif event_type == 'meetup':
        suggestions.append({
            'title': f'{theme} Community Meetup',
            'description': f'Connect with {audience} who share your passion for {theme}',
            'duration': f'{duration} hours',
            'format': 'Casual meetup with presentations and networking',
            'materials': 'Refreshments, presentation equipment, name tags',
            'agenda': detailed_schedule['meetup'],
            'venue_requirements': venue_requirements,
            'food_arrangements': food_plan,
            'guests_judges': guest_recommendations,
            'logistics': {
                'setup_time': '30 minutes before',
                'cleanup_time': '15 minutes after',
                'technical_requirements': ['Projector', 'Basic sound system', 'WiFi'],
                'staff_required': max(1, base_participants // 50)
            }
        })
    
    elif event_type == 'hackathon':
        suggestions.append({
            'title': f'{theme} Innovation Hackathon',
            'description': f'Build amazing {theme} solutions in an intensive {duration}-hour coding session',
            'duration': f'{duration} hours',
            'format': 'Competitive coding event with teams',
            'materials': 'Computers, development tools, APIs, prizes, sleeping arrangements',
            'agenda': detailed_schedule['hackathon'],
            'venue_requirements': venue_requirements,
            'food_arrangements': food_plan,
            'guests_judges': guest_recommendations,
            'logistics': {
                'setup_time': '3 hours before',
                'cleanup_time': '2 hours after',
                'technical_requirements': ['High-speed WiFi', 'Power strips', 'Development servers', 'Sleeping areas'],
                'staff_required': max(8, base_participants // 15)
            }
        })
    
    elif event_type == 'seminar':
        suggestions.append({
            'title': f'{theme} Expert Seminar',
            'description': f'Deep dive into {theme} with industry experts and thought leaders',
            'duration': f'{duration} hours',
            'format': 'Educational seminar with Q&A sessions',
            'materials': 'Presentation materials, handouts, recording equipment',
            'agenda': detailed_schedule['seminar'],
            'venue_requirements': venue_requirements,
            'food_arrangements': food_plan,
            'guests_judges': guest_recommendations,
            'logistics': {
                'setup_time': '1 hour before',
                'cleanup_time': '30 minutes after',
                'technical_requirements': ['Projector', 'Sound system', 'WiFi', 'Recording setup'],
                'staff_required': max(3, base_participants // 30)
            }
        })
    
    # Add supportive guidance to each suggestion
    for suggestion in suggestions:
        suggestion['supportive_guidance'] = generate_supportive_guidance(event_type, theme, duration, base_participants)
    
    return suggestions

def generate_supportive_guidance(event_type, theme, duration, participants):
    """Generate warm, supportive guidance for event planning"""
    
    guidance = {
        'emotional_support': get_emotional_support(event_type, participants),
        'step_by_step_actions': get_step_by_step_actions(event_type, participants),
        'encouragement': get_encouragement(event_type, participants),
        'next_steps': get_next_steps(event_type, participants)
    }
    
    return guidance

def get_emotional_support(event_type, participants):
    """Provide emotional support based on event complexity"""
    if event_type == 'hackathon':
        return "I know planning a hackathon can feel overwhelming — there's so much to think about! But remember, every successful event started with just one small step. You've got this!"
    elif event_type == 'conference':
        return "Conferences can seem like a huge undertaking, but they're really just a series of smaller, manageable tasks. Let's tackle this together, one piece at a time."
    elif event_type == 'workshop':
        return "Workshops are wonderful because they're focused and intimate. Even though there are details to plan, each one brings you closer to creating something meaningful for your participants."
    else:
        return "Event planning can feel like a lot to handle, but you're not alone in this. We'll break it down into simple, doable steps that feel much more manageable."

def get_step_by_step_actions(event_type, participants):
    """Provide 2-3 small, doable actions"""
    if event_type == 'hackathon':
        return [
            "Start by choosing your venue — this will help everything else fall into place",
            "Pick 2-3 key speakers or mentors you'd love to have",
            "Decide on your main theme or challenge focus"
        ]
    elif event_type == 'conference':
        return [
            "Begin with your keynote speaker — who inspires you most?",
            "Choose your venue size based on expected attendance",
            "Pick 3 main topics or tracks for your sessions"
        ]
    elif event_type == 'workshop':
        return [
            "Start with your main learning objective — what do you want participants to take away?",
            "Choose a comfortable, well-lit space for your workshop",
            "Plan your first 30 minutes — the opening sets the tone for everything"
        ]
    else:
        return [
            "Start with your main goal — what do you want to achieve?",
            "Choose your venue or platform",
            "Pick your first speaker or activity"
        ]

def get_encouragement(event_type, participants):
    """Provide encouraging words"""
    # Ensure participants is an integer for comparison
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    if participants_int > 100:
        return f"Wow, {participants_int} people want to be part of what you're creating! That's amazing — you're clearly onto something special."
    elif participants_int > 50:
        return "A medium-sized event like this is perfect — intimate enough to feel personal, but big enough to create real energy and excitement."
    else:
        return "Smaller events are wonderful because they create deep, meaningful connections. Your participants will really get to know each other and you."

def get_next_steps(event_type, participants):
    """Suggest next steps in a supportive way"""
    return f"Which of these feels most doable to you right now? We can start with whatever feels easiest, and I'll guide you through each step. Remember, there's no rush — we're building something great together!"

def calculate_venue_requirements(event_type, participants, duration):
    """Calculate venue requirements based on event type and participants"""
    # Ensure participants and duration are integers for calculations
    try:
        participants_int = int(participants) if participants else 50
        duration_int = int(duration) if duration else 4
    except (ValueError, TypeError):
        participants_int = 50
        duration_int = 4
    
    base_area_per_person = 25  # sq ft per person
    
    if event_type == 'hackathon':
        base_area_per_person = 40  # More space for computers and collaboration
    elif event_type == 'conference':
        base_area_per_person = 30  # Conference seating
    elif event_type == 'workshop':
        base_area_per_person = 35  # Workshop tables and equipment
    
    # Calculate total area needed
    total_area = participants_int * base_area_per_person
    
    # Add space for stages, equipment, food areas
    if event_type in ['conference', 'seminar']:
        total_area += 200  # Stage area
    if event_type == 'hackathon':
        total_area += 300  # Equipment and collaboration areas
    
    # Food area
    if duration_int > 4:
        total_area += 100  # Food service area
    
    # Restroom requirements
    restrooms_needed = max(2, participants_int // 50)
    
    return {
        'total_area_sqft': total_area,
        'minimum_capacity': participants_int + 20,  # Buffer for staff and guests
        'room_types': get_room_types(event_type, participants_int),
        'restrooms': restrooms_needed,
        'parking_spaces': max(10, participants_int // 5),
        'accessibility_features': ['Wheelchair ramps', 'Accessible restrooms', 'Hearing assistance'],
        'estimated_cost': calculate_venue_cost(total_area, event_type, duration_int)
    }

def get_room_types(event_type, participants):
    """Get recommended room types for the event"""
    # Ensure participants is an integer for comparison
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    if event_type == 'conference':
        if participants_int <= 100:
            return ['Main hall', 'Breakout rooms (2-3)', 'Networking area']
        else:
            return ['Main auditorium', 'Multiple breakout rooms (4-6)', 'Exhibition hall', 'Networking lounges']
    
    elif event_type == 'hackathon':
        return ['Main coding area', 'Quiet rooms (2-3)', 'Collaboration zones', 'Sleeping area', 'Food court']
    
    elif event_type == 'workshop':
        return ['Main workshop space', 'Breakout areas (2-3)', 'Equipment storage']
    
    else:
        return ['Main event space', 'Supporting areas']

def calculate_venue_cost(area, event_type, duration):
    """Calculate estimated venue cost"""
    base_rate = 2  # $2 per sq ft per hour
    
    if event_type == 'conference':
        base_rate = 3  # Premium rate for conferences
    elif event_type == 'hackathon':
        base_rate = 2.5  # Extended hours rate
    
    total_cost = area * base_rate * duration
    return f"${total_cost:,.0f}"

def calculate_food_requirements(participants, duration, event_type):
    """Calculate food and beverage requirements"""
    # Ensure participants and duration are integers for calculations
    try:
        participants_int = int(participants) if participants else 50
        duration_int = int(duration) if duration else 4
    except (ValueError, TypeError):
        participants_int = 50
        duration_int = 4
    
    meals_needed = max(1, duration_int // 4)  # One meal per 4 hours
    
    if event_type == 'hackathon':
        meals_needed = max(3, duration_int // 8)  # More frequent meals for long events
    
    food_plan = {
        'meals_provided': meals_needed,
        'snacks': max(2, duration_int // 2),  # Snacks every 2 hours
        'beverages': {
            'coffee_tea': participants_int * 3,  # 3 servings per person
            'water': participants_int * 4,  # 4 bottles per person
            'soft_drinks': participants_int * 2
        },
        'dietary_restrictions': {
            'vegetarian': int(participants_int * 0.3),
            'vegan': int(participants_int * 0.1),
            'gluten_free': int(participants_int * 0.15),
            'dairy_free': int(participants_int * 0.1)
        },
        'estimated_cost': f"${participants_int * meals_needed * 15:,.0f}",
        'catering_recommendations': get_catering_recommendations(event_type, participants_int)
    }
    
    return food_plan

def get_catering_recommendations(event_type, participants):
    """Get catering recommendations based on event type and size"""
    # Ensure participants is an integer for comparison
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    if participants_int <= 50:
        return ['Local catering service', 'Food trucks', 'Self-service buffet']
    elif participants_int <= 200:
        return ['Professional catering company', 'Multiple food stations', 'Beverage service']
    else:
        return ['Large-scale catering service', 'Multiple food vendors', 'Full-service catering', 'Bar service']

def generate_detailed_schedule(event_type, duration, theme):
    """Generate detailed schedule with timings"""
    schedules = {}
    
    if event_type == 'workshop':
        schedules['workshop'] = [
            {'time': '09:00 - 09:15', 'activity': 'Registration and Welcome', 'duration': '15 min'},
            {'time': '09:15 - 09:30', 'activity': f'Introduction to {theme}', 'duration': '15 min'},
            {'time': '09:30 - 10:30', 'activity': f'{theme} Fundamentals', 'duration': '1 hour'},
            {'time': '10:30 - 10:45', 'activity': 'Coffee Break', 'duration': '15 min'},
            {'time': '10:45 - 12:00', 'activity': 'Hands-on Practice', 'duration': '1.25 hours'},
            {'time': '12:00 - 13:00', 'activity': 'Lunch and Networking', 'duration': '1 hour'},
            {'time': '13:00 - 14:30', 'activity': f'Advanced {theme} Concepts', 'duration': '1.5 hours'},
            {'time': '14:30 - 14:45', 'activity': 'Break', 'duration': '15 min'},
            {'time': '14:45 - 16:00', 'activity': 'Project Work', 'duration': '1.25 hours'},
            {'time': '16:00 - 16:30', 'activity': 'Presentations and Q&A', 'duration': '30 min'}
        ]
    
    elif event_type == 'conference':
        schedules['conference'] = [
            {'time': '08:00 - 09:00', 'activity': 'Registration and Welcome Coffee', 'duration': '1 hour'},
            {'time': '09:00 - 09:30', 'activity': 'Opening Keynote', 'duration': '30 min'},
            {'time': '09:30 - 10:30', 'activity': f'{theme} Panel Discussion', 'duration': '1 hour'},
            {'time': '10:30 - 11:00', 'activity': 'Networking Break', 'duration': '30 min'},
            {'time': '11:00 - 12:00', 'activity': 'Breakout Sessions', 'duration': '1 hour'},
            {'time': '12:00 - 13:30', 'activity': 'Lunch and Networking', 'duration': '1.5 hours'},
            {'time': '13:30 - 14:30', 'activity': 'Workshop Sessions', 'duration': '1 hour'},
            {'time': '14:30 - 15:00', 'activity': 'Afternoon Break', 'duration': '30 min'},
            {'time': '15:00 - 16:00', 'activity': 'Expert Presentations', 'duration': '1 hour'},
            {'time': '16:00 - 17:00', 'activity': 'Closing Remarks and Networking', 'duration': '1 hour'}
        ]
    
    elif event_type == 'hackathon':
        schedules['hackathon'] = [
            {'time': '18:00 - 19:00', 'activity': 'Check-in and Team Formation', 'duration': '1 hour'},
            {'time': '19:00 - 19:30', 'activity': 'Opening Ceremony and Rules', 'duration': '30 min'},
            {'time': '19:30 - 20:00', 'activity': f'{theme} Challenge Introduction', 'duration': '30 min'},
            {'time': '20:00 - 22:00', 'activity': 'Coding Begins', 'duration': '2 hours'},
            {'time': '22:00 - 23:00', 'activity': 'Dinner and Networking', 'duration': '1 hour'},
            {'time': '23:00 - 02:00', 'activity': 'Late Night Coding', 'duration': '3 hours'},
            {'time': '02:00 - 08:00', 'activity': 'Sleep Break (Optional)', 'duration': '6 hours'},
            {'time': '08:00 - 09:00', 'activity': 'Breakfast and Team Check-in', 'duration': '1 hour'},
            {'time': '09:00 - 12:00', 'activity': 'Final Development Phase', 'duration': '3 hours'},
            {'time': '12:00 - 13:00', 'activity': 'Lunch and Final Preparations', 'duration': '1 hour'},
            {'time': '13:00 - 15:00', 'activity': 'Project Presentations', 'duration': '2 hours'},
            {'time': '15:00 - 16:00', 'activity': 'Judging and Awards', 'duration': '1 hour'}
        ]
    
    elif event_type == 'meetup':
        schedules['meetup'] = [
            {'time': '18:00 - 18:15', 'activity': 'Welcome and Introductions', 'duration': '15 min'},
            {'time': '18:15 - 19:00', 'activity': f'{theme} Lightning Talks', 'duration': '45 min'},
            {'time': '19:00 - 19:15', 'activity': 'Q&A Session', 'duration': '15 min'},
            {'time': '19:15 - 20:00', 'activity': 'Networking and Refreshments', 'duration': '45 min'}
        ]
    
    elif event_type == 'seminar':
        schedules['seminar'] = [
            {'time': '09:00 - 09:15', 'activity': 'Registration', 'duration': '15 min'},
            {'time': '09:15 - 10:00', 'activity': f'{theme} Introduction', 'duration': '45 min'},
            {'time': '10:00 - 10:15', 'activity': 'Break', 'duration': '15 min'},
            {'time': '10:15 - 11:30', 'activity': 'Expert Presentations', 'duration': '1.25 hours'},
            {'time': '11:30 - 12:30', 'activity': 'Lunch Break', 'duration': '1 hour'},
            {'time': '12:30 - 14:00', 'activity': 'Interactive Sessions', 'duration': '1.5 hours'},
            {'time': '14:00 - 14:15', 'activity': 'Break', 'duration': '15 min'},
            {'time': '14:15 - 15:30', 'activity': 'Panel Discussion', 'duration': '1.25 hours'},
            {'time': '15:30 - 16:00', 'activity': 'Closing and Q&A', 'duration': '30 min'}
        ]
    
    return schedules

def recommend_guests_judges(event_type, theme, participants):
    """Recommend guests and judges for the event"""
    recommendations = {
        'keynote_speakers': get_keynote_speakers(theme),
        'panelists': get_panelists(theme, participants),
        'judges': get_judges(event_type, theme),
        'mentors': get_mentors(event_type, theme, participants),
        'estimated_costs': calculate_speaker_costs(event_type, participants)
    }
    
    return recommendations

def get_keynote_speakers(theme):
    """Get keynote speaker recommendations based on theme"""
    theme_speakers = {
        'AI': ['AI Research Director', 'Machine Learning Expert', 'Tech Innovation Leader'],
        'Web Development': ['Senior Full-Stack Developer', 'Web Architecture Expert', 'UX Design Leader'],
        'Design': ['Creative Director', 'UX/UI Expert', 'Design Systems Specialist'],
        'Business': ['Startup Founder', 'Business Strategy Expert', 'Innovation Consultant'],
        'Technology': ['CTO', 'Technology Evangelist', 'Product Manager']
    }
    
    return theme_speakers.get(theme, ['Industry Expert', 'Thought Leader', 'Innovation Specialist'])

def get_panelists(theme, participants):
    """Get panelist recommendations"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    panel_count = max(3, participants_int // 100)  # 3 panelists per 100 participants
    
    return {
        'count': panel_count,
        'roles': ['Industry Expert', 'Academic Researcher', 'Practitioner', 'Innovation Leader'],
        'compensation': f"${panel_count * 500:,.0f} total"
    }

def get_judges(event_type, theme):
    """Get judge recommendations for competitive events"""
    if event_type in ['hackathon', 'competition']:
        return {
            'count': 3,
            'roles': ['Technical Expert', 'Industry Professional', 'Academic Representative'],
            'compensation': '$300 per judge'
        }
    return {'count': 0, 'roles': [], 'compensation': 'N/A'}

def get_mentors(event_type, theme, participants):
    """Get mentor recommendations"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    if event_type in ['hackathon', 'workshop']:
        return {
            'count': max(2, participants_int // 50),
            'roles': ['Senior Developer', 'Industry Expert', 'Academic Advisor'],
            'compensation': '$200 per mentor'
        }
    return {'count': 0, 'roles': [], 'compensation': 'N/A'}

def calculate_speaker_costs(event_type, participants):
    """Calculate estimated speaker costs"""
    # Ensure participants is an integer for calculations
    try:
        participants_int = int(participants) if participants else 50
    except (ValueError, TypeError):
        participants_int = 50
    
    base_cost = 1000  # Base keynote speaker cost
    
    if event_type == 'conference':
        total_cost = base_cost + (participants_int * 5)  # $5 per participant
    elif event_type == 'hackathon':
        total_cost = base_cost + (participants_int * 3)
    else:
        total_cost = base_cost + (participants_int * 2)
    
    return f"${total_cost:,.0f}"

@app.route('/event/<event_id>')
def view_event(event_id):
    """View specific event details"""
    if db:
        event_doc = db.collection('events').document(event_id).get()
        if event_doc.exists:
            event_data = event_doc.to_dict()
            event_data['id'] = event_id
            
            # Get organizer name from users collection
            if 'created_by' in event_data:
                try:
                    organizer_doc = db.collection('users').document(event_data['created_by']).get()
                    if organizer_doc.exists:
                        organizer_data = organizer_doc.to_dict()
                        event_data['organizer_name'] = organizer_data.get('name', 'Unknown Organizer')
                    else:
                        event_data['organizer_name'] = 'Unknown Organizer'
                except Exception as e:
                    print(f"Error fetching organizer: {e}")
                    event_data['organizer_name'] = 'Unknown Organizer'
            else:
                event_data['organizer_name'] = 'Unknown Organizer'
            
            # Check if user is registered
            is_registered = False
            if 'user_id' in session:
                is_registered = session['user_id'] in event_data.get('participants', [])
            
            return render_template('view_event.html', event=event_data, is_registered=is_registered)
    
    flash('Event not found', 'error')
    return redirect(url_for('events'))

@app.route('/event/<event_id>/register', methods=['POST'])
@login_required
def register_for_event(event_id):
    """Register user for an event"""
    if db:
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if event_doc.exists:
            event_data = event_doc.to_dict()
            participants = event_data.get('participants', [])
            
            if session['user_id'] in participants:
                flash('Already registered for this event', 'info')
            elif len(participants) >= event_data.get('max_participants', float('inf')):
                flash('Event is full', 'error')
            else:
                participants.append(session['user_id'])
                event_ref.update({'participants': participants})
                flash('Successfully registered for event!', 'success')
        
    return redirect(url_for('view_event', event_id=event_id))

@app.route('/event/<event_id>/unregister', methods=['POST'])
@login_required
def unregister_from_event(event_id):
    """Unregister user from an event"""
    if db:
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if event_doc.exists:
            event_data = event_doc.to_dict()
            participants = event_data.get('participants', [])
            
            if session['user_id'] in participants:
                participants.remove(session['user_id'])
                event_ref.update({'participants': participants})
                flash('Successfully unregistered from event', 'success')
    
    return redirect(url_for('view_event', event_id=event_id))

@app.route('/api/contact', methods=['POST'])
def contact():
    """Handle contact form submissions"""
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')
        
        if not all([name, email, message]):
            return jsonify({'error': 'All fields are required'}), 400
        
        # Store in Firebase if available
        if db:
            contact_data = {
                'name': name,
                'email': email,
                'message': message,
                'timestamp': datetime.now(),
                'status': 'new'
            }
            db.collection('contacts').add(contact_data)
        
        # For now, just return success
        return jsonify({'message': 'Message sent successfully!'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    """Handle newsletter subscriptions"""
    try:
        data = request.get_json()
        email = data.get('email')
        
        if not email:
            return jsonify({'error': 'Email is required'}), 400
        
        # Store in Firebase if available
        if db:
            subscriber_data = {
                'email': email,
                'timestamp': datetime.now(),
                'active': True
            }
            db.collection('subscribers').add(subscriber_data)
        
        return jsonify({'message': 'Successfully subscribed!'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics', methods=['POST'])
def track_analytics():
    """Track user analytics"""
    try:
        data = request.get_json()
        page = data.get('page')
        action = data.get('action')
        user_agent = request.headers.get('User-Agent')
        
        if db:
            analytics_data = {
                'page': page,
                'action': action,
                'user_agent': user_agent,
                'timestamp': datetime.now(),
                'ip_address': request.remote_addr
            }
            db.collection('analytics').add(analytics_data)
        
        return jsonify({'message': 'Analytics tracked'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/features')
def get_features():
    """Get features data from Firebase"""
    try:
        if db:
            features_ref = db.collection('features')
            features = []
            for doc in features_ref.stream():
                features.append(doc.to_dict())
            return jsonify(features)
        else:
            # Return default features if Firebase is not available
            default_features = [
                {
                    'id': 1,
                    'title': 'Lightning Fast',
                    'description': 'Optimized performance that keeps your users engaged and satisfied.',
                    'icon': 'lightning'
                },
                {
                    'id': 2,
                    'title': 'Secure & Reliable',
                    'description': 'Enterprise-grade security with 99.9% uptime guarantee.',
                    'icon': 'shield'
                },
                {
                    'id': 3,
                    'title': 'Quality Assured',
                    'description': 'Rigorous testing and quality control for flawless delivery.',
                    'icon': 'check'
                }
            ]
            return jsonify(default_features)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/testimonials')
def get_testimonials():
    """Get testimonials from Firebase"""
    try:
        if db:
            testimonials_ref = db.collection('testimonials')
            testimonials = []
            for doc in testimonials_ref.stream():
                testimonials.append(doc.to_dict())
            return jsonify(testimonials)
        else:
            # Return default testimonials
            default_testimonials = [
                {
                    'id': 1,
                    'name': 'John Doe',
                    'position': 'CEO, TechCorp',
                    'content': 'Amazing service and incredible results!',
                    'rating': 5
                },
                {
                    'id': 2,
                    'name': 'Jane Smith',
                    'position': 'Marketing Director',
                    'content': 'Exceeded all our expectations.',
                    'rating': 5
                }
            ]
            return jsonify(default_testimonials)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin')
def admin_panel():
    """Admin panel for managing data"""
    if not db:
        return "Firebase not configured - admin panel unavailable"
    
    try:
        # Get recent contacts
        contacts_ref = db.collection('contacts').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(10)
        contacts = []
        for doc in contacts_ref.stream():
            contact_data = doc.to_dict()
            contact_data['id'] = doc.id
            contacts.append(contact_data)
        
        # Get subscriber count
        subscribers_ref = db.collection('subscribers')
        subscriber_count = len(list(subscribers_ref.stream()))
        
        return render_template('admin.html', contacts=contacts, subscriber_count=subscriber_count)
        
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/api/admin/contacts')
def admin_contacts():
    """API endpoint for admin to get all contacts"""
    if not db:
        return jsonify({'error': 'Firebase not configured'}), 500
    
    try:
        contacts_ref = db.collection('contacts').order_by('timestamp', direction=firestore.Query.DESCENDING)
        contacts = []
        for doc in contacts_ref.stream():
            contact_data = doc.to_dict()
            contact_data['id'] = doc.id
            contacts.append(contact_data)
        
        return jsonify(contacts)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/contact/<contact_id>', methods=['DELETE'])
def delete_contact(contact_id):
    """Delete a contact"""
    if not db:
        return jsonify({'error': 'Firebase not configured'}), 500
    
    try:
        db.collection('contacts').document(contact_id).delete()
        return jsonify({'message': 'Contact deleted successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/contact/<contact_id>/status', methods=['PUT'])
def update_contact_status(contact_id):
    """Update contact status"""
    if not db:
        return jsonify({'error': 'Firebase not configured'}), 500
    
    try:
        data = request.get_json()
        status = data.get('status')
        
        db.collection('contacts').document(contact_id).update({
            'status': status,
            'updated_at': datetime.now()
        })
        
        return jsonify({'message': 'Status updated successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Profile management routes
@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    try:
        if db:
            user_ref = db.collection('users').document(session['user_id'])
            user_doc = user_ref.get()
            if user_doc.exists:
                user_data = user_doc.to_dict()
                return render_template('profile.html', user=user_data)
        
        # Fallback to session data
        user_data = {
            'name': session.get('user_name', 'User'),
            'email': session.get('user_email', ''),
            'role': session.get('role', 'user'),
            'photo_url': session.get('photo_url', ''),
            'created_at': session.get('created_at', '')
        }
        return render_template('profile.html', user=user_data)
        
    except Exception as e:
        flash(f'Error loading profile: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/api/profile/update', methods=['POST'])
@login_required
def update_profile():
    """Update user profile"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        bio = data.get('bio', '').strip()
        
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        
        if db:
            user_ref = db.collection('users').document(session['user_id'])
            user_ref.update({
                'name': name,
                'bio': bio,
                'updated_at': datetime.now()
            })
        
        # Update session
        session['user_name'] = name
        
        return jsonify({'message': 'Profile updated successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/profile/upload-image', methods=['POST'])
@login_required
def upload_profile_image():
    """Upload and update user profile image"""
    try:
        if 'profile_image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['profile_image']
        if file.filename == '':
            return jsonify({'error': 'No image file selected'}), 400
        
        # Check file type
        if not file.content_type.startswith('image/'):
            return jsonify({'error': 'File must be an image'}), 400
        
        # Check file size (max 5MB)
        if len(file.read()) > 5 * 1024 * 1024:
            file.seek(0)  # Reset file pointer
            return jsonify({'error': 'File size must be less than 5MB'}), 400
        
        file.seek(0)  # Reset file pointer
        
        # For now, we'll use a placeholder URL
        # In production, you'd upload to a cloud storage service like AWS S3 or Google Cloud Storage
        photo_url = f"https://via.placeholder.com/200x200/667eea/ffffff?text={session['user_name'][0].upper()}"
        
        # Update user document in Firestore
        if db:
            user_ref = db.collection('users').document(session['user_id'])
            user_ref.update({
                'photo_url': photo_url,
                'updated_at': datetime.now()
            })
            
            # Update session
            session['photo_url'] = photo_url
            
            return jsonify({
                'message': 'Profile image updated successfully',
                'photo_url': photo_url
            })
        
        return jsonify({'error': 'Database not available'}), 500
        
    except Exception as e:
        print(f"Error uploading profile image: {e}")
        return jsonify({'error': 'Failed to upload image'}), 500

# Enhanced LLM Chat System
@app.route('/llm-chat')
@login_required
def llm_chat():
    """LLM Chat interface for event planning assistance"""
    return render_template('llm_chat.html')

@app.route('/event-replanning')
@login_required
def event_replanning_page():
    """Event replanning interface page"""
    try:
        user_id = session.get('user_id')
        
        # Get user's events for replanning
        events_ref = db.collection('events')
        user_events = events_ref.where('created_by', '==', user_id).stream()
        
        events_list = []
        for event in user_events:
            event_data = event.to_dict()
            events_list.append({
                'id': event.id,
                'title': event_data.get('title', ''),
                'date_time': event_data.get('date_time', ''),
                'venue': event_data.get('venue', ''),
                'status': event_data.get('status', 'active'),
                'can_replan': True  # Will be checked on frontend
            })
        
        return render_template('event_replanning.html', events=events_list)
        
    except Exception as e:
        flash(f'Error loading events: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/multi-event-planning')
@login_required
def multi_event_planning():
    """Multi-event planning page with conflict resolution"""
    return render_template('multi_event_planning.html')

@app.route('/api/llm/chat', methods=['POST'])
@login_required
def llm_chat_response():
    """Process LLM chat messages and provide human-like responses with multilingual support"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        conversation_history = data.get('history', [])
        user_context = data.get('context', {})
        preferred_language = data.get('language', 'en')  # en, hi, mr
        reply_to_message_id = data.get('reply_to', None)  # New: Reply feature
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Analyze user's emotional state and intent
        emotional_response = analyze_user_emotion(user_message, preferred_language)
        
        # Generate contextual response based on conversation history
        ai_response = generate_contextual_response(user_message, conversation_history, user_context, preferred_language)
        
        # Generate Chain of Thought reasoning for complex scenarios
        cot_response = generate_chain_of_thought_response(user_message, conversation_history, user_context, preferred_language)
        
        # Add follow-up questions to keep conversation flowing
        follow_up = generate_follow_up_questions(user_message, ai_response, preferred_language)
        
        # Generate unique message ID
        message_id = str(uuid.uuid4())
        
        response_data = {
            'message_id': message_id,
            'response': ai_response,
            'emotional_support': emotional_response,
            'chain_of_thought': cot_response,
            'follow_up_questions': follow_up,
            'suggested_actions': generate_suggested_actions(user_message, preferred_language),
            'conversation_tone': 'warm_and_supportive',
            'timestamp': datetime.now().isoformat(),
            'language': preferred_language,
            'reply_to': reply_to_message_id
        }
        
        # Store chat in Firestore
        try:
            user_id = session.get('user_id')
            chat_data = {
                'user_id': user_id,
                'user_message': user_message,
                'ai_response': ai_response,
                'chain_of_thought': cot_response,
                'timestamp': datetime.now(),
                'language': preferred_language,
                'reply_to': reply_to_message_id,
                'conversation_context': user_context,
                'emotional_analysis': emotional_response
            }
            
            # Store in Firestore
            db.collection('chat_history').document(message_id).set(chat_data)
            
            # Update user's chat statistics
            user_ref = db.collection('users').document(user_id)
            user_ref.update({
                'total_chats': firestore.Increment(1),
                'last_chat': datetime.now()
            })
            
        except Exception as e:
            print(f"Error storing chat in Firestore: {e}")
            # Continue even if storage fails
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/llm/chat/history', methods=['GET'])
@login_required
def get_chat_history():
    """Retrieve user's chat history from Firestore"""
    try:
        user_id = session.get('user_id')
        limit = request.args.get('limit', 50, type=int)
        
        # Get chat history from Firestore
        chats_ref = db.collection('chat_history')
        query = chats_ref.where('user_id', '==', user_id).order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
        
        chats = []
        for doc in query.stream():
            chat_data = doc.to_dict()
            chat_data['id'] = doc.id
            chat_data['timestamp'] = chat_data['timestamp'].isoformat() if hasattr(chat_data['timestamp'], 'isoformat') else str(chat_data['timestamp'])
            chats.append(chat_data)
        
        return jsonify({
            'chats': chats,
            'total': len(chats)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/llm/chat/clear', methods=['POST'])
@login_required
def clear_chat_history():
    """Clear user's chat history"""
    try:
        user_id = session.get('user_id')
        
        # Delete all user's chats from Firestore
        chats_ref = db.collection('chat_history')
        query = chats_ref.where('user_id', '==', user_id)
        
        deleted_count = 0
        for doc in query.stream():
            doc.reference.delete()
            deleted_count += 1
        
        # Reset user's chat statistics
        user_ref = db.collection('users').document(user_id)
        user_ref.update({
            'total_chats': 0,
            'last_chat': None
        })
        
        return jsonify({
            'message': f'Cleared {deleted_count} chat messages',
            'deleted_count': deleted_count
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/replan', methods=['POST'])
@login_required
def replan_event():
    """Replan an existing event with AI suggestions"""
    try:
        data = request.get_json()
        event_id = data.get('event_id')
        changes_requested = data.get('changes', '')
        user_preferences = data.get('preferences', {})
        
        if not event_id:
            return jsonify({'error': 'Event ID is required'}), 400
            
        # Get the existing event
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            return jsonify({'error': 'Event not found'}), 404
            
        event_data = event_doc.to_dict()
        
        # Check if event is within 5 minutes of start time
        event_time = event_data.get('date_time')
        if event_time:
            if isinstance(event_time, str):
                event_time = datetime.fromisoformat(event_time.replace('Z', '+00:00'))
            elif hasattr(event_time, 'timestamp'):
                event_time = datetime.fromtimestamp(event_time.timestamp())
            
            time_until_event = event_time - datetime.now()
            if time_until_event.total_seconds() < 300:  # 5 minutes = 300 seconds
                return jsonify({
                    'error': 'Event replanning is not allowed within 5 minutes of start time',
                    'time_until_event': str(time_until_event),
                    'suggestion': 'Please contact event organizers directly for last-minute changes'
                }), 400
        
        # Generate AI replanning suggestions
        ai_suggestions = generate_replanning_suggestions(
            event_data, changes_requested, user_preferences
        )
        
        # Create replanning record
        replan_data = {
            'event_id': event_id,
            'user_id': session.get('user_id'),
            'original_plan': event_data,
            'requested_changes': changes_requested,
            'ai_suggestions': ai_suggestions,
            'timestamp': datetime.now(),
            'status': 'pending_review'
        }
        
        replan_ref = db.collection('event_replans').add(replan_data)
        
        return jsonify({
            'message': 'Event replanning request submitted successfully',
            'replan_id': replan_ref[1].id,
            'ai_suggestions': ai_suggestions,
            'next_steps': [
                'Review AI suggestions',
                'Implement approved changes',
                'Notify participants of updates',
                'Update event logistics'
            ]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/replan/<replan_id>/approve', methods=['POST'])
@login_required
def approve_replan(replan_id):
    """Approve and implement event replanning changes"""
    try:
        data = request.get_json()
        approved_changes = data.get('approved_changes', {})
        
        # Get replan request
        replan_ref = db.collection('event_replans').document(replan_id)
        replan_doc = replan_ref.get()
        
        if not replan_doc.exists:
            return jsonify({'error': 'Replan request not found'}), 404
            
        replan_data = replan_doc.to_dict()
        event_id = replan_data.get('event_id')
        
        # Check if user is event organizer or admin
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            return jsonify({'error': 'Event not found'}), 404
            
        event_data = event_doc.to_dict()
        
        if (event_data.get('organizer_id') != session.get('user_id') and 
            session.get('role') != 'admin'):
            return jsonify({'error': 'Only event organizers can approve replanning'}), 403
        
        # Apply approved changes
        updated_event_data = apply_replanning_changes(event_data, approved_changes)
        
        # Update event
        event_ref.update(updated_event_data)
        
        # Update replan status
        replan_ref.update({
            'status': 'approved',
            'approved_changes': approved_changes,
            'approved_at': datetime.now(),
            'approved_by': session.get('user_id')
        })
        
        # Notify participants (if implemented)
        notify_participants_of_changes(event_id, approved_changes)
        
        return jsonify({
            'message': 'Event replanning approved and implemented successfully',
            'updated_event': updated_event_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/replan/<replan_id>/reject', methods=['POST'])
@login_required
def reject_replan(replan_id):
    """Reject event replanning request"""
    try:
        data = request.get_json()
        rejection_reason = data.get('reason', 'No reason provided')
        
        # Get replan request
        replan_ref = db.collection('event_replans').document(replan_id)
        replan_doc = replan_ref.get()
        
        if not replan_doc.exists:
            return jsonify({'error': 'Replan request not found'}), 404
            
        replan_data = replan_doc.to_dict()
        event_id = replan_data.get('event_id')
        
        # Check if user is event organizer or admin
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            return jsonify({'error': 'Event not found'}), 404
            
        event_data = event_doc.to_dict()
        
        if (event_data.get('organizer_id') != session.get('user_id') and 
            session.get('role') != 'admin'):
            return jsonify({'error': 'Only event organizers can reject replanning'}), 403
        
        # Update replan status
        replan_ref.update({
            'status': 'rejected',
            'rejection_reason': rejection_reason,
            'rejected_at': datetime.now(),
            'rejected_by': session.get('user_id')
        })
        
        return jsonify({
            'message': 'Event replanning request rejected',
            'rejection_reason': rejection_reason
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/replan/<event_id>/history', methods=['GET'])
@login_required
def get_replan_history(event_id):
    """Get replanning history for an event"""
    try:
        # Check if user has access to this event
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            return jsonify({'error': 'Event not found'}), 404
            
        event_data = event_doc.to_dict()
        
        if (event_data.get('organizer_id') != session.get('user_id') and 
            session.get('role') != 'admin'):
            return jsonify({'error': 'Access denied'}), 403
        
        # Get replanning history
        replans_ref = db.collection('event_replans')
        query = replans_ref.where('event_id', '==', event_id).order_by('timestamp', direction=firestore.Query.DESCENDING)
        
        replans = []
        for doc in query.stream():
            replan_data = doc.to_dict()
            replan_data['id'] = doc.id
            replan_data['timestamp'] = replan_data['timestamp'].isoformat() if hasattr(replan_data['timestamp'], 'isoformat') else str(replan_data['timestamp'])
            replans.append(replan_data)
        
        return jsonify({
            'replans': replans,
            'total': len(replans)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_replanning_suggestions(event_data, changes_requested, user_preferences):
    """Generate AI-powered replanning suggestions"""
    try:
        # Analyze current event plan
        current_plan = f"""
        Event: {event_data.get('title', 'Unknown Event')}
        Date: {event_data.get('date_time', 'Unknown')}
        Venue: {event_data.get('venue', 'Unknown')}
        Expected Participants: {event_data.get('max_participants', 'Unknown')}
        Current Schedule: {event_data.get('schedule', 'No schedule')}
        Budget: {event_data.get('budget', 'Unknown')}
        """
        
        # Generate contextual suggestions based on changes requested
        if 'venue' in changes_requested.lower() or 'location' in changes_requested.lower():
            venue_suggestions = [
                "Consider backup venues in case of weather issues",
                "Ensure new venue has proper accessibility features",
                "Update transportation directions for participants",
                "Check venue capacity and technical requirements"
            ]
        else:
            venue_suggestions = []
            
        if 'schedule' in changes_requested.lower() or 'timing' in changes_requested.lower():
            schedule_suggestions = [
                "Add buffer time between sessions",
                "Include breaks for networking and refreshments",
                "Plan for potential delays and overruns",
                "Ensure smooth transitions between activities"
            ]
        else:
            schedule_suggestions = []
            
        if 'participants' in changes_requested.lower() or 'capacity' in changes_requested.lower():
            capacity_suggestions = [
                "Update catering orders accordingly",
                "Adjust seating arrangements",
                "Review venue capacity constraints",
                "Update registration limits"
            ]
        else:
            capacity_suggestions = []
        
        # Combine all suggestions
        all_suggestions = venue_suggestions + schedule_suggestions + capacity_suggestions
        
        # Add general improvement suggestions
        general_suggestions = [
            "Send updated information to all participants",
            "Update event website and social media",
            "Review and adjust budget if necessary",
            "Coordinate with vendors and service providers"
        ]
        
        return {
            'current_plan_analysis': current_plan,
            'specific_suggestions': all_suggestions,
            'general_recommendations': general_suggestions,
            'risk_assessment': "Low risk - changes are within manageable scope",
            'implementation_priority': [
                "Immediate: Update participant communications",
                "High: Adjust logistics and vendor coordination",
                "Medium: Update documentation and marketing materials"
            ]
        }
        
    except Exception as e:
        return {
            'error': f'Error generating suggestions: {str(e)}',
            'fallback_suggestions': [
                "Review the requested changes carefully",
                "Ensure all stakeholders are informed",
                "Update relevant documentation",
                "Test any new logistics or arrangements"
            ]
        }

def apply_replanning_changes(event_data, approved_changes):
    """Apply approved replanning changes to event data"""
    try:
        updated_data = event_data.copy()
        
        for field, new_value in approved_changes.items():
            if field in updated_data:
                updated_data[field] = new_value
                
                # Update related fields if necessary
                if field == 'venue':
                    updated_data['venue_updated_at'] = datetime.now()
                    updated_data['venue_change_log'] = updated_data.get('venue_change_log', [])
                    updated_data['venue_change_log'].append({
                        'from': event_data.get('venue'),
                        'to': new_value,
                        'changed_at': datetime.now(),
                        'changed_by': 'system'
                    })
                    
                elif field == 'date_time':
                    updated_data['schedule_updated_at'] = datetime.now()
                    updated_data['schedule_change_log'] = updated_data.get('schedule_change_log', [])
                    updated_data['schedule_change_log'].append({
                        'from': event_data.get('date_time'),
                        'to': new_value,
                        'changed_at': datetime.now(),
                        'changed_by': 'system'
                    })
                    
                elif field == 'max_participants':
                    updated_data['capacity_updated_at'] = datetime.now()
                    updated_data['capacity_change_log'] = updated_data.get('capacity_change_log', [])
                    updated_data['capacity_change_log'].append({
                        'from': event_data.get('max_participants'),
                        'to': new_value,
                        'changed_at': datetime.now(),
                        'changed_by': 'system'
                    })
        
        # Add general update timestamp
        updated_data['last_updated'] = datetime.now()
        updated_data['update_count'] = updated_data.get('update_count', 0) + 1
        
        return updated_data
        
    except Exception as e:
        print(f"Error applying replanning changes: {e}")
        return event_data

def notify_participants_of_changes(event_id, changes):
    """Notify participants of event changes (placeholder for future implementation)"""
    try:
        # This would integrate with email/SMS services
        # For now, just log the notification
        print(f"Notification sent for event {event_id}: {changes}")
        return True
    except Exception as e:
        print(f"Error sending notifications: {e}")
        return False

@app.route('/api/events/multi-plan', methods=['POST'])
@login_required
def api_multi_event_planning():
    """Plan and manage multiple events happening in the same week"""
    try:
        data = request.get_json()
        events_data = data.get('events', [])
        preferred_language = data.get('language', 'en')
        
        if not events_data:
            return jsonify({'error': 'Events data is required'}), 400
        
        # Use the multi-event planning function
        planning_result = plan_multiple_events(events_data)
        
        if planning_result['success']:
            # Add multilingual support to the response
            planning_result['multilingual_response'] = generate_multilingual_summary(
                planning_result, preferred_language
            )
            
            return jsonify(planning_result)
        else:
            return jsonify(planning_result), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/conflict-check', methods=['POST'])
@login_required
def check_event_conflicts():
    """Check for conflicts in existing events"""
    try:
        if not db:
            return jsonify({'error': 'Database not available'}), 500
        
        # Get all events from the current user
        user_id = session['user_id']
        events_ref = db.collection('events')
        user_events = events_ref.where('created_by', '==', user_id).stream()
        
        events_list = []
        for event in user_events:
            event_data = event.to_dict()
            events_list.append({
                'id': event.id,
                'title': event_data.get('title', ''),
                'date': event_data.get('date', ''),
                'time': event_data.get('time', ''),
                'duration': event_data.get('duration', ''),
                'venue': event_data.get('venue', ''),
                'resources': event_data.get('resources', []),
                'staff': event_data.get('staff', [])
            })
        
        # Check for conflicts
        conflicts = detect_event_conflicts(events_list)
        
        return jsonify({
            'success': True,
            'events': events_list,
            'conflicts': conflicts,
            'recommendations': generate_multi_event_recommendations(events_list, conflicts)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/replan', methods=['POST'])
@login_required
def event_replanning():
    """Generate AI-powered suggestions for event replanning based on user feedback"""
    try:
        data = request.get_json()
        event_id = data.get('event_id')
        user_feedback = data.get('feedback', '')
        language = data.get('language', 'en')
        
        if not event_id or not user_feedback:
            return jsonify({'error': 'Event ID and feedback are required'}), 400
        
        if not db:
            return jsonify({'error': 'Database not available'}), 500
        
        # Get the event data
        event_ref = db.collection('events').document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            return jsonify({'error': 'Event not found'}), 404
        
        event_data = event_doc.to_dict()
        
        # Check if user owns this event
        if event_data.get('created_by') != session['user_id']:
            return jsonify({'error': 'Unauthorized access to event'}), 403
        
        # Generate AI-powered replanning suggestions
        suggestions = generate_event_replanning_suggestions(event_data, user_feedback, language)
        
        # Store the feedback and suggestions for future reference
        feedback_data = {
            'event_id': event_id,
            'user_feedback': user_feedback,
            'suggestions': suggestions,
            'timestamp': datetime.now(),
            'user_id': session['user_id']
        }
        
        # Save to feedback collection
        db.collection('event_feedback').add(feedback_data)
        
        return jsonify({
            'success': True,
            'suggestions': suggestions,
            'message': 'Replanning suggestions generated successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def analyze_user_emotion(message, language='en'):
    """Analyze user message for emotional content and provide appropriate support in multiple languages"""
    message_lower = message.lower()
    
    # Multilingual emotion detection
    emotion_keywords = {
        'en': {
            'overwhelmed': ['overwhelmed', 'stressed', 'worried', 'anxious', 'nervous'],
            'excited': ['excited', 'happy', 'thrilled', 'motivated'],
            'frustrated': ['frustrated', 'angry', 'annoyed', 'upset'],
            'confused': ['confused', 'unsure', 'uncertain', 'lost']
        },
        'hi': {
            'overwhelmed': ['परेशान', 'चिंतित', 'घबराया हुआ', 'उद्विग्न', 'चिंतित'],
            'excited': ['उत्साहित', 'खुश', 'रोमांचित', 'प्रेरित'],
            'frustrated': ['निराश', 'क्रोधित', 'चिढ़ा हुआ', 'परेशान'],
            'confused': ['भ्रमित', 'अनिश्चित', 'अस्पष्ट', 'खोया हुआ']
        },
        'mr': {
            'overwhelmed': ['चिंताग्रस्त', 'काळजीत', 'घाबरलेला', 'अस्वस्थ', 'चिंतित'],
            'excited': ['उत्साहित', 'आनंदी', 'रोमांचित', 'प्रेरित'],
            'frustrated': ['निराश', 'रागावलेला', 'चिडलेला', 'चिंतित'],
            'confused': ['गोंधळलेला', 'अनिश्चित', 'अस्पष्ट', 'हरवलेला']
        }
    }
    
    # Support messages in different languages
    support_messages = {
        'en': {
            'overwhelmed': {
                'acknowledgment': "I can sense you're feeling overwhelmed, and that's completely normal when planning events.",
                'support': "Event planning can feel like a lot to handle, but remember - you don't have to figure everything out at once.",
                'action': "Let's take this one step at a time. What's the one thing that's worrying you most right now?"
            },
            'excited': {
                'acknowledgment': "I love your enthusiasm! Your excitement is contagious and will make this event amazing.",
                'support': "That energy you're feeling is perfect for event planning - it'll help you overcome any challenges.",
                'action': "Let's channel that excitement into action! What's the first thing you'd like to start planning?"
            },
            'frustrated': {
                'acknowledgment': "I can see this is frustrating, and I want you to know it's okay to feel this way.",
                'support': "Let's work through this together and find a solution that works for you.",
                'action': "What's the main obstacle you're facing? Let's tackle it step by step."
            },
            'confused': {
                'acknowledgment': "It's totally normal to feel confused when starting something new like event planning.",
                'support': "Everyone starts somewhere, and asking questions shows you're being thoughtful about this.",
                'action': "Let's break this down together. What's the most confusing part for you right now?"
            }
        },
        'hi': {
            'overwhelmed': {
                'acknowledgment': "मैं समझ सकता हूं कि आप परेशान महसूस कर रहे हैं, और इवेंट प्लानिंग में यह बिल्कुल सामान्य है।",
                'support': "इवेंट प्लानिंग बहुत कठिन लग सकती है, लेकिन याद रखें - आपको सब कुछ एक साथ नहीं सोचना है।",
                'action': "चलिए इसे एक-एक कदम करके आगे बढ़ते हैं। अभी आपको सबसे ज्यादा क्या चिंता कर रहा है?"
            },
            'excited': {
                'acknowledgment': "मुझे आपका उत्साह पसंद है! आपकी खुशी संक्रामक है और यह इवेंट को अद्भुत बना देगी।",
                'support': "जो ऊर्जा आप महसूस कर रहे हैं वह इवेंट प्लानिंग के लिए बिल्कुल सही है।",
                'action': "चलिए इस उत्साह को कार्य में लगाते हैं! आप क्या पहले प्लान करना चाहते हैं?"
            },
            'frustrated': {
                'acknowledgment': "मैं देख सकता हूं कि यह निराशाजनक है, और मैं चाहता हूं कि आप जानें कि ऐसा महसूस करना ठीक है।",
                'action': "आइए इसे एक साथ सुलझाते हैं और आपके लिए काम करने वाला समाधान ढूंढते हैं।"
            },
            'confused': {
                'acknowledgment': "नई चीजें शुरू करते समय भ्रमित महसूस करना बिल्कुल सामान्य है।",
                'support': "हर कोई कहीं न कहीं से शुरू करता है, और सवाल पूछना दाखवता है कि आप इसके बारे में सोच रहे हैं।",
                'action': "चलिए इसे एक साथ समझते हैं। अभी आपको सबसे ज्यादा क्या भ्रमित कर रहा है?"
            }
        },
        'mr': {
            'overwhelmed': {
                'acknowledgment': "मी समजतो की तुम्हाला परेशान वाटत आहे, आणि इव्हेंट प्लॅनिंगमध्ये हे पूर्णपणे सामान्य आहे.",
                'support': "इव्हेंट प्लॅनिंग खूप कठीण वाटू शकते, पण लक्षात ठेवा - तुम्हाला सर्व काही एकाच वेळी शोधण्याची गरज नाही.",
                'action': "चला हे एक-एक पाऊल टाकून पुढे जाऊया. आता तुम्हाला सर्वात जास्त काय काळजी करत आहे?"
            },
            'excited': {
                'acknowledgment': "मला तुमचा उत्साह आवडतो! तुमचा आनंद संसर्गजन्य आहे आणि हे इव्हेंट अद्भुत बनवेल.",
                'support': "जी ऊर्जा तुम्हाला वाटत आहे ती इव्हेंट प्लॅनिंगसाठी पूर्णपणे योग्य आहे.",
                'action': "चला हा उत्साह कृतीमध्ये वापरूया! तुम्ही काय प्रथम प्लॅन करू इच्छिता?"
            },
            'frustrated': {
                'acknowledgment': "मी पाहू शकतो की हे निराशाजनक आहे, आणि मला वाटते की तुम्हाला हे जाणून घ्यायला हवे की असे वाटणे योग्य आहे.",
                'support': "चला हे एकत्र सोडवूया आणि तुमच्यासाठी काम करणारे समाधान शोधूया.",
                'action': "तुम्हाला कोणता मुख्य अडथळा येत आहे? चला त्याला पाऊल-पाऊल सामोरे जाऊया."
            },
            'confused': {
                'acknowledgment': "नवीन गोष्टी सुरू करताना गोंधळलेले वाटणे पूर्णपणे सामान्य आहे.",
                'support': "प्रत्येकजण कुठेतरी सुरुवात करतो, आणि प्रश्न विचारणे दाखवते की तुम्ही याबद्दल विचार करत आहात.",
                'action': "चला हे एकत्र समजून घेऊया. आता तुम्हाला सर्वात जास्त काय गोंधळवत आहे?"
            }
        }
    }
    
    # Get keywords and messages for the specified language
    keywords = emotion_keywords.get(language, emotion_keywords['en'])
    messages = support_messages.get(language, support_messages['en'])
    
    # Detect emotion
    detected_emotion = 'overwhelmed'  # Default
    for emotion, emotion_words in keywords.items():
        if any(word in message_lower for word in emotion_words):
            detected_emotion = emotion
            break
    
    # Return response in the specified language
    return messages.get(detected_emotion, messages['overwhelmed'])

def generate_contextual_response(user_message, conversation_history, user_context, language='en'):
    """Generate contextual, human-like responses based on conversation history with multilingual support"""
    message_lower = user_message.lower()
    
    # Multilingual response templates
    responses = {
        'en': {
            'venue': "I totally get it - venue selection can feel overwhelming! 😊 Let me help you break this down. What's your ideal location vibe - something formal and professional, or more casual and creative? Also, how many people are you expecting? This will help us narrow down the perfect spot that feels right for you.",
            'budget': "Budget stress is real, and I'm so glad you're thinking about this early! 💪 Let's work with what you have rather than stressing about what you don't. What's your comfort zone for spending? We can definitely create something amazing within your means - sometimes the most creative solutions come from working within constraints!",
            'timeline': "Timing can feel like a puzzle, right? 🧩 When you're thinking about your timeline, it's super helpful to work backwards from your event date. How much breathing room do you have to plan? This will help us figure out what's realistic and what might need some creative thinking.",
            'food': "Food is such a fun part of event planning! 🍽️ Are you thinking something formal with a sit-down meal, or more casual with snacks and refreshments? Also, any dietary restrictions we should keep in mind? This is an area where we can get really creative and make it memorable for everyone.",
            'help': "I'm right here with you! 🤝 Sometimes when we're stuck, it helps to step back and look at the bigger picture. What's the main goal of your event? Once we clarify that, the path forward usually becomes much clearer. You've got this!",
            'idea': "I love that you're asking this! 💡 To give you the best suggestions, can you tell me a bit more about your vision? What kind of atmosphere are you going for, and what would make this event truly special for your attendees? I'm excited to brainstorm with you!",
            'replan': "I understand that replanning can feel frustrating - but sometimes it leads to even better ideas! 🔄 Let's look at what's working and what we can improve. What specific aspects would you like to adjust? I'm here to help you make this event even more amazing than before!",
            'overwhelmed': "I totally get it - event planning can feel like a lot! 😅 Don't worry, we'll break this down together step by step. What's feeling most overwhelming right now? Let's tackle one thing at a time and make this feel manageable.",
            'default': "I love that you're thinking about this! Event planning is such a creative process, and I'm excited to help you bring your vision to life. 🌟 What aspect would you like to explore together first? We'll figure this out together!"
        },
        'hi': {
            'venue': "मैं समझता हूं - वेन्यू चयन वाकई चुनौतीपूर्ण लग सकता है! 😊 मैं आपकी मदद करूंगा। आपका आदर्श स्थान कैसा होना चाहिए - कुछ औपचारिक और पेशेवर, या अधिक आरामदायक और रचनात्मक? साथ ही, आप कितने लोगों की उम्मीद कर रहे हैं? यह हमें सही जगह खोजने में मदद करेगा।",
            'budget': "बजट की चिंता वाकई वास्तविक है, और मुझे खुशी है कि आप इसके बारे में जल्दी सोच रहे हैं! 💪 चलिए जो आपके पास है उसके साथ काम करते हैं। आपका आरामदायक खर्च क्षेत्र क्या है? हम निश्चित रूप से आपके साधनों के भीतर कुछ अद्भुत बना सकते हैं!",
            'timeline': "समय एक पहेली की तरह लग सकता है, है ना? 🧩 जब आप अपने टाइमलाइन के बारे में सोच रहे हैं, तो अपनी इवेंट तिथि से पीछे की ओर काम करना बहुत मददगार होता है। आपके पास योजना बनाने के लिए कितना समय है?",
            'food': "भोजन इवेंट प्लानिंग का सबसे मजेदार हिस्सा है! 🍽️ क्या आप कुछ औपचारिक सोच रहे हैं या अधिक आरामदायक? कोई आहार प्रतिबंध जिन्हें हमें ध्यान में रखना चाहिए?",
            'help': "मैं यहां आपकी मदद करने के लिए हूं! 🤝 कभी-कभी जब हम फंस जाते हैं, तो पीछे हटना और बड़ी तस्वीर देखना मदद करता है। आपके इवेंट का मुख्य लक्ष्य क्या है?",
            'idea': "बढ़िया सवाल! 💡 मैं आपकी मदद करना चाहूंगा। आपकी दृष्टि के बारे में थोड़ा और बताएं? आप किस तरह का वातावरण चाहते हैं?",
            'replan': "मैं समझता हूं कि पुनर्नियोजन निराशाजनक लग सकता है - लेकिन कभी-कभी यह और भी बेहतर विचारों की ओर ले जाता है! 🔄 आइए देखें कि क्या काम कर रहा है और हम क्या सुधार सकते हैं।",
            'overwhelmed': "मैं पूरी तरह समझता हूं - इवेंट प्लानिंग बहुत कुछ लग सकता है! 😅 चिंता न करें, हम इसे एक साथ कदम-दर-कदम तोड़ेंगे। अभी सबसे ज्यादा क्या भारी लग रहा है?",
            'default': "मुझे पसंद है कि आप इसके बारे में सोच रहे हैं! 🌟 इवेंट प्लानिंग एक रचनात्मक प्रक्रिया है, और मैं आपकी दृष्टि को जीवन में लाने में मदद करने के लिए उत्साहित हूं।"
        },
        'mr': {
            'venue': "मी समजतो - व्हेन्यू निवडणूक खरोखर आव्हानात्मक वाटू शकते! 😊 मी तुमची मदत करेन. तुमचे आदर्श स्थान कसे असावे - काहीतरी औपचारिक आणि व्यावसायिक, किंवा अधिक आरामदायक आणि सर्जनशील? तसेच, तुम्ही किती लोकांची अपेक्षा करत आहात?",
            'budget': "अर्थसंकल्पाची काळजी खरोखर वास्तविक आहे, आणि मला आनंद आहे की तुम्ही याबद्दल लवकर विचार करत आहात! 💪 चला जे तुमच्याकडे आहे त्यासह काम करूया.",
            'timeline': "वेळ एक कोडे सारखी वाटू शकते, बरोबर? 🧩 जेव्हा तुम्ही तुमच्या वेळेबद्दल विचार करत असता, तेव्हा तुमच्या इव्हेंट तारखेपासून मागे जाणे खूप मदत करते.",
            'food': "अन्न इव्हेंट प्लॅनिंगचा सर्वात मजेदार भाग आहे! 🍽️ तुम्ही काहीतरी औपचारिक विचार करत आहात का?",
            'help': "मी येथे तुमची मदत करण्यासाठी आहे! 🤝 कधीकधी जेव्हा आपण अडकतो, तेव्हा मागे जाणे आणि मोठी चित्र पाहणे मदत करते.",
            'idea': "उत्तम प्रश्न! 💡 मी तुमची मदत करण्यास आनंदी आहे. तुमच्या दृष्टीबद्दल थोडे अधिक सांगा?",
            'replan': "मी समजतो की पुनर्नियोजन निराशाजनक वाटू शकते - पण कधीकधी ते आणखी चांगल्या कल्पनांकडे नेतात! 🔄 चला पाहूया की काय काम करत आहे आणि आपण काय सुधारू शकतो.",
            'overwhelmed': "मी पूर्णपणे समजतो - इव्हेंट प्लॅनिंग खूप काही वाटू शकते! 😅 काळजी करू नका, आपण हे एकत्र पाऊल-दर-पाऊल सोडवू.",
            'default': "मला आवडते की तुम्ही याबद्दल विचार करत आहात! 🌟 इव्हेंट प्लॅनिंग एक सर्जनशील प्रक्रिया आहे."
        }
    }
    
    # Get responses for the specified language
    lang_responses = responses.get(language, responses['en'])
    
    # Enhanced Event Planning Specific Responses with Emotional Intelligence
    if any(word in message_lower for word in ['venue', 'location', 'place', 'where']):
        return lang_responses['venue']
    
    elif any(word in message_lower for word in ['budget', 'cost', 'money', 'expensive', 'cheap', 'afford']):
        return lang_responses['budget']
    
    elif any(word in message_lower for word in ['timeline', 'schedule', 'when', 'time', 'deadline']):
        return lang_responses['timeline']
    
    elif any(word in message_lower for word in ['food', 'catering', 'refreshments', 'meal']):
        return lang_responses['food']
    
    # New Enhanced Responses
    elif any(word in message_lower for word in ['replan', 'change', 'modify', 'adjust', 'update']):
        return lang_responses['replan']
    
    elif any(word in message_lower for word in ['overwhelmed', 'stressed', 'too much', 'complicated', 'difficult']):
        return lang_responses['overwhelmed']
    
    # General supportive responses
    elif any(word in message_lower for word in ['help', 'stuck', 'problem', 'confused']):
        return lang_responses['help']
    
    elif any(word in message_lower for word in ['idea', 'suggestion', 'recommend', 'advice']):
        return lang_responses['idea']
    
    # Default warm response with emotional intelligence
    else:
        return lang_responses['default']

def generate_chain_of_thought_response(user_message, conversation_history, user_context, language='en'):
    """Generate Chain of Thought (COT) reasoning responses for complex event planning scenarios"""
    
    # COT reasoning steps for different event planning scenarios
    cot_templates = {
        'en': {
            'venue_selection': {
                'thought_process': [
                    "Let me think through this step by step...",
                    "First, I need to understand your requirements:",
                    "1. What's your event type and audience?",
                    "2. How many people are you expecting?",
                    "3. What's your budget range?",
                    "4. What's your preferred location area?",
                    "5. Any specific accessibility or technical needs?",
                    "Based on these factors, I can suggest the best approach."
                ],
                'reasoning': "Venue selection is like solving a puzzle - we need to match your needs with available options while considering practical constraints.",
                'next_steps': "Let's start with the basics and work our way up to the perfect venue match!"
            },
            'budget_planning': {
                'thought_process': [
                    "Let me break down budget planning systematically:",
                    "1. What are your must-have elements?",
                    "2. What can be flexible or optional?",
                    "3. Where can we find cost savings?",
                    "4. What's worth investing more in?",
                    "5. How can we create maximum impact within budget?"
                ],
                'reasoning': "Budget planning is about making smart choices - it's not about spending less, it's about spending wisely.",
                'next_steps': "Let's prioritize what matters most to you and find creative ways to make it happen!"
            },
            'timeline_management': {
                'thought_process': [
                    "Let me think about timeline planning logically:",
                    "1. What's your event date?",
                    "2. What are the critical milestones?",
                    "3. What can be done in parallel vs. sequentially?",
                    "4. What are the potential bottlenecks?",
                    "5. How much buffer time do we need?"
                ],
                'reasoning': "Timeline planning is like creating a roadmap - we need to know where we're going and plan the best route to get there.",
                'next_steps': "Let's work backwards from your event date and create a realistic timeline!"
            },
            'complex_planning': {
                'thought_process': [
                    "This is a complex planning scenario. Let me think through it systematically:",
                    "1. What are the main components we need to plan?",
                    "2. How do these components interact with each other?",
                    "3. What are the dependencies and constraints?",
                    "4. What's the most logical order to tackle this?",
                    "5. Where might we encounter challenges?"
                ],
                'reasoning': "Complex planning requires breaking big problems into smaller, manageable pieces that we can solve step by step.",
                'next_steps': "Let's start with the foundation and build up from there!"
            }
        },
        'hi': {
            'venue_selection': {
                'thought_process': [
                    "चलिए इसे कदम-दर-कदम सोचते हैं...",
                    "सबसे पहले, मुझे आपकी आवश्यकताओं को समझना होगा:",
                    "1. आपका इवेंट किस प्रकार का है और दर्शक कौन हैं?",
                    "2. आप कितने लोगों की उम्मीद कर रहे हैं?",
                    "3. आपका बजट क्या है?",
                    "4. आपका पसंदीदा स्थान कौन सा है?",
                    "5. कोई विशेष सुविधा या तकनीकी आवश्यकता?"
                ],
                'reasoning': "वेन्यू चयन एक पहेली सुलझाने जैसा है - हमें आपकी जरूरतों को उपलब्ध विकल्पों से मेल करना होगा।",
                'next_steps': "चलिए बुनियादी बातों से शुरू करें और सही वेन्यू तक पहुंचें!"
            },
            'budget_planning': {
                'thought_process': [
                    "चलिए बजट योजना को व्यवस्थित रूप से तोड़ते हैं:",
                    "1. आपके लिए क्या जरूरी है?",
                    "2. क्या लचीला या वैकल्पिक हो सकता है?",
                    "3. हम कहां लागत बचा सकते हैं?",
                    "4. किसमें अधिक निवेश करना उचित है?",
                    "5. बजट के भीतर अधिकतम प्रभाव कैसे बना सकते हैं?"
                ],
                'reasoning': "बजट योजना स्मार्ट विकल्प बनाने के बारे में है - यह कम खर्च करने के बारे में नहीं, बल्कि बुद्धिमानी से खर्च करने के बारे में है।",
                'next_steps': "चलिए देखें कि आपके लिए क्या सबसे महत्वपूर्ण है!"
            }
        },
        'mr': {
            'venue_selection': {
                'thought_process': [
                    "चला हे पाऊल-दर-पाऊल विचार करूया...",
                    "प्रथम, मला तुमच्या गरजा समजून घ्यायला हव्यात:",
                    "1. तुमचा इव्हेंट कोणत्या प्रकारचा आहे?",
                    "2. तुम्ही किती लोकांची अपेक्षा करत आहात?",
                    "3. तुमचा अर्थसंकल्प काय आहे?",
                    "4. तुमचे पसंतीचे स्थान कोणते आहे?",
                    "5. कोणत्याही विशेष सुविधा किंवा तांत्रिक गरजा?"
                ],
                'reasoning': "व्हेन्यू निवडणूक हा एक कोडे सोडवण्यासारखा आहे - आपल्याला तुमच्या गरजा उपलब्ध पर्यायांशी जुळवून घ्यायला हव्यात.",
                'next_steps': "चला मूलभूत गोष्टींपासून सुरुवात करूया!"
            }
        }
    }
    
    # Get COT templates for the specified language
    lang_cot = cot_templates.get(language, cot_templates['en'])
    
    # Analyze the user message to determine the planning scenario
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['venue', 'location', 'place', 'where', 'स्थान', 'जगह', 'स्थळ']):
        scenario = 'venue_selection'
    elif any(word in message_lower for word in ['budget', 'cost', 'money', 'बजट', 'खर्च', 'पैसा']):
        scenario = 'budget_planning'
    elif any(word in message_lower for word in ['timeline', 'schedule', 'when', 'time', 'वेळ', 'शेड्यूल', 'कधी']):
        scenario = 'timeline_management'
    elif any(word in message_lower for word in ['complex', 'complicated', 'difficult', 'जटिल', 'क्लिष्ट', 'अवघड']):
        scenario = 'complex_planning'
    else:
        # Default to complex planning for general queries
        scenario = 'complex_planning'
    
    # Get the COT template for the scenario
    cot_template = lang_cot.get(scenario, lang_cot['complex_planning'])
    
    # Construct the COT response
    cot_response = {
        'thought_process': cot_template['thought_process'],
        'reasoning': cot_template['reasoning'],
        'next_steps': cot_template['next_steps'],
        'scenario': scenario,
        'language': language
    }
    
    return cot_response

def generate_follow_up_questions(user_message, ai_response, language='en'):
    """Generate dynamic, engaging follow-up questions to keep conversation flowing with multilingual support"""
    message_lower = user_message.lower()
    
    # Enhanced multilingual question templates with more variety and personality
    questions_templates = {
        'en': {
            'general': [
                "What's your biggest concern about this right now? I'm here to help you work through it! 💪",
                "How does this fit into your overall vision for the event? I'd love to hear your dreams! ✨",
                "What would success look like for you in this area? Let's make it happen together! 🎯",
                "Is there anything specific you'd like me to help you think through? I'm excited to brainstorm with you! 🧠",
                "What's the next step you'd like to take? I'll guide you through it step by step! 🚀",
                "How are you feeling about this aspect? Sometimes talking through emotions helps clarify things! 💭",
                "What aspect would you like to explore next? I have so many ideas to share with you! 🌟",
                "Is there anything that's making you feel stuck? Let's figure it out together! 🤝"
            ],
            'venue': [
                "Do you have any venues in mind already? I'd love to hear your thoughts! 🏢",
                "What's your ideal location vibe - formal and professional, or casual and creative? 🎨",
                "How important is accessibility for your attendees? This can really make a difference! ♿",
                "What's your dream location? Sometimes the most amazing venues are unexpected! 🌟",
                "Are you thinking indoor or outdoor? Each has its own special magic! 🌳",
                "What's your budget range for the venue? I have some amazing hidden gems to suggest! 💎"
            ],
            'budget': [
                "What's your target budget range? Let's make every penny count! 💰",
                "Are there any areas where you're willing to splurge? Sometimes it's worth it! 💎",
                "What's most important to you - quality or quantity? This will help us prioritize! ⚖️",
                "Would you like me to help you create a budget breakdown? I love budget planning! 📊",
                "What's your comfort zone for spending? We'll work within your means! 💪",
                "Are you open to creative cost-saving solutions? I have some brilliant ideas! 💡"
            ],
            'timeline': [
                "When is your target event date? Let's work backwards from there! 📅",
                "How much time do you have for planning? This will help us plan realistically! ⏰",
                "Are there any fixed deadlines you're working with? I'll help you meet them! 🎯",
                "What's your preferred planning pace - intensive or spread out? We'll find what works for you! 🚀",
                "Do you have any other commitments during this planning period? Let's work around them! 📋",
                "What milestones would you like to set? Breaking it down makes it feel manageable! 🎉"
            ],
            'food': [
                "What's your vision for the dining experience? Food can make or break an event! 🍽️",
                "Are you thinking buffet style, plated service, or food trucks? Each has its charm! 🚚",
                "Any dietary restrictions or preferences we should keep in mind? We want everyone to feel included! 🌱",
                "What's your budget for food and beverages? I'll help you make it delicious! 💰",
                "Do you want to include alcohol, or keep it non-alcoholic? This affects the whole vibe! 🥂",
                "What kind of atmosphere are you going for with the food? Casual grazing or elegant dining? 🎭"
            ]
        },
        'hi': {
            'general': [
                "इस बारे में अभी आपकी सबसे बड़ी चिंता क्या है? मैं यहां आपकी मदद करने के लिए हूं! 💪",
                "यह आपके इवेंट के समग्र दृष्टि में कैसे फिट बैठता है? मैं आपके सपनों को सुनना चाहूंगा! ✨",
                "इस क्षेत्र में आपके लिए सफलता कैसी दिखेगी? आइए इसे एक साथ साकार करें! 🎯",
                "क्या कोई विशिष्ट बात है जिसमें मैं आपकी मदद कर सकूं? मैं आपके साथ ब्रेनस्टॉर्म करने के लिए उत्साहित हूं! 🧠"
            ],
            'venue': [
                "क्या आपके पास पहले से कोई वेन्यू है? मैं आपके विचार सुनना चाहूंगा! 🏢",
                "आपका आदर्श स्थान वाइब क्या है - औपचारिक और पेशेवर, या आरामदायक और रचनात्मक? 🎨",
                "क्या आप इनडोर या आउटडोअर सोच रहे हैं? दोनों की अपनी विशेष जादू है! 🌳"
            ]
        },
        'mr': {
            'general': [
                "याबद्दल आता तुमची सर्वात मोठी काळजी काय आहे? मी येथे तुमची मदत करण्यासाठी आहे! 💪",
                "हे तुमच्या इव्हेंटच्या एकूण दृष्टीमध्ये कसे बसते? मला तुमचे स्वप्न ऐकायला आवडेल! ✨",
                "या क्षेत्रात तुमच्यासाठी यश कसे दिसेल? आपण ते एकत्र साकार करूया! 🎯"
            ],
            'venue': [
                "तुमच्याकडे आधीपासून काही व्हेन्यू आहेत का? मला तुमचे विचार ऐकायला आवडेल! 🏢",
                "तुमचा आदर्श स्थान वाइब काय आहे - औपचारिक आणि व्यावसायिक, किंवा आरामदायक आणि सर्जनशील? 🎨"
            ]
        }
    }
    
    # Get questions for the specified language
    lang_questions = questions_templates.get(language, questions_templates['en'])
    
    # Start with general questions
    questions = lang_questions['general'].copy()
    
    # Add context-specific questions based on message content
    if any(word in message_lower for word in ['venue', 'location', 'place', 'where']):
        questions.extend(lang_questions.get('venue', []))
    elif any(word in message_lower for word in ['budget', 'cost', 'money', 'expensive', 'cheap']):
        questions.extend(lang_questions.get('budget', []))
    elif any(word in message_lower for word in ['timeline', 'schedule', 'when', 'time', 'deadline']):
        questions.extend(lang_questions.get('timeline', []))
    elif any(word in message_lower for word in ['food', 'catering', 'meal', 'refreshments']):
        questions.extend(lang_questions.get('food', []))
    
    # Shuffle and return 3-4 most engaging questions
    random.shuffle(questions)
    return questions[:min(4, len(questions))]

def generate_suggested_actions(user_message, language='en'):
    """Generate actionable next steps based on user input with multilingual support"""
    message_lower = user_message.lower()
    
    # Multilingual action templates
    action_templates = {
        'en': {
            'venue': [
                "🔍 Research 3-5 potential venues in your area (I'll help you create a checklist!)",
                "📋 Create a venue comparison checklist with pros and cons",
                "📅 Schedule venue visits or virtual tours (let's make this fun!)",
                "💡 Brainstorm unique venue ideas that match your event's vibe",
                "🌍 Consider both traditional and unconventional venue options"
            ],
            'budget': [
                "💰 Break down your total budget into categories (I love budget planning!)",
                "📊 Research typical costs for your event type and location",
                "💎 Identify areas where you can save money without compromising quality",
                "🎯 Set spending priorities - what matters most to you?",
                "📈 Create a budget tracking system to stay on target"
            ],
            'timeline': [
                "⏰ Create a master timeline with key milestones (let's break it down!)",
                "📅 Set realistic deadlines for major decisions",
                "🛡️ Plan buffer time for unexpected delays (life happens!)",
                "🎯 Identify your critical path - what must happen first?",
                "📝 Create weekly planning check-ins to stay on track"
            ],
            'food': [
                "🍽️ Research catering options and sample menus",
                "🥗 Create a dietary requirements checklist for your guests",
                "🍷 Plan your beverage selection and service style",
                "📊 Get quotes from 3-5 different catering services",
                "🎨 Design your food presentation and service flow"
            ],
            'default': [
                "✨ Write down your top 3 event goals (be specific!)",
                "🧠 Create a simple mind map of your event vision",
                "🔍 Research similar events for inspiration and ideas",
                "💭 Journal about your event dreams and concerns",
                "🤝 Reach out to friends or colleagues for advice"
            ]
        },
        'hi': {
            'venue': [
                "🔍 अपने क्षेत्र में 3-5 संभावित वेन्यू की शोध करें (मैं आपकी मदद करूंगा!)",
                "📋 वेन्यू तुलना चेकलिस्ट बनाएं",
                "📅 वेन्यू विजिट या वर्चुअल टूर शेड्यूल करें",
                "💡 अपने इवेंट के वाइब से मेल खाने वाले अनोखे वेन्यू आइडियाज पर विचार करें"
            ],
            'budget': [
                "💰 अपने कुल बजट को श्रेणियों में विभाजित करें",
                "📊 अपने इवेंट प्रकार के लिए विशिष्ट लागतों की शोध करें",
                "💎 उन क्षेत्रों की पहचान करें जहां आप पैसे बचा सकते हैं",
                "🎯 खर्च की प्राथमिकताएं निर्धारित करें - आपके लिए सबसे महत्वपूर्ण क्या है?"
            ],
            'timeline': [
                "⏰ मुख्य मील के पत्थरों के साथ मास्टर टाइमलाइन बनाएं",
                "📅 प्रमुख निर्णयों के लिए समय सीमा निर्धारित करें",
                "🛡️ अप्रत्याशित देरी के लिए बफर समय की योजना बनाएं",
                "🎯 अपना महत्वपूर्ण मार्ग पहचानें - सबसे पहले क्या होना चाहिए?"
            ],
            'default': [
                "✨ अपने शीर्ष 3 इवेंट लक्ष्यों को लिखें (विशिष्ट रहें!)",
                "🧠 अपने इवेंट दृष्टि का सरल माइंड मैप बनाएं",
                "🔍 प्रेरणा और विचारों के लिए समान इवेंट्स की शोध करें",
                "💭 अपने इवेंट के सपनों और चिंताओं के बारे में जर्नल करें"
            ]
        },
        'mr': {
            'venue': [
                "🔍 तुमच्या क्षेत्रात 3-5 संभाव्य व्हेन्यू शोधा (मी तुमची मदत करेन!)",
                "📋 व्हेन्यू तुलना चेकलिस्ट तयार करा",
                "📅 व्हेन्यू भेटी किंवा व्हर्च्युअल टूर शेड्यूल करा",
                "💡 तुमच्या इव्हेंटच्या वाइबशी जुळणारे अनोखे व्हेन्यू आयडियाज विचारात घ्या"
            ],
            'budget': [
                "💰 तुमचे एकूण अर्थसंकल्प श्रेणींमध्ये विभाजित करा",
                "📊 तुमच्या इव्हेंट प्रकारासाठी विशिष्ट खर्च शोधा",
                "💎 जिथे तुम्ही पैसे वाचवू शकता अशी क्षेत्रे ओळखा",
                "🎯 खर्चाच्या प्राधान्यक्रमांची यादी करा - तुमच्यासाठी सर्वात महत्त्वाचे काय आहे?"
            ],
            'timeline': [
                "⏰ मुख्य टप्प्यांसह मास्टर वेळेची यादी तयार करा",
                "📅 मोठ्या निर्णयांसाठी मुदत निश्चित करा",
                "🛡️ अनपेक्षित विलंबांसाठी बफर वेळ नियोजन करा",
                "🎯 तुमचा महत्त्वाचा मार्ग ओळखा - सर्वप्रथम काय होणे आवश्यक आहे?"
            ],
            'default': [
                "✨ तुमचे शीर्ष 3 इव्हेंट ध्येये लिखा (विशिष्ट रहा!)",
                "🧠 तुमच्या इव्हेंट दृष्टिकोनाचा साधा मनाचा नकाशा तयार करा",
                "🔍 प्रेरणा आणि कल्पनांसाठी समान इव्हेंट्स शोधा",
                "💭 तुमच्या इव्हेंटच्या स्वप्नांबद्दल आणि काळजीबद्दल जर्नल करा"
            ]
        }
    }
    
    # Get actions for the specified language
    lang_actions = action_templates.get(language, action_templates['en'])
    
    # Determine context and return appropriate actions
    if any(word in message_lower for word in ['venue', 'location', 'place', 'where']):
        actions = lang_actions['venue']
    elif any(word in message_lower for word in ['budget', 'cost', 'money', 'expensive', 'cheap']):
        actions = lang_actions['budget']
    elif any(word in message_lower for word in ['timeline', 'schedule', 'when', 'time', 'deadline']):
        actions = lang_actions['timeline']
    elif any(word in message_lower for word in ['food', 'catering', 'meal', 'refreshments']):
        actions = lang_actions.get('food', lang_actions['default'])
    else:
        actions = lang_actions['default']
    
    # Shuffle and return 3-4 most relevant actions
    random.shuffle(actions)
    return actions[:min(4, len(actions))]

# Demo Events Seeding
@app.route('/api/seed-demo-events')
def seed_demo_events():
    """Seed the database with demo events for demonstration purposes"""
    if not db:
        return jsonify({'error': 'Firebase not configured'}), 500
    
    try:
        demo_events = [
            {
                'title': 'Tech Innovation Summit 2024',
                'description': 'A comprehensive technology conference bringing together industry leaders, innovators, and enthusiasts to explore the latest trends in AI, blockchain, and sustainable tech. Features keynote speakers, panel discussions, networking sessions, and an exhibition hall showcasing cutting-edge innovations.',
                'event_type': 'conference',
                'theme': 'Technology Innovation',
                'duration': 8,
                'audience': 'Tech professionals, entrepreneurs, students',
                'date': '2024-06-15',
                'time': '09:00',
                'venue': 'Tech Convention Center',
                'location': 'Tech Convention Center, Downtown District',
                'max_participants': 500,
                'current_participants': 127,
                'status': 'upcoming',
                'created_by': 'demo_user',
                'created_at': datetime.now(),
                'features': ['Keynote Speakers', 'Panel Discussions', 'Networking Sessions', 'Exhibition Hall', 'AI Planning'],
                'ai_generated': True,
                'planning_details': {
                    'venue_requirements': {
                        'capacity': 500,
                        'rooms': ['Main Hall (300 seats)', 'Breakout Rooms (3x50 seats)', 'Networking Area (100 people)', 'Exhibition Space (20 booths)'],
                        'equipment': ['4K Projectors', 'Professional Sound System', 'High-speed WiFi', 'Recording Equipment', 'Live Streaming Setup', 'VR Demo Stations'],
                        'accessibility': ['Wheelchair Access', 'Hearing Assistance', 'Sign Language Interpreters', 'Quiet Rooms', 'Accessible Restrooms']
                    },
                    'food_arrangements': {
                        'breakfast': 'Continental breakfast with coffee, tea, and pastries (8:30-9:30 AM)',
                        'lunch': 'Buffet lunch with vegetarian, vegan, and gluten-free options (12:15-1:30 PM)',
                        'refreshments': 'Afternoon coffee break with healthy snacks and beverages (3:00-3:30 PM)',
                        'dietary_notes': 'Allergies accommodated, special dietary requirements welcome, halal and kosher options available'
                    },
                    'schedule': {
                        '08:30-09:00': 'Setup & Technical Check',
                        '09:00-10:00': 'Registration & Welcome Coffee',
                        '10:00-11:00': 'Opening Keynote: Future of AI by Dr. Sarah Chen',
                        '11:15-12:15': 'Panel: Sustainable Technology Solutions',
                        '12:15-13:30': 'Networking Lunch & Exhibition Hall Open',
                        '13:30-15:00': 'Breakout Sessions (3 Tracks: AI/ML, Blockchain, Green Tech)',
                        '15:00-15:30': 'Coffee Break & Networking',
                        '15:30-17:00': 'Innovation Showcase & Live Demos',
                        '17:00-18:00': 'Closing Remarks & Networking Reception'
                    },
                    'budget_breakdown': {
                        'venue': 15000,
                        'catering': 8000,
                        'speakers': 12000,
                        'marketing': 5000,
                        'technology': 3000,
                        'staffing': 4000,
                        'contingency': 2000,
                        'total': 48000
                    },
                    'risk_management': {
                        'technical_issues': 'Backup equipment and IT support on standby, redundant internet connections',
                        'weather_concerns': 'Indoor venue with climate control, backup power generators',
                        'attendance': 'Flexible catering and seating arrangements, virtual attendance option',
                        'health_safety': 'COVID protocols, first aid station, emergency contacts, security personnel'
                    },
                    'success_metrics': {
                        'attendance_target': 500,
                        'satisfaction_goal': '90% positive feedback',
                        'networking_goal': '75% of attendees make 3+ connections',
                        'follow_up_actions': 'Post-event survey, LinkedIn group creation, next event planning, resource sharing platform'
                    },
                    'speakers': [
                        {'name': 'Dr. Sarah Chen', 'title': 'AI Research Director, TechCorp', 'topic': 'Future of AI'},
                        {'name': 'Marcus Rodriguez', 'title': 'CTO, GreenTech Solutions', 'topic': 'Sustainable Technology'},
                        {'name': 'Dr. Priya Patel', 'title': 'Blockchain Expert, CryptoLab', 'topic': 'Web3 Revolution'}
                    ],
                    'sponsors': ['TechCorp', 'GreenTech Solutions', 'CryptoLab', 'Innovation Fund'],
                    'registration_deadline': '2024-06-10',
                    'early_bird_price': 299,
                    'regular_price': 399,
                    'student_price': 199
                }
            },
            {
                'title': 'Creative Design Workshop',
                'description': 'An intensive hands-on workshop focused on modern design principles, user experience, and creative problem-solving techniques. Participants will work on real projects, receive expert feedback, and leave with enhanced portfolios and new skills.',
                'event_type': 'workshop',
                'theme': 'Design & Creativity',
                'duration': 6,
                'audience': 'Designers, marketers, creative professionals, students',
                'date': '2024-07-20',
                'time': '10:00',
                'venue': 'Creative Hub Studio',
                'location': 'Creative Hub Studio, Arts District',
                'max_participants': 30,
                'current_participants': 18,
                'status': 'upcoming',
                'created_by': 'demo_user',
                'created_at': datetime.now(),
                'features': ['Hands-on Projects', 'Expert Guidance', 'Portfolio Review', 'Networking', '3D Printing', 'VR Experience'],
                'ai_generated': True,
                'planning_details': {
                    'venue_requirements': {
                        'capacity': 30,
                        'rooms': ['Main Studio (30 seats)', 'Breakout Areas (3x10 seats)', 'Quiet Zone (5 seats)', 'Collaboration Space (15 seats)', 'Tech Lab (10 seats)'],
                        'equipment': ['Design Software (Adobe Creative Suite, Figma)', 'Sketching Materials (Premium supplies)', '4K Projectors', 'Interactive Whiteboards', '3D Printers (3 units)', 'VR Headsets (5 units)', 'Drawing Tablets (15 units)'],
                        'accessibility': ['Natural Lighting', 'Ergonomic Seating', 'Quiet Areas for Focus', 'Wheelchair Access', 'Assistive Technology']
                    },
                    'food_arrangements': {
                        'lunch': 'Healthy lunch with vegetarian, vegan, and gluten-free options (12:00-1:00 PM)',
                        'refreshments': 'Coffee, tea, and healthy snacks throughout the day (10:30 AM, 3:00 PM)',
                        'dietary_notes': 'Local organic ingredients, allergy-friendly options available, special dietary requirements accommodated'
                    },
                    'schedule': {
                        '09:30-10:00': 'Setup & Welcome Coffee',
                        '10:00-10:30': 'Welcome & Introduction to Design Principles',
                        '10:30-12:00': 'Design Principles Session with Case Studies',
                        '12:00-13:00': 'Lunch & Networking',
                        '13:00-15:00': 'Hands-on Project Work (Individual & Team)',
                        '15:00-15:30': 'Break & Refreshments',
                        '15:30-17:00': 'Portfolio Review & Expert Feedback',
                        '17:00-17:30': 'Closing & Next Steps Discussion',
                        '17:30-18:00': 'Optional Networking & Q&A Session'
                    },
                    'budget_breakdown': {
                        'venue': 2000,
                        'materials': 1500,
                        'instructor': 3000,
                        'catering': 1200,
                        'equipment': 800,
                        'marketing': 500,
                        'contingency': 400,
                        'total': 8400
                    },
                    'risk_management': {
                        'technical_issues': 'Backup equipment and technical support available, multiple software licenses',
                        'attendance': 'Flexible group sizes, individual and team projects, waitlist management',
                        'skill_levels': 'Pre-workshop assessment, multiple difficulty tracks, personalized guidance',
                        'health_safety': 'Well-ventilated space, ergonomic equipment, breaks scheduled, first aid available'
                    },
                    'success_metrics': {
                        'participation_target': '100% hands-on engagement',
                        'skill_improvement': 'Measurable progress in design techniques',
                        'portfolio_enhancement': 'At least 2 new portfolio pieces created',
                        'follow_up_actions': 'Post-workshop resources, alumni network, advanced workshops, online community'
                    },
                    'instructors': [
                        {'name': 'Alexandra Kim', 'title': 'Senior UX Designer, DesignCorp', 'expertise': 'User Experience Design'},
                        {'name': 'David Chen', 'title': 'Creative Director, Studio Creative', 'expertise': 'Visual Design & Branding'},
                        {'name': 'Maria Rodriguez', 'title': '3D Design Specialist, TechArt', 'expertise': '3D Modeling & VR'}
                    ],
                    'materials_included': ['Premium sketchbook', 'Design software trial', 'Portfolio templates', 'Resource library access'],
                    'registration_deadline': '2024-07-15',
                    'workshop_price': 299,
                    'student_price': 199,
                    'early_bird_discount': '20% off until June 30'
                }
            },
            {
                'title': 'Startup Networking Meetup',
                'description': 'A casual networking event for entrepreneurs, startup founders, and business professionals to connect, share ideas, and explore collaboration opportunities. Features speed networking, startup pitch sessions, and open discussion forums.',
                'event_type': 'meetup',
                'theme': 'Entrepreneurship & Networking',
                'duration': 3,
                'audience': 'Entrepreneurs, startup founders, investors, business professionals',
                'date': '2024-08-10',
                'time': '18:00',
                'venue': 'Innovation Lounge',
                'location': 'Innovation Lounge, Business District',
                'max_participants': 100,
                'current_participants': 73,
                'status': 'upcoming',
                'created_by': 'demo_user',
                'created_at': datetime.now(),
                'features': ['Speed Networking', 'Pitch Sessions', 'Open Discussion', 'Refreshments', 'Digital Business Cards', 'Networking App'],
                'ai_generated': True,
                'planning_details': {
                    'venue_requirements': {
                        'capacity': 100,
                        'rooms': ['Main Lounge (60 people)', 'Private Meeting Rooms (3x8 people)', 'Pitch Stage (100 people)', 'Networking Zones (4x25 people)', 'Quiet Corner (10 people)'],
                        'equipment': ['Professional Sound System', '4K Projector & Screen', 'Networking App Integration', 'Digital Name Tags', 'QR Code Scanners', 'Digital Business Card Exchange', 'Live Streaming Setup'],
                        'accessibility': ['Comfortable Seating', 'Quiet Areas', 'Good Lighting', 'Easy Navigation', 'Wheelchair Access', 'Hearing Assistance']
                    },
                    'food_arrangements': {
                        'appetizers': 'Light appetizers and finger foods (vegetarian options) - served throughout the event',
                        'drinks': 'Wine, beer, and non-alcoholic beverages (cash bar available)',
                        'dietary_notes': 'Gluten-free and vegan options available, allergy information displayed'
                    },
                    'schedule': {
                        '17:30-18:00': 'Setup & Registration Check-in',
                        '18:00-18:30': 'Registration & Welcome Drinks',
                        '18:30-19:00': 'Opening Remarks & Introductions',
                        '19:00-20:00': 'Speed Networking Sessions (3 rounds)',
                        '20:00-21:00': 'Startup Pitch Showcase (5 selected startups)',
                        '21:00-21:30': 'Open Networking & Closing Remarks',
                        '21:30-22:00': 'Optional After-Party Networking'
                    },
                    'budget_breakdown': {
                        'venue': 3000,
                        'catering': 2500,
                        'marketing': 1000,
                        'materials': 500,
                        'technology': 800,
                        'staffing': 600,
                        'contingency': 400,
                        'total': 8200
                    },
                    'risk_management': {
                        'attendance': 'Flexible capacity, waitlist management',
                        'networking': 'Ice-breaker activities, conversation starters',
                        'pitch_quality': 'Pre-screening, feedback system',
                        'follow_up': 'Digital contact exchange, post-event communication'
                    },
                    'success_metrics': {
                        'networking_goal': '80% of attendees make 5+ connections',
                        'pitch_engagement': 'Active audience participation in Q&A',
                        'collaboration': 'At least 10 potential partnerships identified',
                        'follow_up_actions': 'LinkedIn group creation, monthly meetups, collaboration platform'
                    },
                    'featured_startups': [
                        {'name': 'EcoTech Solutions', 'industry': 'Green Technology', 'pitch_time': '20:00-20:12'},
                        {'name': 'HealthAI Platform', 'industry': 'Healthcare Technology', 'pitch_time': '20:12-20:24'},
                        {'name': 'EduTech Pro', 'industry': 'Educational Technology', 'pitch_time': '20:24-20:36'},
                        {'name': 'FinTech Secure', 'industry': 'Financial Technology', 'pitch_time': '20:36-20:48'},
                        {'name': 'SmartCity IoT', 'industry': 'Smart City Technology', 'pitch_time': '20:48-21:00'}
                    ],
                    'networking_features': ['Speed networking app', 'Digital business card exchange', 'Interest-based matching', 'Follow-up scheduling'],
                    'registration_deadline': '2024-08-08',
                    'event_price': 'Free for members, $25 for non-members',
                    'membership_benefits': ['Priority networking access', 'Exclusive startup showcase', 'Member-only resources']
                }
            },
            {
                'title': 'Wellness & Mindfulness Retreat',
                'description': 'A transformative weekend retreat focused on mental health, wellness practices, and personal growth through meditation, yoga, and mindfulness workshops.',
                'event_type': 'retreat',
                'theme': 'Wellness & Personal Development',
                'duration': 48,
                'audience': 'Wellness enthusiasts, professionals seeking balance, mindfulness practitioners',
                'date': '2024-09-15',
                'time': '16:00',
                'venue': 'Serenity Valley Resort',
                'max_participants': 50,
                'current_participants': 0,
                'status': 'upcoming',
                'created_by': 'demo_user',
                'created_at': datetime.now(),
                'features': ['Meditation Sessions', 'Yoga Classes', 'Nature Walks', 'Wellness Workshops', 'Healthy Meals', 'Accommodation'],
                'ai_generated': True,
                'planning_details': {
                    'venue_requirements': {
                        'capacity': 50,
                        'rooms': ['Meditation Hall', 'Yoga Studio', 'Dining Area', 'Accommodation Rooms', 'Outdoor Spaces'],
                        'equipment': ['Yoga Mats', 'Meditation Cushions', 'Sound System', 'Projector', 'Wellness Materials'],
                        'accessibility': ['Peaceful Environment', 'Natural Surroundings', 'Quiet Zones', 'Accessible Facilities']
                    },
                    'food_arrangements': {
                        'breakfast': 'Healthy breakfast with fresh fruits and whole grains',
                        'lunch': 'Nutritious vegetarian lunch with local ingredients',
                        'dinner': 'Light, healthy dinner options',
                        'snacks': 'Fresh fruits, nuts, and herbal teas throughout the day',
                        'dietary_notes': 'All dietary restrictions accommodated, organic ingredients preferred'
                    },
                    'schedule': {
                        'Day 1 - Friday': {
                            '16:00-17:00': 'Arrival & Check-in',
                            '17:00-18:00': 'Welcome Circle & Introductions',
                            '18:00-19:00': 'Evening Meditation',
                            '19:00-20:00': 'Dinner & Social Time',
                            '20:00-21:00': 'Evening Reflection'
                        },
                        'Day 2 - Saturday': {
                            '06:00-07:00': 'Sunrise Yoga',
                            '07:00-08:00': 'Breakfast',
                            '08:00-10:00': 'Mindfulness Workshop',
                            '10:00-11:00': 'Nature Walk',
                            '11:00-12:00': 'Meditation Session',
                            '12:00-13:00': 'Lunch',
                            '13:00-15:00': 'Wellness Activities',
                            '15:00-16:00': 'Free Time',
                            '16:00-18:00': 'Evening Workshop',
                            '18:00-19:00': 'Dinner',
                            '19:00-20:00': 'Evening Circle'
                        },
                        'Day 3 - Sunday': {
                            '06:00-07:00': 'Morning Meditation',
                            '07:00-08:00': 'Breakfast',
                            '08:00-10:00': 'Integration Workshop',
                            '10:00-11:00': 'Closing Ceremony',
                            '11:00-12:00': 'Farewell & Departure'
                        }
                    },
                    'budget_breakdown': {
                        'venue': 8000,
                        'accommodation': 6000,
                        'catering': 4000,
                        'instructors': 5000,
                        'materials': 1500,
                        'marketing': 2000,
                        'contingency': 1500,
                        'total': 28000
                    },
                    'risk_management': {
                        'weather': 'Indoor alternatives for outdoor activities',
                        'health': 'First aid available, emergency contacts, health screening',
                        'attendance': 'Flexible booking, cancellation policy',
                        'wellness': 'Professional instructors, safety guidelines, participant limits'
                    },
                    'success_metrics': {
                        'participation': '100% engagement in scheduled activities',
                        'wellness_improvement': 'Measurable stress reduction and relaxation',
                        'satisfaction': '95% positive feedback and recommendations',
                        'follow_up_actions': 'Monthly wellness check-ins, online community, follow-up workshops'
                    }
                }
            }
        ]
        
        # Add events to database
        events_ref = db.collection('events')
        added_count = 0
        
        for event in demo_events:
            # Check if event already exists
            existing = events_ref.where('title', '==', event['title']).limit(1).stream()
            if not list(existing):
                events_ref.add(event)
                added_count += 1
        
        return jsonify({
            'message': f'Successfully added {added_count} demo events',
            'total_events': len(demo_events),
            'added_count': added_count
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def plan_multiple_events(events_data):
    """Plan and manage multiple events happening in the same week with conflict resolution"""
    
    # Enhanced LLM system for multi-event planning with multilingual support
    multi_event_prompt = """
    You are SmartGuide, a warm, empathetic AI event planning assistant with expertise in managing multiple events simultaneously. 
    You can communicate in English, Hindi (हिंदी), and Marathi (मराठी).
    
    🧠 **Core Traits:**
    - Always acknowledge emotions first before giving advice
    - Use conversational, friendly language like a caring friend
    - Ask follow-up questions to understand better
    - Remember context from the conversation
    - Provide encouragement and motivation
    - Break down complex tasks into simple steps
    - Detect and resolve conflicts between multiple events
    
    🌍 **Multilingual Support:**
    - Respond in the user's preferred language
    - Use natural, warm language in Hindi and Marathi
    - Maintain the same empathetic tone across all languages
    
    🎯 **Multi-Event Planning Approach:**
    - Analyze all events for time conflicts
    - Check for overlapping resource requirements
    - Suggest optimal scheduling and resource allocation
    - Provide conflict resolution strategies
    - Create comprehensive weekly planning overview
    
    Remember: You're helping a friend manage multiple events - be supportive and practical!
    """
    
    try:
        # Parse events data
        events = []
        for event in events_data:
            events.append({
                'id': event.get('id', str(uuid.uuid4())),
                'title': event.get('title', ''),
                'type': event.get('type', ''),
                'date': event.get('date', ''),
                'time': event.get('time', ''),
                'duration': event.get('duration', ''),
                'participants': event.get('participants', 0),
                'venue': event.get('venue', ''),
                'resources': event.get('resources', []),
                'staff': event.get('staff', []),
                'food': event.get('food', {}),
                'budget': event.get('budget', 0)
            })
        
        # Analyze for conflicts
        conflicts = detect_event_conflicts(events)
        
        # Generate optimal schedule
        optimized_schedule = optimize_event_schedule(events, conflicts)
        
        # Create resource allocation plan
        resource_plan = allocate_resources(events, optimized_schedule)
        
        # Generate comprehensive planning overview
        planning_overview = create_planning_overview(events, optimized_schedule, resource_plan, conflicts)
        
        return {
            'success': True,
            'events': events,
            'conflicts': conflicts,
            'optimized_schedule': optimized_schedule,
            'resource_plan': resource_plan,
            'planning_overview': planning_overview,
            'recommendations': generate_multi_event_recommendations(events, conflicts),
            'multilingual_support': {
                'english': 'en',
                'hindi': 'hi',
                'marathi': 'mr'
            }
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'message': 'Failed to plan multiple events'
        }

def detect_event_conflicts(events):
    """Detect time conflicts and resource overlaps between events"""
    conflicts = {
        'time_conflicts': [],
        'resource_conflicts': [],
        'venue_conflicts': [],
        'staff_conflicts': []
    }
    
    # Check for time conflicts
    for i, event1 in enumerate(events):
        for j, event2 in enumerate(events[i+1:], i+1):
            if event1['date'] == event2['date']:
                # Check if times overlap
                time1_start = parse_time(event1['time'])
                time1_end = time1_start + timedelta(hours=int(event1['duration']))
                time2_start = parse_time(event2['time'])
                time2_end = time2_start + timedelta(hours=int(event2['duration']))
                
                if (time1_start < time2_end and time1_end > time2_start):
                    conflicts['time_conflicts'].append({
                        'event1': event1['title'],
                        'event2': event2['title'],
                        'date': event1['date'],
                        'overlap': f"{max(time1_start, time2_start)} - {min(time1_end, time2_end)}"
                    })
    
    # Check for resource conflicts
    resource_usage = {}
    for event in events:
        for resource in event['resources']:
            if resource not in resource_usage:
                resource_usage[resource] = []
            resource_usage[resource].append({
                'event': event['title'],
                'date': event['date'],
                'time': event['time']
            })
    
    for resource, usage in resource_usage.items():
        if len(usage) > 1:
            # Check if same resource is needed at overlapping times
            for i, usage1 in enumerate(usage):
                for j, usage2 in enumerate(usage[i+1:], i+1):
                    if usage1['date'] == usage2['date']:
                        time1_start = parse_time(usage1['time'])
                        time1_end = time1_start + timedelta(hours=2)  # Assume 2 hours
                        time2_start = parse_time(usage2['time'])
                        time2_end = time2_start + timedelta(hours=2)
                        
                        if (time1_start < time2_end and time1_end > time2_start):
                            conflicts['resource_conflicts'].append({
                                'resource': resource,
                                'event1': usage1['event'],
                                'event2': usage2['event'],
                                'date': usage1['date']
                            })
    
    # Check for venue conflicts
    venue_usage = {}
    for event in events:
        if event['venue']:
            if event['venue'] not in venue_usage:
                venue_usage[event['venue']] = []
            venue_usage[event['venue']].append({
                'event': event['title'],
                'date': event['date'],
                'time': event['time']
            })
    
    for venue, usage in venue_usage.items():
        if len(usage) > 1:
            for i, usage1 in enumerate(usage):
                for j, usage2 in enumerate(usage[i+1:], i+1):
                    if usage1['date'] == usage2['date']:
                        time1_start = parse_time(usage1['time'])
                        time1_end = time1_start + timedelta(hours=2)
                        time2_start = parse_time(usage2['time'])
                        time2_end = time2_start + timedelta(hours=2)
                        
                        if (time1_start < time2_end and time1_end > time2_start):
                            conflicts['venue_conflicts'].append({
                                'venue': venue,
                                'event1': usage1['event'],
                                'event2': usage2['event'],
                                'date': usage1['date']
                            })
    
    return conflicts

def optimize_event_schedule(events, conflicts):
    """Optimize event schedule to minimize conflicts"""
    optimized = []
    
    # Sort events by date and time
    sorted_events = sorted(events, key=lambda x: (x['date'], x['time']))
    
    # Apply conflict resolution strategies
    for event in sorted_events:
        optimized_event = event.copy()
        
        # Check if this event has conflicts
        event_conflicts = []
        for conflict_type, conflict_list in conflicts.items():
            for conflict in conflict_list:
                if event['title'] in [conflict.get('event1'), conflict.get('event2')]:
                    event_conflicts.append(conflict)
        
        if event_conflicts:
            # Suggest alternative times
            optimized_event['suggested_alternatives'] = suggest_alternative_times(event, sorted_events)
            optimized_event['suggested_alternatives'] = generate_conflict_resolution(event, event_conflicts)
        
        optimized.append(optimized_event)
    
    return optimized

def allocate_resources(events, schedule):
    """Allocate resources optimally across all events"""
    resource_allocation = {
        'venues': {},
        'equipment': {},
        'staff': {},
        'food': {},
        'budget': {}
    }
    
    # Allocate venues
    for event in schedule:
        if event['venue']:
            if event['venue'] not in resource_allocation['venues']:
                resource_allocation['venues'][event['venue']] = []
            resource_allocation['venues'][event['venue']].append({
                'event': event['title'],
                'date': event['date'],
                'time': event['time'],
                'duration': event['duration']
            })
    
    # Allocate equipment
    for event in schedule:
        for resource in event['resources']:
            if resource['resource'] not in resource_allocation['equipment']:
                resource_allocation['equipment'][resource['resource']] = []
            resource_allocation['equipment'][resource['resource']].append({
                'event': event['title'],
                'date': event['date'],
                'time': event['time'],
                'duration': event['duration']
            })
    
    # Allocate staff
    for event in schedule:
        for staff_member in event['staff']:
            if staff_member not in resource_allocation['staff']:
                resource_allocation['staff'][staff_member] = []
            resource_allocation['staff'][staff_member].append({
                'event': event['title'],
                'date': event['date'],
                'time': event['time'],
                'duration': event['duration']
            })
    
    return resource_allocation

def create_planning_overview(events, schedule, resources, conflicts):
    """Create comprehensive planning overview for all events"""
    overview = {
        'total_events': len(events),
        'week_summary': {},
        'daily_breakdown': {},
        'resource_summary': {},
        'conflict_summary': {},
        'recommendations': []
    }
    
    # Group events by day
    for event in schedule:
        date = event['date']
        if date not in overview['daily_breakdown']:
            overview['daily_breakdown'][date] = []
        overview['daily_breakdown'][date].append({
            'title': event['title'],
            'time': event['time'],
            'duration': event['duration'],
            'venue': event['venue'],
            'participants': event['participants']
        })
    
    # Resource summary
    overview['resource_summary'] = {
        'total_venues': len(resources['venues']),
        'total_equipment': len(resources['equipment']),
        'total_staff': len(resources['staff']),
        'resource_utilization': calculate_resource_utilization(resources)
    }
    
    # Conflict summary
    overview['conflict_summary'] = {
        'total_conflicts': sum(len(conflict_list) for conflict_list in conflicts.values()),
        'time_conflicts': len(conflicts['time_conflicts']),
        'resource_conflicts': len(conflicts['resource_conflicts']),
        'venue_conflicts': len(conflicts['venue_conflicts'])
    }
    
    return overview

def generate_multi_event_recommendations(events, conflicts):
    """Generate recommendations for managing multiple events"""
    recommendations = []
    
    if conflicts['time_conflicts']:
        recommendations.append({
            'type': 'time_conflict',
            'priority': 'high',
            'message': 'Consider rescheduling events to avoid time overlaps',
            'actions': [
                'Review event durations and adjust if possible',
                'Stagger start times to allow for setup/cleanup',
                'Consider combining related events'
            ]
        })
    
    if conflicts['resource_conflicts']:
        recommendations.append({
            'type': 'resource_conflicts',
            'priority': 'medium',
            'message': 'Some resources are needed simultaneously',
            'actions': [
                'Identify alternative resources',
                'Rent additional equipment if budget allows',
                'Coordinate resource sharing between events'
            ]
        })
    
    if conflicts['venue_conflicts']:
        recommendations.append({
            'type': 'venue_conflicts',
            'priority': 'high',
            'message': 'Multiple events need the same venue',
            'actions': [
                'Book alternative venues',
                'Reschedule events to different dates',
                'Consider outdoor or hybrid options'
            ]
        })
    
    # General recommendations
    recommendations.append({
        'type': 'general',
        'priority': 'low',
        'message': 'Optimize your event week',
        'actions': [
            'Create a master checklist for all events',
            'Assign dedicated staff to each event',
            'Prepare backup plans for critical resources'
        ]
    })
    
    return recommendations

def generate_multilingual_summary(planning_result, preferred_language='en'):
    """Generate a multilingual summary of the multi-event planning result"""
    
    summaries = {
        'en': {
            'title': 'Multi-Event Planning Summary',
            'events_count': f"Total Events: {len(planning_result.get('events', []))}",
            'conflicts_found': f"Conflicts Detected: {len(planning_result.get('conflicts', {}).get('time_conflicts', [])) + len(planning_result.get('conflicts', {}).get('resource_conflicts', []))}",
            'optimization_status': 'Schedule Optimized',
            'resource_allocation': 'Resources Allocated',
            'recommendations': 'Key Recommendations',
            'next_steps': 'Next Steps',
            'success_message': 'Your multi-event week has been successfully planned!'
        },
        'hi': {
            'title': 'बहु-इवेंट योजना सारांश',
            'events_count': f"कुल इवेंट: {len(planning_result.get('events', []))}",
            'conflicts_found': f"संघर्ष पाए गए: {len(planning_result.get('conflicts', {}).get('time_conflicts', [])) + len(planning_result.get('conflicts', {}).get('resource_conflicts', []))}",
            'optimization_status': 'अनुसूची अनुकूलित',
            'resource_allocation': 'संसाधन आवंटित',
            'recommendations': 'मुख्य सिफारिशें',
            'next_steps': 'अगले कदम',
            'success_message': 'आपका बहु-इवेंट सप्ताह सफलतापूर्वक योजनाबद्ध किया गया है!'
        },
        'mr': {
            'title': 'बहु-इव्हेंट नियोजन सारांश',
            'events_count': f"एकूण इव्हेंट: {len(planning_result.get('events', []))}",
            'conflicts_found': f"संघर्ष सापडले: {len(planning_result.get('conflicts', {}).get('time_conflicts', [])) + len(planning_result.get('conflicts', {}).get('resource_conflicts', []))}",
            'optimization_status': 'वेळापत्रक अनुकूलित',
            'resource_allocation': 'संसाधने वाटप केली',
            'recommendations': 'मुख्य शिफारसी',
            'next_steps': 'पुढील पाऊल',
            'success_message': 'तुमचा बहु-इव्हेंट आठवडा यशस्वीरित्या नियोजित केला आहे!'
        }
    }
    
    # Get summary for the specified language
    summary = summaries.get(preferred_language, summaries['en'])
    
    # Create detailed summary
    detailed_summary = {
        'title': summary['title'],
        'overview': {
            'events_count': summary['events_count'],
            'conflicts_found': summary['conflicts_found'],
            'optimization_status': summary['optimization_status'],
            'resource_allocation': summary['resource_allocation']
        },
        'recommendations': summary['recommendations'],
        'next_steps': summary['next_steps'],
        'success_message': summary['success_message'],
        'language': preferred_language
    }
    
    return detailed_summary

def parse_time(time_str):
    """Parse time string to datetime object"""
    try:
        return datetime.strptime(time_str, '%H:%M')
    except:
        return datetime.strptime('09:00', '%H:%M')  # Default time

def suggest_alternative_times(event, all_events):
    """Suggest alternative times for an event to avoid conflicts"""
    alternatives = []
    
    # Get all times used on the same date
    same_date_events = [e for e in all_events if e['date'] == event['date'] and e['title'] != event['title']]
    used_times = []
    
    for e in same_date_events:
        start_time = parse_time(e['time'])
        end_time = start_time + timedelta(hours=int(e['duration']))
        used_times.append((start_time, end_time))
    
    # Suggest morning, afternoon, evening slots
    suggested_slots = [
        ('08:00', 'Morning slot'),
        ('12:00', 'Afternoon slot'),
        ('16:00', 'Evening slot'),
        ('19:00', 'Evening slot')
    ]
    
    for time_str, description in suggested_slots:
        suggested_time = parse_time(time_str)
        conflict_found = False
        
        for start, end in used_times:
            if (suggested_time < end and 
                suggested_time + timedelta(hours=int(event['duration'])) > start):
                conflict_found = True
                break
        
        if not conflict_found:
            alternatives.append({
                'time': time_str,
                'description': description,
                'reason': 'No conflicts detected'
            })
    
    return alternatives

def generate_conflict_resolution(event, conflicts):
    """Generate specific conflict resolution strategies for an event"""
    resolutions = []
    
    for conflict in conflicts:
        if conflict.get('event1') == event['title']:
            other_event = conflict.get('event2')
        elif conflict.get('event2') == event['title']:
            other_event = conflict.get('event1')
        else:
            continue
        
        if 'time_conflicts' in str(conflicts):
            resolutions.append({
                'type': 'time_conflicts',
                'with_event': other_event,
                'solutions': [
                    f'Reschedule {event["title"]} to avoid overlap with {other_event}',
                    f'Reduce duration of {event["title"]} if possible',
                    f'Coordinate with {other_event} organizers for better timing'
                ]
            })
        
        if 'resource_conflicts' in str(conflicts):
            resolutions.append({
                'type': 'resource_conflicts',
                'with_event': other_event,
                'solutions': [
                    f'Share resources with {other_event} if possible',
                    f'Rent additional resources for {event["title"]}',
                    f'Coordinate resource usage timing between events'
                ]
            })
    
    return resolutions

def calculate_resource_utilization(resources):
    """Calculate resource utilization percentage"""
    utilization = {}
    
    for resource_type, resource_list in resources.items():
        if resource_list:
            total_events = len(set(item['event'] for item in resource_list))
            total_slots = len(resource_list)
            utilization[resource_type] = {
                'total_events': total_events,
                'total_slots': total_slots,
                'utilization_rate': round((total_slots / total_events) * 100, 2) if total_events > 0 else 0
            }
    
    return utilization

def generate_event_replanning_suggestions(event_data, user_feedback, language='en'):
    """Generate AI-powered suggestions for event replanning based on user feedback"""
    
    # Multilingual suggestion templates
    suggestion_templates = {
        'en': {
            'venue_change': [
                "Consider alternative venues that might better suit your needs",
                "Look for venues with better accessibility or parking options",
                "Explore co-working spaces or community centers for cost savings"
            ],
            'timing_adjustment': [
                "Shift the event to a different time slot to avoid conflicts",
                "Consider splitting the event into multiple shorter sessions",
                "Adjust the duration to better fit your target audience's schedule"
            ],
            'budget_optimization': [
                "Review vendor quotes and negotiate better rates",
                "Consider DIY options for decorations and materials",
                "Look for sponsorships or partnerships to reduce costs"
            ],
            'content_improvement': [
                "Add interactive elements to increase engagement",
                "Include more networking opportunities throughout the event",
                "Consider adding workshops or breakout sessions"
            ],
            'logistics_enhancement': [
                "Improve the registration and check-in process",
                "Add better signage and wayfinding for attendees",
                "Enhance communication with participants before the event"
            ]
        },
        'hi': {
            'venue_change': [
                "अपनी जरूरतों के लिए बेहतर वेन्यू के विकल्पों पर विचार करें",
                "बेहतर पहुंच या पार्किंग विकल्पों वाले वेन्यू की तलाश करें",
                "लागत बचत के लिए सह-कार्य स्थानों या सामुदायिक केंद्रों का पता लगाएं"
            ],
            'timing_adjustment': [
                "संघर्षों से बचने के लिए इवेंट को अलग समय स्लॉट में स्थानांतरित करें",
                "इवेंट को कई छोटे सत्रों में विभाजित करने पर विचार करें",
                "अपने लक्षित दर्शकों के कार्यक्रम के अनुरूप अवधि को समायोजित करें"
            ],
            'budget_optimization': [
                "विक्रेता के उद्धरणों की समीक्षा करें और बेहतर दरों पर बातचीत करें",
                "सजावट और सामग्रियों के लिए DIY विकल्पों पर विचार करें",
                "लागत कम करने के लिए प्रायोजन या साझेदारी की तलाश करें"
            ],
            'content_improvement': [
                "सगाई बढ़ाने के लिए इंटरैक्टिव तत्व जोड़ें",
                "पूरे इवेंट में अधिक नेटवर्किंग के अवसर शामिल करें",
                "कार्यशालाओं या ब्रेकआउट सत्रों को जोड़ने पर विचार करें"
            ],
            'logistics_enhancement': [
                "पंजीकरण और चेक-इन प्रक्रिया में सुधार करें",
                "प्रतिभागियों के लिए बेहतर संकेत और मार्गदर्शन जोड़ें",
                "इवेंट से पहले प्रतिभागियों के साथ संचार में सुधार करें"
            ]
        },
        'mr': {
            'venue_change': [
                "तुमच्या गरजा पूर्ण करण्यासाठी चांगल्या व्हेन्यूच्या पर्यायांचा विचार करा",
                "चांगल्या प्रवेश किंवा पार्किंग पर्यायांसह व्हेन्यू शोधा",
                "खर्च वाचवण्यासाठी सह-कार्य स्थाने किंवा सामुदायिक केंद्रे शोधा"
            ],
            'timing_adjustment': [
                "संघर्ष टाळण्यासाठी इव्हेंटला वेगळ्या वेळेच्या स्लॉटमध्ये हलवा",
                "इव्हेंटला अनेक छोट्या सत्रांमध्ये विभाजित करण्याचा विचार करा",
                "तुमच्या लक्ष्य दर्शकांच्या वेळापत्रकाशी जुळण्यासाठी कालावधी समायोजित करा"
            ],
            'budget_optimization': [
                "विक्रेत्यांच्या किंमतींचे पुनरावलोकन करा आणि चांगल्या दरांवर बोलणे करा",
                "सजावट आणि सामग्रीसाठी DIY पर्यायांचा विचार करा",
                "खर्च कमी करण्यासाठी प्रायोजन किंवा भागीदारी शोधा"
            ],
            'content_improvement': [
                "सहभाग वाढवण्यासाठी परस्परसंवादी घटक जोडा",
                "संपूर्ण इव्हेंटमध्ये अधिक नेटवर्किंगच्या संधी समाविष्ट करा",
                "कार्यशाला किंवा ब्रेकआउट सत्रे जोडण्याचा विचार करा"
            ],
            'logistics_enhancement': [
                "नोंदणी आणि चेक-इन प्रक्रियेत सुधारणा करा",
                "सहभागींसाठी चांगले चिन्हे आणि मार्गदर्शन जोडा",
                "इव्हेंटपूर्वी सहभागींसोबत संवादात सुधारणा करा"
            ]
        }
    }
    
    # Get suggestions for the specified language
    lang_suggestions = suggestion_templates.get(language, suggestion_templates['en'])
    
    # Analyze user feedback to determine improvement areas
    feedback_lower = user_feedback.lower()
    suggestions = []
    
    if any(word in feedback_lower for word in ['venue', 'location', 'place', 'where']):
        suggestions.extend(lang_suggestions['venue_change'])
    
    if any(word in feedback_lower for word in ['time', 'schedule', 'timing', 'when']):
        suggestions.extend(lang_suggestions['timing_adjustment'])
    
    if any(word in feedback_lower for word in ['cost', 'budget', 'money', 'expensive']):
        suggestions.extend(lang_suggestions['budget_optimization'])
    
    if any(word in feedback_lower for word in ['content', 'program', 'activities', 'boring']):
        suggestions.extend(lang_suggestions['content_improvement'])
    
    if any(word in feedback_lower for word in ['logistics', 'organization', 'coordination', 'confusion']):
        suggestions.extend(lang_suggestions['logistics_enhancement'])
    
    # If no specific feedback areas identified, provide general improvement suggestions
    if not suggestions:
        suggestions = [
            lang_suggestions['content_improvement'][0],
            lang_suggestions['logistics_enhancement'][0],
            lang_suggestions['budget_optimization'][0]
        ]
    
    return {
        'event_title': event_data.get('title', 'Your Event'),
        'user_feedback': user_feedback,
        'suggestions': suggestions[:5],  # Return top 5 suggestions
        'next_steps': [
            "Review and prioritize the suggestions above",
            "Create a revised event plan incorporating feedback",
            "Test the new plan with a small group if possible",
            "Monitor and adjust based on results"
        ],
        'confidence_score': 0.85  # AI confidence in suggestions
    }

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("🚀 Starting Flask application...")
    print("📱 Website will be available at: http://localhost:5000")
    print("🔧 Admin panel at: http://localhost:5000/admin")
    print("📊 API endpoints available at: http://localhost:5000/api/")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
