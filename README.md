# Smart Grievance Categorization & Prioritization System

A web-based public complaint portal built with Flask that automatically categorizes and prioritizes citizen grievances using NLP/Transformers, supporting text and voice-based complaint submissions.

## Key Features
- *Citizen Portal:* User registration with OTP verification, complaint submission (text/voice), proof uploads, and real-time complaint tracking.
- *AI Categorization & Prioritization:* Uses Hugging Face transformers to classify complaints and detect urgency/duplicates.
- *Admin Dashboard:* Dedicated admin interface to review, manage, and resolve prioritized complaints.

## Tech Stack
- *Backend:* Python, Flask, Flask-SQLAlchemy, Flask-Mail
- *AI & Audio Processing:* Hugging Face Transformers, PyTorch, SpeechRecognition, Pydub, Googletrans
- *Frontend:* HTML, CSS, JavaScript

## Installation & Setup
1. Clone the repository:
   bash
   git clone https://github.com
   cd Smart-Grievance-Categorization-Prioritization-System
   
2. Install the required dependencies:
   bash
   pip install flask flask-sqlalchemy flask-mail requests SpeechRecognition pydub googletrans==4.0.0-rc1 transformers torch
   
3. Run the application:
   bash
   python app.py
   
4. Open http://127.0.0 in your browser.