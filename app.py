# from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
# from flask_sqlalchemy import SQLAlchemy
# from flask_mail import Mail, Message
# import random
# import string
# import re
# import os
# from datetime import datetime, date
# from werkzeug.utils import secure_filename
# import requests
# import json
# import speech_recognition as sr
# from pydub import AudioSegment
# import io
# from googletrans import Translator
# from functools import wraps
# from transformers import pipeline

# app = Flask(__name__)
# app.secret_key = 'supersecretkey'

# # Ensure instance folder exists
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# db_folder = os.path.join(BASE_DIR, 'instance')
# os.makedirs(db_folder, exist_ok=True)

# db_path = os.path.join(db_folder, 'users.db')
# app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db = SQLAlchemy(app)

# # Mail config
# app.config['MAIL_SERVER'] = 'smtp.gmail.com'
# app.config['MAIL_PORT'] = 587
# app.config['MAIL_USE_TLS'] = True
# app.config['MAIL_USERNAME'] = 'hariviki7895@gmail.com'
# app.config['MAIL_PASSWORD'] = 'kmvwrwphnjsfamtu'
# app.config['MAIL_DEFAULT_SENDER'] = 'javafabhost2021@gmail.com'
# mail = Mail(app)

# # File upload config
# UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads', 'proofs')
# AUDIO_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads', 'audio')
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# os.makedirs(AUDIO_UPLOAD_FOLDER, exist_ok=True)
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['AUDIO_UPLOAD_FOLDER'] = AUDIO_UPLOAD_FOLDER
# ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
# ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'm4a', 'ogg'}

# # Gemini API Config
# GEMINI_API_KEY = "AIzaSyCg2J2y0dTTpC4kuFTNrgfy9nOeZy1EtTg"
# GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

# # Improved Zero-Shot Classifier for Priority Analysis
# print("Loading high-accuracy zero-shot classifier...")
# zero_shot_classifier = None
# try:
#     zero_shot_classifier = pipeline(
#         "zero-shot-classification",
#         model="MoritzLaurer/deberta-v3-large-zeroshot-v2.0"
#     )
#     print("✅ Zero-shot classifier loaded successfully!")
# except Exception as e:
#     print(f"⚠️ Zero-shot classifier could not be loaded: {e}")
#     zero_shot_classifier = None

# # Speech Recognition
# recognizer = sr.Recognizer()
# translator = Translator()

# # ---------------- Database Models ----------------
# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     full_name = db.Column(db.String(100), nullable=False)
#     age = db.Column(db.Integer, nullable=False)
#     phone = db.Column(db.String(15), nullable=False)
#     aadhaar = db.Column(db.String(20), nullable=False)
#     email = db.Column(db.String(100), unique=True, nullable=False)
#     house_no = db.Column(db.String(20), nullable=False)
#     ward_no = db.Column(db.String(20), nullable=False)
#     area = db.Column(db.String(50), nullable=False)
#     city = db.Column(db.String(50), nullable=False)
#     password = db.Column(db.String(50), nullable=False)

# class Complaint(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
#     complaint_text = db.Column(db.Text, nullable=False)
#     complaint_type = db.Column(db.String(50), nullable=False)
#     language = db.Column(db.String(20))
#     audio_file = db.Column(db.String(200))
#     department = db.Column(db.String(100), nullable=False)
#     status = db.Column(db.String(20), default='Pending')
#     proof_image = db.Column(db.String(200))
#     landmark = db.Column(db.String(200))
#     complaint_date = db.Column(db.String(20))
#     area = db.Column(db.String(50))
#     district = db.Column(db.String(50))
#     ward_no = db.Column(db.String(20))
#     priority_score = db.Column(db.Float, default=0.0)
#     priority_level = db.Column(db.String(20), default='Low')
#     is_urgent = db.Column(db.Boolean, default=False)
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     user = db.relationship('User', backref=db.backref('complaints', lazy=True))

# class Officer(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(100), nullable=False)
#     department = db.Column(db.String(100), nullable=False)
#     phone = db.Column(db.String(15), nullable=False)

# # ---------------- Login Required Decorator ----------------
# def login_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if 'user_id' not in session:
#             flash('Please login first!', 'warning')
#             return redirect(url_for('login'))
#         return f(*args, **kwargs)
#     return decorated_function

# def admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if not session.get('admin'):
#             flash('Admin access required!', 'warning')
#             return redirect(url_for('admin_login'))
#         return f(*args, **kwargs)
#     return decorated_function

# # ---------------- Helper Functions ----------------
# def is_valid_email(email):
#     return re.match(r"[^@]+@[^@]+\.[^@]+", email)

# def is_valid_phone(phone):
#     return re.match(r"^\d{10}$", phone)

# def is_valid_aadhaar(aadhaar):
#     return re.match(r"^\d{12}$", aadhaar)

# def allowed_file(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# def allowed_audio_file(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AUDIO_EXTENSIONS

# def convert_audio_format(audio_data, target_format='wav'):
#     """Convert audio to WAV format for speech recognition"""
#     try:
#         audio = AudioSegment.from_file(io.BytesIO(audio_data))
#         wav_io = io.BytesIO()
#         audio.export(wav_io, format='wav')
#         return wav_io.getvalue()
#     except Exception as e:
#         print(f"Audio conversion error: {e}")
#         return None

# def transcribe_audio(audio_data, language='en-US'):
#     """Transcribe audio using Google Speech Recognition"""
#     try:
#         wav_data = convert_audio_format(audio_data)
#         if not wav_data:
#             return None, "Audio conversion failed"

#         audio_file = sr.AudioFile(io.BytesIO(wav_data))
#         with audio_file as source:
#             audio = recognizer.record(source)
        
#         lang_map = {
#             'ta-IN': 'ta-IN',
#             'en-US': 'en-US',
#             'hi-IN': 'hi-IN'
#         }
        
#         transcript = recognizer.recognize_google(audio, language=lang_map.get(language, 'en-US'))
#         return transcript, None
        
#     except sr.UnknownValueError:
#         return None, "Could not understand the audio"
#     except sr.RequestError as e:
#         return None, f"Speech recognition error: {e}"
#     except Exception as e:
#         return None, f"Transcription error: {e}"

# def translate_text(text, target_lang):
#     """Translate text to target language"""
#     try:
#         translation = translator.translate(text, dest=target_lang)
#         return translation.text
#     except Exception as e:
#         print(f"Translation error: {e}")
#         return None

# def get_multi_language_transcripts(original_text, original_language):
#     """Generate transcripts in multiple languages"""
#     transcripts = {
#         'original': original_text,
#         'tamil': None,
#         'hindi': None,
#         'english': None
#     }
    
#     try:
#         lang_map = {
#             'ta-IN': 'ta',
#             'hi-IN': 'hi',
#             'en-US': 'en'
#         }
        
#         original_lang_code = lang_map.get(original_language, 'en')
        
#         if original_lang_code != 'ta':
#             transcripts['tamil'] = translate_text(original_text, 'ta')
#         else:
#             transcripts['tamil'] = original_text
            
#         if original_lang_code != 'hi':
#             transcripts['hindi'] = translate_text(original_text, 'hi')
#         else:
#             transcripts['hindi'] = original_text
            
#         if original_lang_code != 'en':
#             transcripts['english'] = translate_text(original_text, 'en')
#         else:
#             transcripts['english'] = original_text
            
#     except Exception as e:
#         print(f"Multi-language translation error: {e}")
    
#     return transcripts

# # ---------------- Pure Zero-Shot Priority Analysis ----------------
# def analyze_complaint_priority(complaint_text):
#     """
#     Pure zero-shot complaint priority analysis using BERT model only
#     Returns: priority_score (0-1), priority_level (High/Medium/Low), is_urgent (bool)
#     """
#     if not zero_shot_classifier or not complaint_text:
#         return 0.0, 'Low', False
    
#     try:
#         # Define priority levels for classification
#         candidate_labels = ["High", "Medium", "Low"]
        
#         # Classify the complaint using zero-shot (BERT model only)
#         result = zero_shot_classifier(complaint_text, candidate_labels)
        
#         # Get the predicted level and score
#         predicted_level = result["labels"][0]
#         priority_score = result["scores"][0]
        
#         # Determine urgency based purely on model prediction
#         if predicted_level == "High" and priority_score >= 0.7:
#             is_urgent = True
#         else:
#             is_urgent = False
        
#         print(f"🔍 Zero-Shot Priority Analysis:")
#         print(f"   Predicted Level: {predicted_level}")
#         print(f"   Confidence Score: {priority_score:.4f}")
#         print(f"   Urgent: {is_urgent}")
        
#         return priority_score, predicted_level, is_urgent
        
#     except Exception as e:
#         print(f"❌ Zero-shot classification error: {e}")
#         return 0.0, 'Low', False

# # ---------------- Enhanced Gemini AI Function ----------------
# def gemini_analyze_complaint(complaint_text):
#     try:
#         prompt = f"""
#         You are a government AI assistant. Analyze the following citizen complaint and
#         classify it into exactly one department name from this list:

#         - Roads & Transport
#         - Electricity
#         - Water Supply
#         - Drainage & Sanitation
#         - Gas / Fire Safety
#         - Environment
#         - Waste Management
#         - General

#         Use "General" only if the complaint doesn't clearly fit into any other category.

#         Complaint: "{complaint_text}"

#         Respond with ONLY the department name from the list above.
#         """
#         payload = {"contents": [{"parts": [{"text": prompt}]}]}
#         headers = {'Content-Type': 'application/json'}
#         response = requests.post(GEMINI_API_URL, json=payload, headers=headers, timeout=30)

#         if response.status_code == 200:
#             result = response.json()
#             if 'candidates' in result and len(result['candidates']) > 0:
#                 department = result['candidates'][0]['content']['parts'][0]['text'].strip()
#                 for dept in DEPARTMENTS.keys():
#                     if dept.lower() in department.lower():
#                         return dept
#                 return "General"
#         return "General"
#     except Exception as e:
#         print(f"Gemini AI error: {e}")
#         return "General"

# # ---------------- Routes ----------------
# @app.route('/')
# def index():
#     return render_template('index.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         email = request.form['email']
#         password = request.form['password']
        
#         user = User.query.filter_by(email=email, password=password).first()
#         if user:
#             session['user_id'] = user.id
#             session['user_name'] = user.full_name
#             flash('Login successful!', 'success')
#             return redirect(url_for('dashboard'))
#         else:
#             flash('Invalid email or password!', 'danger')
    
#     return render_template('user_login.html')

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         full_name = request.form['full_name']
#         age = request.form['age']
#         phone = request.form['phone']
#         aadhaar = request.form['aadhaar']
#         email = request.form['email']
#         house_no = request.form['house_no']
#         ward_no = request.form['ward_no']
#         area = request.form['area']
#         city = request.form['city']
#         password = request.form['password']
#         confirm_password = request.form['confirm_password']

#         if password != confirm_password:
#             flash('Passwords do not match!', 'danger')
#             return render_template('user_register.html', districts=districts)
#         if not is_valid_email(email):
#             flash('Invalid email format!', 'danger')
#             return render_template('user_register.html', districts=districts)
#         if not is_valid_phone(phone):
#             flash('Invalid phone number! Must be 10 digits.', 'danger')
#             return render_template('user_register.html', districts=districts)
#         if not is_valid_aadhaar(aadhaar):
#             flash('Invalid Aadhaar number! Must be 12 digits.', 'danger')
#             return render_template('user_register.html', districts=districts)
#         if User.query.filter_by(email=email).first():
#             flash('Email already registered!', 'danger')
#             return render_template('user_register.html', districts=districts)

#         otp = ''.join(random.choices(string.digits, k=6))
#         otp_store[email] = {
#             'otp': otp,
#             'user_data': {
#                 'full_name': full_name,
#                 'age': age,
#                 'phone': phone,
#                 'aadhaar': aadhaar,
#                 'email': email,
#                 'house_no': house_no,
#                 'ward_no': ward_no,
#                 'area': area,
#                 'city': city,
#                 'password': password
#             }
#         }

#         try:
#             msg = Message(subject="OTP Verification for Registration",
#                           recipients=[email])
#             msg.body = f"Your OTP for registration is: {otp}"
#             mail.send(msg)
#         except Exception as e:
#             flash(f"Failed to send OTP: {e}", "danger")
#             return render_template('user_register.html', districts=districts)

#         flash('OTP sent to your email. Please verify.', 'info')
#         return redirect(url_for('verify_otp', email=email))

#     return render_template('user_register.html', districts=districts)

# @app.route('/verify_otp', methods=['GET', 'POST'])
# def verify_otp():
#     email = request.args.get('email')
#     if not email or email not in otp_store:
#         flash('Invalid request or OTP expired!', 'danger')
#         return redirect(url_for('register'))

#     if request.method == 'POST':
#         entered_otp = request.form['otp']
#         if entered_otp == otp_store[email]['otp']:
#             data = otp_store[email]['user_data']
#             new_user = User(**data)
#             db.session.add(new_user)
#             db.session.commit()

#             otp_store.pop(email, None)

#             flash('Registration successful! Please login.', 'success')
#             return redirect(url_for('login'))
#         else:
#             flash('Incorrect OTP. Please try again.', 'danger')
#             return render_template('verify_otp.html', email=email)

#     return render_template('verify_otp.html', email=email)

# @app.route('/dashboard')
# @login_required
# def dashboard():
#     user = User.query.get(session['user_id'])
#     complaints = Complaint.query.filter_by(user_id=user.id).order_by(Complaint.created_at.desc()).all()
#     return render_template('user_dashboard.html', user=user, complaints=complaints, today=date.today().isoformat(), districts=districts)

# @app.route('/complaint_history')
# @login_required
# def complaint_history():
#     user_complaints = Complaint.query.filter_by(user_id=session['user_id'])\
#         .order_by(Complaint.created_at.desc())\
#         .all()
#     return render_template('complaint_history.html', complaints=user_complaints)

# @app.route('/transcribe_audio', methods=['POST'])
# @login_required
# def transcribe_audio_route():
#     try:
#         if 'audio' not in request.files:
#             return jsonify({'success': False, 'message': 'No audio file provided'})

#         audio_file = request.files['audio']
#         language = request.form.get('language', 'en-US')
#         multi_language = request.form.get('multi_language', 'false').lower() == 'true'

#         if audio_file.filename == '':
#             return jsonify({'success': False, 'message': 'No audio file selected'})

#         audio_data = audio_file.read()
#         transcript, error = transcribe_audio(audio_data, language)
        
#         if transcript:
#             if multi_language:
#                 transcripts = get_multi_language_transcripts(transcript, language)
#                 return jsonify({
#                     'success': True, 
#                     'transcript': transcripts,
#                     'language': language
#                 })
#             else:
#                 return jsonify({
#                     'success': True, 
#                     'transcript': transcript,
#                     'language': language
#                 })
#         else:
#             return jsonify({
#                 'success': False, 
#                 'message': error or 'Transcription failed'
#             })

#     except Exception as e:
#         print(f"Transcription route error: {e}")
#         return jsonify({'success': False, 'message': 'Server error during transcription'})

# # ---------------- Enhanced Submit Complaint with Zero-Shot Classification ----------------
# @app.route('/submit_complaint', methods=['POST'])
# @login_required
# def submit_complaint():
#     user_id = session.get('user_id')
#     user = User.query.get(user_id)

#     complaint_text = request.form.get('complaint_text', '')
#     complaint_type = request.form.get('complaint_type', 'text')
#     language = request.form.get('language', '')
#     landmark = request.form.get('landmark', '')
#     area = request.form.get('area', '')
#     district = request.form.get('district', '')
#     complaint_date = request.form.get('complaint_date', '')

#     # ========== DUPLICATE COMPLAINT CHECK ==========
#     existing_complaint = Complaint.query.filter(
#         Complaint.area == area,
#         Complaint.ward_no == user.ward_no,
#         Complaint.complaint_text.ilike(f"%{complaint_text[:50]}%"),
#         Complaint.status.in_(['Pending', 'In Progress'])
#     ).first()

#     if existing_complaint:
#         return jsonify({
#             'success': False, 
#             'message': f'Similar complaint already exists! (Complaint ID: #{existing_complaint.id})'
#         })

#     # Validate required fields
#     if not complaint_text.strip():
#         return jsonify({'success': False, 'message': 'Please provide complaint details'})
#     if not landmark:
#         return jsonify({'success': False, 'message': 'Landmark is required'})
#     if not area:
#         return jsonify({'success': False, 'message': 'Area name is required'})
#     if not district:
#         return jsonify({'success': False, 'message': 'District is required'})
#     if not complaint_date:
#         return jsonify({'success': False, 'message': 'Complaint date is required'})

#     # Handle audio file upload
#     audio_file = None
#     if 'audio_blob' in request.files:
#         file = request.files['audio_blob']
#         if file and file.filename != '':
#             filename = secure_filename(f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav")
#             file.save(os.path.join(app.config['AUDIO_UPLOAD_FOLDER'], filename))
#             audio_file = filename

#     if not audio_file and 'audio_file' in request.files:
#         file = request.files['audio_file']
#         if file and file.filename != '' and allowed_audio_file(file.filename):
#             filename = secure_filename(f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
#             file.save(os.path.join(app.config['AUDIO_UPLOAD_FOLDER'], filename))
#             audio_file = filename

#     # If complaint text is empty but we have audio, try to transcribe it
#     if not complaint_text.strip() and audio_file:
#         try:
#             with open(os.path.join(app.config['AUDIO_UPLOAD_FOLDER'], audio_file), 'rb') as f:
#                 audio_data = f.read()
#             transcript, error = transcribe_audio(audio_data, language)
#             if transcript:
#                 complaint_text = transcript
#         except Exception as e:
#             print(f"Auto-transcription failed: {e}")

#     # ========== PURE ZERO-SHOT PRIORITY ANALYSIS ==========
#     priority_score, priority_level, is_urgent = analyze_complaint_priority(complaint_text)
    
#     # Additional priority boost for repeated complaints in same area (only this rule remains)
#     recent_complaints_count = Complaint.query.filter(
#         Complaint.area == area,
#         Complaint.ward_no == user.ward_no,
#         Complaint.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
#     ).count()
    
#     # Increase priority if multiple complaints from same area (only non-AI rule)
#     if recent_complaints_count >= 2:
#         priority_score = min(1.0, priority_score + 0.2)
#         if priority_score >= 0.7:
#             priority_level = 'High'
#             is_urgent = True

#     # Analyze complaint with Gemini AI for department classification
#     department = gemini_analyze_complaint(complaint_text)

#     # Handle proof image upload (required)
#     proof_image = None
#     if 'proof_image' in request.files:
#         file = request.files['proof_image']
#         if file and file.filename != '' and allowed_file(file.filename):
#             filename = secure_filename(f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
#             file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
#             proof_image = filename

#     if not proof_image:
#         return jsonify({'success': False, 'message': 'Proof image is required'})

#     # Create new complaint with priority analysis
#     new_complaint = Complaint(
#         user_id=user_id,
#         complaint_text=complaint_text,
#         complaint_type=complaint_type,
#         language=language,
#         department=department,
#         landmark=landmark,
#         area=area,
#         district=district,
#         ward_no=user.ward_no,
#         complaint_date=complaint_date,
#         proof_image=proof_image,
#         audio_file=audio_file,
#         priority_score=priority_score,
#         priority_level=priority_level,
#         is_urgent=is_urgent
#     )
    
#     db.session.add(new_complaint)
#     db.session.commit()

#     # Send urgent notification if needed
#     if is_urgent:
#         try:
#             msg = Message(
#                 subject=f"🚨 URGENT: High Priority Complaint #{new_complaint.id}",
#                 recipients=[ADMIN_EMAIL]
#             )
#             msg.body = f"""
#             URGENT COMPLAINT ALERT!
            
#             Complaint ID: #{new_complaint.id}
#             User: {user.full_name}
#             Area: {area}, Ward: {user.ward_no}
#             Department: {department}
#             Priority Level: {priority_level}
#             Priority Score: {priority_score:.2f}
#             Repeated Complaints in Area: {recent_complaints_count + 1}
            
#             Complaint: {complaint_text[:200]}...
            
#             Please take immediate action!
#             """
#             mail.send(msg)
#         except Exception as e:
#             print(f"Urgent notification email failed: {e}")

#     return jsonify({
#         'success': True, 
#         'message': 'Complaint submitted successfully!', 
#         'department': department,
#         'priority_level': priority_level,
#         'is_urgent': is_urgent,
#         'complaint_id': new_complaint.id
#     })

# # ---------------- Admin Routes with Priority Sorting ----------------
# @app.route('/admin_login', methods=['GET', 'POST'])
# def admin_login():
#     if request.method == 'POST':
#         if request.form['username'] == 'admin' and request.form['password'] == '123':
#             session['admin'] = True
#             return redirect(url_for('admin_dashboard'))
#         else:
#             flash('Invalid admin credentials!', 'danger')
#     return render_template('admin_login.html')

# @app.route('/admin_dashboard')
# @admin_required
# def admin_dashboard():
#     complaints_count = {d: Complaint.query.filter_by(department=d).count() for d in DEPARTMENTS.keys()}
#     total = Complaint.query.count()
#     pending = Complaint.query.filter_by(status='Pending').count()
    
#     # Get urgent complaints count
#     urgent_count = Complaint.query.filter_by(is_urgent=True, status='Pending').count()
    
#     departments = list(DEPARTMENTS.keys())
    
#     return render_template('admin_dashboard.html', 
#                          complaints_count=complaints_count, 
#                          total_complaints=total, 
#                          pending_complaints=pending,
#                          urgent_count=urgent_count,
#                          departments=departments,
#                          Complaint=Complaint,
#                          today=date.today())

# @app.route('/admin_complaints/<path:department>')
# @admin_required
# def admin_complaints(department):
#     if department == 'all':
#         # Enhanced sorting: 1. Urgent first, 2. High priority, 3. Priority score, 4. Newest
#         complaints = Complaint.query.order_by(
#             Complaint.is_urgent.desc(),
#             Complaint.priority_level.desc(),
#             Complaint.priority_score.desc(),
#             Complaint.created_at.desc()
#         ).all()
#     elif department == 'urgent':
#         # Show only urgent complaints across all departments
#         complaints = Complaint.query.filter_by(is_urgent=True, status='Pending')\
#             .order_by(Complaint.priority_score.desc(), Complaint.created_at.desc())\
#             .all()
#         department = "Urgent Priority"
#     else:
#         # Enhanced sorting within department
#         complaints = Complaint.query.filter_by(department=department)\
#             .order_by(
#                 Complaint.is_urgent.desc(),
#                 Complaint.priority_level.desc(),
#                 Complaint.priority_score.desc(),
#                 Complaint.created_at.desc()
#             )\
#             .all()
    
#     return render_template('admin_complaints.html', 
#                          complaints=complaints, 
#                          department=department,
#                          today=date.today())

# @app.route('/update_complaint_status', methods=['POST'])
# @admin_required
# def update_complaint_status():
#     data = request.get_json()
#     complaint_id = data.get('complaint_id')
#     new_status = data.get('status')

#     complaint = Complaint.query.get(complaint_id)
#     if complaint:
#         old_status = complaint.status
#         complaint.status = new_status
#         db.session.commit()

#         # Send email notification to user
#         try:
#             msg = Message(
#                 subject=f"Complaint #{complaint.id} Status Update",
#                 recipients=[complaint.user.email]
#             )
#             msg.body = f"Dear {complaint.user.full_name},\n\nYour complaint with ID #{complaint.id} has been updated from '{old_status}' to '{new_status}'.\n\nThank you."
#             if complaint.proof_image:
#                 with app.open_resource(os.path.join(app.config['UPLOAD_FOLDER'], complaint.proof_image)) as img:
#                     msg.attach(complaint.proof_image, "image/png", img.read())
#             mail.send(msg)
#         except Exception as e:
#             print(f"Email sending failed: {e}")

#         return jsonify({'success': True, 'message': 'Status updated successfully'})
#     return jsonify({'success': False, 'message': 'Complaint not found'})

# @app.route('/logout')
# def logout():
#     session.clear()
#     flash('Logged out successfully!', 'success')
#     return redirect(url_for('index'))

# # ---------------- Constants ----------------
# districts = [
#     "Ariyalur", "Chengalpattu", "Chennai", "Coimbatore", "Cuddalore",
#     "Dharmapuri", "Dindigul", "Erode", "Kallakurichi", "Kancheepuram",
#     "Karur", "Krishnagiri", "Madurai", "Nagapattinam", "Namakkal",
#     "Nilgiris", "Perambalur", "Pudukkottai", "Ramanathapuram", "Ranipet",
#     "Salem", "Sivaganga", "Tenkasi", "Thanjavur", "Theni",
#     "Thoothukudi", "Tiruchirappalli", "Tirunelveli", "Tirupattur",
#     "Tiruppur", "Tiruvallur", "Tiruvannamalai", "Tiruvarur", "Vellore",
#     "Viluppuram", "Virudhunagar", "Kanyakumari"
# ]

# DEPARTMENTS = {
#     "Roads & Transport": "Roads, potholes, traffic, public transport, street lights, accidents",
#     "Electricity": "Power cuts, electrical faults, transformer problems, electrical safety",
#     "Water Supply": "Water shortage, water quality, pipeline leaks, tap water issues",
#     "Drainage & Sanitation": "Sewage overflow, clogged drains, sanitation issues, drainage problems",
#     "Gas / Fire Safety": "Gas leaks, fire hazards, cylinder safety, emergency rescue",
#     "Environment": "Air pollution, noise pollution, tree cutting, environmental damage",
#     "Waste Management": "Garbage collection, trash disposal, cleaning issues, waste accumulation",
#     "General": "Other complaints that don't fit specific categories"
# }

# ADMIN_EMAIL = "admin@municipality.com"  # Change to actual admin email

# otp_store = {}

# # ---------------- Main ----------------
# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
#         print("✅ Database tables created successfully!")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
import random
import string
import re
import os
from datetime import datetime, date, timedelta
from werkzeug.utils import secure_filename
import requests
import json
import speech_recognition as sr
from pydub import AudioSegment
import io
from googletrans import Translator
from functools import wraps
from transformers import pipeline
from sqlalchemy import and_, or_

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# Ensure instance folder exists
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_folder = os.path.join(BASE_DIR, 'instance')
os.makedirs(db_folder, exist_ok=True)

db_path = os.path.join(db_folder, 'users.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Mail config
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'hariviki7895@gmail.com'
app.config['MAIL_PASSWORD'] = 'kmvwrwphnjsfamtu'
app.config['MAIL_DEFAULT_SENDER'] = 'javafabhost2021@gmail.com'
mail = Mail(app)

# File upload config
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads', 'proofs')
AUDIO_UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads', 'audio')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AUDIO_UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['AUDIO_UPLOAD_FOLDER'] = AUDIO_UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'm4a', 'ogg'}

# Gemini API Config
GEMINI_API_KEY = "AIzaSyCg2J2y0dTTpC4kuFTNrgfy9nOeZy1EtTg"
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

# Improved Zero-Shot Classifier for Priority Analysis
# print("Loading high-accuracy zero-shot classifier...")
zero_shot_classifier = None
try:
    zero_shot_classifier = pipeline(
        "zero-shot-classification",
        model="MoritzLaurer/deberta-v3-large-zeroshot-v2.0"
    )
    print("✅ Zero-shot classifier loaded successfully!")
except Exception as e:
    print(f"⚠️ Zero-shot classifier could not be loaded: {e}")
    zero_shot_classifier = None

# Speech Recognition
recognizer = sr.Recognizer()
translator = Translator()

# ---------------- Database Models ----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    aadhaar = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    house_no = db.Column(db.String(20), nullable=False)
    ward_no = db.Column(db.String(20), nullable=False)
    area = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(50), nullable=False)

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    complaint_text = db.Column(db.Text, nullable=False)
    complaint_type = db.Column(db.String(50), nullable=False)
    language = db.Column(db.String(20))
    audio_file = db.Column(db.String(200))
    department = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default='Pending')
    proof_image = db.Column(db.String(200))
    landmark = db.Column(db.String(200))
    complaint_date = db.Column(db.String(20))
    area = db.Column(db.String(50))
    district = db.Column(db.String(50))
    ward_no = db.Column(db.String(20))
    priority_score = db.Column(db.Float, default=0.0)
    priority_level = db.Column(db.String(20), default='Low')
    is_urgent = db.Column(db.Boolean, default=False)
    parent_complaint_id = db.Column(db.Integer, db.ForeignKey('complaint.id'), nullable=True)
    is_duplicate = db.Column(db.Boolean, default=False)
    duplicate_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref=db.backref('complaints', lazy=True))
    parent = db.relationship('Complaint', remote_side=[id], backref='duplicates')

class Officer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)

# ---------------- Login Required Decorator ----------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin'):
            flash('Admin access required!', 'warning')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ---------------- Helper Functions ----------------
def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def is_valid_phone(phone):
    return re.match(r"^\d{10}$", phone)

def is_valid_aadhaar(aadhaar):
    return re.match(r"^\d{12}$", aadhaar)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_audio_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AUDIO_EXTENSIONS

def convert_audio_format(audio_data, target_format='wav'):
    """Convert audio to WAV format for speech recognition"""
    try:
        audio = AudioSegment.from_file(io.BytesIO(audio_data))
        wav_io = io.BytesIO()
        audio.export(wav_io, format='wav')
        return wav_io.getvalue()
    except Exception as e:
        print(f"Audio conversion error: {e}")
        return None

def transcribe_audio(audio_data, language='en-US'):
    """Transcribe audio using Google Speech Recognition"""
    try:
        wav_data = convert_audio_format(audio_data)
        if not wav_data:
            return None, "Audio conversion failed"

        audio_file = sr.AudioFile(io.BytesIO(wav_data))
        with audio_file as source:
            audio = recognizer.record(source)
        
        lang_map = {
            'ta-IN': 'ta-IN',
            'en-US': 'en-US',
            'hi-IN': 'hi-IN'
        }
        
        transcript = recognizer.recognize_google(audio, language=lang_map.get(language, 'en-US'))
        return transcript, None
        
    except sr.UnknownValueError:
        return None, "Could not understand the audio"
    except sr.RequestError as e:
        return None, f"Speech recognition error: {e}"
    except Exception as e:
        return None, f"Transcription error: {e}"

def translate_text(text, target_lang):
    """Translate text to target language"""
    try:
        translation = translator.translate(text, dest=target_lang)
        return translation.text
    except Exception as e:
        print(f"Translation error: {e}")
        return None

def get_multi_language_transcripts(original_text, original_language):
    """Generate transcripts in multiple languages"""
    transcripts = {
        'original': original_text,
        'tamil': None,
        'hindi': None,
        'english': None
    }
    
    try:
        lang_map = {
            'ta-IN': 'ta',
            'hi-IN': 'hi',
            'en-US': 'en'
        }
        
        original_lang_code = lang_map.get(original_language, 'en')
        
        if original_lang_code != 'ta':
            transcripts['tamil'] = translate_text(original_text, 'ta')
        else:
            transcripts['tamil'] = original_text
            
        if original_lang_code != 'hi':
            transcripts['hindi'] = translate_text(original_text, 'hi')
        else:
            transcripts['hindi'] = original_text
            
        if original_lang_code != 'en':
            transcripts['english'] = translate_text(original_text, 'en')
        else:
            transcripts['english'] = original_text
            
    except Exception as e:
        print(f"Multi-language translation error: {e}")
    
    return transcripts

# ---------------- Enhanced Duplicate Complaint Detection ----------------
def find_similar_complaint(complaint_text, area, ward_no, district, user_id):
    """
    Find similar complaints in the same area, ward, and district
    Returns the parent complaint if found, None otherwise
    """
    try:
        # Check for complaints in the same area, ward, and district within last 30 days
        time_threshold = datetime.utcnow() - timedelta(days=30)
        
        similar_complaints = Complaint.query.filter(
            Complaint.area == area,
            Complaint.ward_no == ward_no,
            Complaint.district == district,
            Complaint.created_at >= time_threshold,
            Complaint.is_duplicate == False,  # Only check parent complaints
            or_(
                Complaint.complaint_text.ilike(f"%{complaint_text[:50]}%"),
                Complaint.complaint_text.ilike(f"%{complaint_text[-50:]}%")
            )
        ).order_by(Complaint.priority_score.desc()).first()
        
        return similar_complaints
        
    except Exception as e:
        print(f"Error finding similar complaint: {e}")
        return None

# ---------------- Pure Zero-Shot Priority Analysis ----------------
def analyze_complaint_priority(complaint_text, is_duplicate=False, duplicate_count=0):
    """
    Enhanced priority analysis with duplicate consideration
    """
    if not zero_shot_classifier or not complaint_text:
        base_score = 0.0
        priority_level = 'Low'
    else:
        try:
            candidate_labels = ["High", "Medium", "Low"]
            result = zero_shot_classifier(complaint_text, candidate_labels)
            predicted_level = result["labels"][0]
            base_score = result["scores"][0]
            priority_level = predicted_level
        except Exception as e:
            print(f"Zero-shot classification error: {e}")
            base_score = 0.0
            priority_level = 'Low'
    
    # Boost priority for duplicates
    if is_duplicate:
        base_score = min(1.0, base_score + 0.3)
        if duplicate_count >= 2:
            base_score = min(1.0, base_score + 0.2)
    
    # Determine urgency
    is_urgent = (base_score >= 0.7 and priority_level == "High") or duplicate_count >= 3
    
    # Adjust priority level based on final score
    if base_score >= 0.7:
        priority_level = "High"
    elif base_score >= 0.4:
        priority_level = "Medium"
    else:
        priority_level = "Low"
    
    print(f"🔍 Priority Analysis:")
    print(f"   Base Score: {base_score:.4f}")
    print(f"   Priority Level: {priority_level}")
    print(f"   Is Duplicate: {is_duplicate}")
    print(f"   Duplicate Count: {duplicate_count}")
    print(f"   Is Urgent: {is_urgent}")
    
    return base_score, priority_level, is_urgent

# ---------------- Enhanced Gemini AI Function ----------------
def gemini_analyze_complaint(complaint_text):
    try:
        prompt = f"""
        You are a government AI assistant. Analyze the following citizen complaint and
        classify it into exactly one department name from this list:

        - Roads & Transport
        - Electricity
        - Water Supply
        - Drainage & Sanitation
        - Gas / Fire Safety
        - Environment
        - Waste Management
        - General

        Use "General" only if the complaint doesn't clearly fit into any other category.

        Complaint: "{complaint_text}"

        Respond with ONLY the department name from the list above.
        """
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        headers = {'Content-Type': 'application/json'}
        response = requests.post(GEMINI_API_URL, json=payload, headers=headers, timeout=30)

        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                department = result['candidates'][0]['content']['parts'][0]['text'].strip()
                for dept in DEPARTMENTS.keys():
                    if dept.lower() in department.lower():
                        return dept
                return "General"
        return "General"
    except Exception as e:
        print(f"Gemini AI error: {e}")
        return "General"

# ---------------- Routes ----------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            session['user_name'] = user.full_name
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!', 'danger')
    
    return render_template('user_login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        age = request.form['age']
        phone = request.form['phone']
        aadhaar = request.form['aadhaar']
        email = request.form['email']
        house_no = request.form['house_no']
        ward_no = request.form['ward_no']
        area = request.form['area']
        city = request.form['city']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('user_register.html', districts=districts)
        if not is_valid_email(email):
            flash('Invalid email format!', 'danger')
            return render_template('user_register.html', districts=districts)
        if not is_valid_phone(phone):
            flash('Invalid phone number! Must be 10 digits.', 'danger')
            return render_template('user_register.html', districts=districts)
        if not is_valid_aadhaar(aadhaar):
            flash('Invalid Aadhaar number! Must be 12 digits.', 'danger')
            return render_template('user_register.html', districts=districts)
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return render_template('user_register.html', districts=districts)

        otp = ''.join(random.choices(string.digits, k=6))
        otp_store[email] = {
            'otp': otp,
            'user_data': {
                'full_name': full_name,
                'age': age,
                'phone': phone,
                'aadhaar': aadhaar,
                'email': email,
                'house_no': house_no,
                'ward_no': ward_no,
                'area': area,
                'city': city,
                'password': password
            }
        }

        try:
            msg = Message(subject="OTP Verification for Registration",
                          recipients=[email])
            msg.body = f"Your OTP for registration is: {otp}"
            mail.send(msg)
        except Exception as e:
            flash(f"Failed to send OTP: {e}", "danger")
            return render_template('user_register.html', districts=districts)

        flash('OTP sent to your email. Please verify.', 'info')
        return redirect(url_for('verify_otp', email=email))

    return render_template('user_register.html', districts=districts)

@app.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp():
    email = request.args.get('email')
    if not email or email not in otp_store:
        flash('Invalid request or OTP expired!', 'danger')
        return redirect(url_for('register'))

    if request.method == 'POST':
        entered_otp = request.form['otp']
        if entered_otp == otp_store[email]['otp']:
            data = otp_store[email]['user_data']
            new_user = User(**data)
            db.session.add(new_user)
            db.session.commit()

            otp_store.pop(email, None)

            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Incorrect OTP. Please try again.', 'danger')
            return render_template('verify_otp.html', email=email)

    return render_template('verify_otp.html', email=email)

@app.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    complaints = Complaint.query.filter_by(user_id=user.id).order_by(Complaint.created_at.desc()).all()
    return render_template('user_dashboard.html', user=user, complaints=complaints, today=date.today().isoformat(), districts=districts)

@app.route('/complaint_history')
@login_required
def complaint_history():
    user_complaints = Complaint.query.filter_by(user_id=session['user_id'])\
        .order_by(Complaint.created_at.desc())\
        .all()
    return render_template('complaint_history.html', complaints=user_complaints)

@app.route('/transcribe_audio', methods=['POST'])
@login_required
def transcribe_audio_route():
    try:
        if 'audio' not in request.files:
            return jsonify({'success': False, 'message': 'No audio file provided'})

        audio_file = request.files['audio']
        language = request.form.get('language', 'en-US')
        multi_language = request.form.get('multi_language', 'false').lower() == 'true'

        if audio_file.filename == '':
            return jsonify({'success': False, 'message': 'No audio file selected'})

        audio_data = audio_file.read()
        transcript, error = transcribe_audio(audio_data, language)
        
        if transcript:
            if multi_language:
                transcripts = get_multi_language_transcripts(transcript, language)
                return jsonify({
                    'success': True, 
                    'transcript': transcripts,
                    'language': language
                })
            else:
                return jsonify({
                    'success': True, 
                    'transcript': transcript,
                    'language': language
                })
        else:
            return jsonify({
                'success': False, 
                'message': error or 'Transcription failed'
            })

    except Exception as e:
        print(f"Transcription route error: {e}")
        return jsonify({'success': False, 'message': 'Server error during transcription'})

# ---------------- Enhanced Submit Complaint with Duplicate Detection ----------------
@app.route('/submit_complaint', methods=['POST'])
@login_required
def submit_complaint():
    user_id = session.get('user_id')
    user = User.query.get(user_id)

    complaint_text = request.form.get('complaint_text', '')
    complaint_type = request.form.get('complaint_type', 'text')
    language = request.form.get('language', '')
    landmark = request.form.get('landmark', '')
    area = request.form.get('area', '')
    district = request.form.get('district', '')
    complaint_date = request.form.get('complaint_date', '')

    # Validate required fields
    if not complaint_text.strip():
        return jsonify({'success': False, 'message': 'Please provide complaint details'})
    if not landmark:
        return jsonify({'success': False, 'message': 'Landmark is required'})
    if not area:
        return jsonify({'success': False, 'message': 'Area name is required'})
    if not district:
        return jsonify({'success': False, 'message': 'District is required'})
    if not complaint_date:
        return jsonify({'success': False, 'message': 'Complaint date is required'})

    # ========== DUPLICATE COMPLAINT DETECTION ==========
    parent_complaint = find_similar_complaint(complaint_text, area, user.ward_no, district, user_id)
    is_duplicate = parent_complaint is not None
    parent_complaint_id = parent_complaint.id if parent_complaint else None
    
    if is_duplicate:
        # Update duplicate count for parent complaint
        parent_complaint.duplicate_count += 1
        
        # Recalculate priority for parent complaint
        new_score, new_level, new_urgent = analyze_complaint_priority(
            parent_complaint.complaint_text, 
            True, 
            parent_complaint.duplicate_count
        )
        parent_complaint.priority_score = new_score
        parent_complaint.priority_level = new_level
        parent_complaint.is_urgent = new_urgent

    # Handle audio file upload
    audio_file = None
    if 'audio_blob' in request.files:
        file = request.files['audio_blob']
        if file and file.filename != '':
            filename = secure_filename(f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav")
            file.save(os.path.join(app.config['AUDIO_UPLOAD_FOLDER'], filename))
            audio_file = filename

    if not audio_file and 'audio_file' in request.files:
        file = request.files['audio_file']
        if file and file.filename != '' and allowed_audio_file(file.filename):
            filename = secure_filename(f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            file.save(os.path.join(app.config['AUDIO_UPLOAD_FOLDER'], filename))
            audio_file = filename

    # If complaint text is empty but we have audio, try to transcribe it
    if not complaint_text.strip() and audio_file:
        try:
            with open(os.path.join(app.config['AUDIO_UPLOAD_FOLDER'], audio_file), 'rb') as f:
                audio_data = f.read()
            transcript, error = transcribe_audio(audio_data, language)
            if transcript:
                complaint_text = transcript
        except Exception as e:
            print(f"Auto-transcription failed: {e}")

    # Analyze complaint with Gemini AI for department classification
    department = gemini_analyze_complaint(complaint_text)

    # Handle proof image upload (required)
    proof_image = None
    if 'proof_image' in request.files:
        file = request.files['proof_image']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            proof_image = filename

    if not proof_image:
        return jsonify({'success': False, 'message': 'Proof image is required'})

    # ========== PRIORITY ANALYSIS ==========
    duplicate_count = parent_complaint.duplicate_count + 1 if is_duplicate else 0
    priority_score, priority_level, is_urgent = analyze_complaint_priority(
        complaint_text, is_duplicate, duplicate_count
    )

    # Create new complaint
    new_complaint = Complaint(
        user_id=user_id,
        complaint_text=complaint_text,
        complaint_type=complaint_type,
        language=language,
        department=department,
        landmark=landmark,
        area=area,
        district=district,
        ward_no=user.ward_no,
        complaint_date=complaint_date,
        proof_image=proof_image,
        audio_file=audio_file,
        priority_score=priority_score,
        priority_level=priority_level,
        is_urgent=is_urgent,
        parent_complaint_id=parent_complaint_id,
        is_duplicate=is_duplicate,
        duplicate_count=0  # Only parent complaints track duplicates
    )
    
    db.session.add(new_complaint)
    db.session.commit()

    # Send notifications
    try:
        if is_duplicate:
            # Notify admin about duplicate complaint
            msg = Message(
                subject=f"🔄 DUPLICATE: Complaint #{new_complaint.id} added to #{parent_complaint.id}",
                recipients=[ADMIN_EMAIL]
            )
            msg.body = f"""
            DUPLICATE COMPLAINT IDENTIFIED!
            
            New Complaint ID: #{new_complaint.id}
            Parent Complaint ID: #{parent_complaint.id}
            User: {user.full_name}
            Area: {area}, Ward: {user.ward_no}, District: {district}
            Department: {department}
            
            Duplicate Count: {parent_complaint.duplicate_count}
            Updated Priority: {parent_complaint.priority_level} (Score: {parent_complaint.priority_score:.2f})
            
            Complaint: {complaint_text[:200]}...
            """
            mail.send(msg)
        elif is_urgent:
            # Notify admin about urgent complaint
            msg = Message(
                subject=f"🚨 URGENT: High Priority Complaint #{new_complaint.id}",
                recipients=[ADMIN_EMAIL]
            )
            msg.body = f"""
            URGENT COMPLAINT ALERT!
            
            Complaint ID: #{new_complaint.id}
            User: {user.full_name}
            Area: {area}, Ward: {user.ward_no}, District: {district}
            Department: {department}
            Priority Level: {priority_level}
            Priority Score: {priority_score:.2f}
            
            Complaint: {complaint_text[:200]}...
            
            Please take immediate action!
            """
            mail.send(msg)
    except Exception as e:
        print(f"Notification email failed: {e}")

    response_data = {
        'success': True, 
        'message': 'Complaint submitted successfully!', 
        'department': department,
        'priority_level': priority_level,
        'is_urgent': is_urgent,
        'complaint_id': new_complaint.id
    }
    
    if is_duplicate:
        response_data['message'] = f'Complaint submitted and linked to existing complaint #{parent_complaint.id}'
        response_data['parent_complaint_id'] = parent_complaint.id

    return jsonify(response_data)

# ---------------- Enhanced Admin Routes with Priority Sorting ----------------
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == 'admin' and request.form['password'] == '123':
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials!', 'danger')
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    complaints_count = {d: Complaint.query.filter_by(department=d).count() for d in DEPARTMENTS.keys()}
    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status='Pending').count()
    
    # Get urgent complaints count (only parent complaints)
    urgent_count = Complaint.query.filter_by(is_urgent=True, status='Pending', is_duplicate=False).count()
    
    # Get duplicate complaints count
    duplicate_count = Complaint.query.filter_by(is_duplicate=True).count()
    
    departments = list(DEPARTMENTS.keys())
    
    return render_template('admin_dashboard.html', 
                         complaints_count=complaints_count, 
                         total_complaints=total, 
                         pending_complaints=pending,
                         urgent_count=urgent_count,
                         duplicate_count=duplicate_count,
                         departments=departments,
                         Complaint=Complaint,
                         today=date.today())

@app.route('/admin_complaints/<path:department>')
@admin_required
def admin_complaints(department):
    if department == 'all':
        # Enhanced priority sorting: 1. Urgent first, 2. High priority, 3. Priority score, 4. Parent complaints first
        complaints = Complaint.query.filter_by(is_duplicate=False)\
            .order_by(
                Complaint.is_urgent.desc(),
                Complaint.priority_level.desc(),
                Complaint.priority_score.desc(),
                Complaint.duplicate_count.desc(),
                Complaint.created_at.desc()
            ).all()
    elif department == 'urgent':
        # Show only urgent parent complaints
        complaints = Complaint.query.filter_by(is_urgent=True, status='Pending', is_duplicate=False)\
            .order_by(Complaint.priority_score.desc(), Complaint.duplicate_count.desc(), Complaint.created_at.desc())\
            .all()
        department = "Urgent Priority"
    elif department == 'duplicates':
        # Show complaints with duplicates
        complaints = Complaint.query.filter(Complaint.duplicate_count > 0, Complaint.is_duplicate == False)\
            .order_by(Complaint.duplicate_count.desc(), Complaint.priority_score.desc())\
            .all()
        department = "Complaints with Duplicates"
    else:
        # Enhanced sorting within department
        complaints = Complaint.query.filter_by(department=department, is_duplicate=False)\
            .order_by(
                Complaint.is_urgent.desc(),
                Complaint.priority_level.desc(),
                Complaint.priority_score.desc(),
                Complaint.duplicate_count.desc(),
                Complaint.created_at.desc()
            )\
            .all()
    
    return render_template('admin_complaints.html', 
                         complaints=complaints, 
                         department=department,
                         today=date.today())

@app.route('/get_complaint_details/<int:complaint_id>')
@admin_required
def get_complaint_details(complaint_id):
    """Get complaint details including duplicates"""
    complaint = Complaint.query.get_or_404(complaint_id)
    
    # Get all duplicates for this complaint
    duplicates = Complaint.query.filter_by(parent_complaint_id=complaint_id)\
        .order_by(Complaint.created_at.desc())\
        .all()
    
    return jsonify({
        'complaint': {
            'id': complaint.id,
            'text': complaint.complaint_text,
            'department': complaint.department,
            'status': complaint.status,
            'priority_level': complaint.priority_level,
            'priority_score': complaint.priority_score,
            'is_urgent': complaint.is_urgent,
            'duplicate_count': complaint.duplicate_count,
            'created_at': complaint.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'user_name': complaint.user.full_name,
            'user_contact': f"{complaint.user.email} | {complaint.user.phone}",
            'location': f"{complaint.area}, Ward {complaint.ward_no}, {complaint.district}",
            'landmark': complaint.landmark
        },
        'duplicates': [
            {
                'id': dup.id,
                'user_name': dup.user.full_name,
                'created_at': dup.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'status': dup.status
            } for dup in duplicates
        ]
    })

@app.route('/update_complaint_status', methods=['POST'])
@admin_required
def update_complaint_status():
    data = request.get_json()
    complaint_id = data.get('complaint_id')
    new_status = data.get('status')

    complaint = Complaint.query.get(complaint_id)
    if complaint:
        old_status = complaint.status
        complaint.status = new_status
        
        # If this is a parent complaint, also update all duplicates
        if complaint.duplicate_count > 0:
            duplicates = Complaint.query.filter_by(parent_complaint_id=complaint_id).all()
            for duplicate in duplicates:
                duplicate.status = new_status
        
        db.session.commit()

        # Send email notification to user
        try:
            msg = Message(
                subject=f"Complaint #{complaint.id} Status Update",
                recipients=[complaint.user.email]
            )
            msg.body = f"Dear {complaint.user.full_name},\n\nYour complaint with ID #{complaint.id} has been updated from '{old_status}' to '{new_status}'.\n\nThank you."
            if complaint.proof_image:
                with app.open_resource(os.path.join(app.config['UPLOAD_FOLDER'], complaint.proof_image)) as img:
                    msg.attach(complaint.proof_image, "image/png", img.read())
            mail.send(msg)
        except Exception as e:
            print(f"Email sending failed: {e}")

        return jsonify({'success': True, 'message': 'Status updated successfully'})
    return jsonify({'success': False, 'message': 'Complaint not found'})

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

# ---------------- Constants ----------------
districts = [
    "Ariyalur", "Chengalpattu", "Chennai", "Coimbatore", "Cuddalore",
    "Dharmapuri", "Dindigul", "Erode", "Kallakurichi", "Kancheepuram",
    "Karur", "Krishnagiri", "Madurai", "Nagapattinam", "Namakkal",
    "Nilgiris", "Perambalur", "Pudukkottai", "Ramanathapuram", "Ranipet",
    "Salem", "Sivaganga", "Tenkasi", "Thanjavur", "Theni",
    "Thoothukudi", "Tiruchirappalli", "Tirunelveli", "Tirupattur",
    "Tiruppur", "Tiruvallur", "Tiruvannamalai", "Tiruvarur", "Vellore",
    "Viluppuram", "Virudhunagar", "Kanyakumari"
]

DEPARTMENTS = {
    "Roads & Transport": "Roads, potholes, traffic, public transport, street lights, accidents",
    "Electricity": "Power cuts, electrical faults, transformer problems, electrical safety",
    "Water Supply": "Water shortage, water quality, pipeline leaks, tap water issues",
    "Drainage & Sanitation": "Sewage overflow, clogged drains, sanitation issues, drainage problems",
    "Gas / Fire Safety": "Gas leaks, fire hazards, cylinder safety, emergency rescue",
    "Environment": "Air pollution, noise pollution, tree cutting, environmental damage",
    "Waste Management": "Garbage collection, trash disposal, cleaning issues, waste accumulation",
    "General": "Other complaints that don't fit specific categories"
}

ADMIN_EMAIL = "admin@municipality.com"  # Change to actual admin email

otp_store = {}

# ---------------- Main ----------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Database tables created successfully!")
        print("🔍 Features enabled:")
        print("   - Priority-based complaint sorting")
        print("   - Duplicate complaint detection")
        print("   - Automatic priority escalation")
        print("   - Admin notifications for duplicates")
    
    app.run(debug=True, host='0.0.0.0', port=5000)