from flask import Flask, render_template, request, session, redirect, url_for, jsonify
import pickle
import joblib
import tweepy
import os
from datetime import datetime
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your_secret_key_here')  # Change this in production

def load_models():
    """Load pre-trained models and vectorizers"""
    try:
        # Try loading with joblib first (recommended for sklearn models)
        try:
            english_model = joblib.load('models/English_model.pkl')
            english_vectorizer = joblib.load('models/English_vectorizer.pkl')
            arabic_model = joblib.load('models/Arabic_model.pkl')
            arabic_vectorizer = joblib.load('models/Arabic_vectorizer.pkl')
            print("✅ Models loaded successfully with joblib")
        except Exception as joblib_error:
            print(f"Joblib loading failed: {joblib_error}")
            # Fallback to pickle
            with open('models/English_model.pkl', 'rb') as f:
                english_model = pickle.load(f)
            with open('models/English_vectorizer.pkl', 'rb') as f:  
                english_vectorizer = pickle.load(f)
            with open('models/Arabic_model.pkl', 'rb') as f:
                arabic_model = pickle.load(f)
            with open('models/Arabic_vectorizer.pkl', 'rb') as f:
                arabic_vectorizer = pickle.load(f)
            print("✅ Models loaded successfully with pickle")
        
        return {
            'english': {'model': english_model, 'vectorizer': english_vectorizer},
            'arabic': {'model': arabic_model, 'vectorizer': arabic_vectorizer}
        }
    except Exception as e:
        print(f"Error loading models: {e}")
        return None

# Global models dictionary - will be loaded on startup
MODELS = None

def load_models():
    """Load pre-trained models and vectorizers"""
    global MODELS
    try:
        print("Loading models...")
        # Try loading with joblib first (recommended for sklearn models)
        try:
            english_model = joblib.load('models/English_model.pkl')
            english_vectorizer = joblib.load('models/English_vectorizer.pkl')
            arabic_model = joblib.load('models/Arabic_model.pkl')
            arabic_vectorizer = joblib.load('models/Arabic_vectorizer.pkl')
            print("✅ Models loaded successfully with joblib")
        except Exception as joblib_error:
            print(f"Joblib loading failed: {joblib_error}")
            # Fallback to pickle
            with open('models/English_model.pkl', 'rb') as f:
                english_model = pickle.load(f)
            with open('models/English_vectorizer.pkl', 'rb') as f:  
                english_vectorizer = pickle.load(f)
            with open('models/Arabic_model.pkl', 'rb') as f:
                arabic_model = pickle.load(f)
            with open('models/Arabic_vectorizer.pkl', 'rb') as f:
                arabic_vectorizer = pickle.load(f)
            print("✅ Models loaded successfully with pickle")
        
        MODELS = {
            'english': {'model': english_model, 'vectorizer': english_vectorizer},
            'arabic': {'model': arabic_model, 'vectorizer': arabic_vectorizer}
        }
        
        # Test models to make sure they work
        test_english = "I am happy"
        test_arabic = "أنا سعيد"
        
        try:
            eng_vec = MODELS['english']['vectorizer'].transform([test_english])
            eng_pred = MODELS['english']['model'].predict(eng_vec)
            ar_vec = MODELS['arabic']['vectorizer'].transform([test_arabic])
            ar_pred = MODELS['arabic']['model'].predict(ar_vec)
            print("✅ Models tested successfully")
        except Exception as test_error:
            print(f"⚠️ Model test failed: {test_error}")
        
        return MODELS
    except Exception as e:
        print(f"❌ Error loading models: {e}")
        import traceback
        traceback.print_exc()
        return None

# Twitter API configuration (you'll need to set these)
TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN', 'demo_mode')

print(f"🔍 Twitter Bearer Token Debug:")
print(f"   Length: {len(TWITTER_BEARER_TOKEN) if TWITTER_BEARER_TOKEN else 0}")
print(f"   First 30 chars: {TWITTER_BEARER_TOKEN[:30] if TWITTER_BEARER_TOKEN else 'None'}")
print(f"   Is demo mode: {TWITTER_BEARER_TOKEN == 'demo_mode'}")

def get_twitter_client():
    """Initialize Twitter API client"""
    if TWITTER_BEARER_TOKEN == 'demo_mode' or TWITTER_BEARER_TOKEN == 'demo_mode_no_twitter_api':
        return None
    try:
        client = tweepy.Client(bearer_token=TWITTER_BEARER_TOKEN)
        return client
    except Exception as e:
        print(f"Error initializing Twitter client: {e}")
        return None

def preprocess_text(text):
    """Clean and preprocess text for analysis"""
    # Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    # Remove mentions and hashtags
    text = re.sub(r'@\w+|#\w+', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def enhance_depression_keywords(text, language):
    """Enhance text by converting patterns that models don't recognize well"""
    
    if language == 'arabic':
        # Replace patterns that don't work well with patterns that work better
        replacements = {
            'أنا حزين': 'أشعر بالحزن الشديد',
            'أنا مكتئب': 'أشعر بالاكتئاب الشديد', 
            'أنا تعبان': 'أشعر بالتعب الشديد',
            'أنا زعلان': 'أشعر بالحزن والضيق',
            'أنا مش كويس': 'أشعر بالحزن وعدم الراحة',
            'مش كويس': 'أشعر بالحزن',
            'تعبان': 'أشعر بالتعب والإرهاق',
            'زعلان': 'أشعر بالحزن والضيق',
            'مضايق': 'أشعر بالضيق والحزن',
            'حزين جداً': 'أشعر بالحزن الشديد',
            'مكتئب جداً': 'أشعر بالاكتئاب الشديد'
        }
        
        enhanced_text = text
        for original, replacement in replacements.items():
            enhanced_text = enhanced_text.replace(original, replacement)
        
        # If still contains problematic patterns, add emphasis
        depression_keywords = ['حزين', 'مكتئب', 'تعب', 'وحيد', 'يأس']
        for keyword in depression_keywords:
            if keyword in enhanced_text and 'أشعر' not in enhanced_text:
                enhanced_text = f"أشعر بال{keyword} الشديد. {enhanced_text}"
                break
                
    elif language == 'english':
        replacements = {
            'I am sad': 'I feel very sad and depressed',
            'I am depressed': 'I feel severely depressed and hopeless',
            'I am tired': 'I feel exhausted and have no energy',
            'I am lonely': 'I feel very lonely and isolated',
            'I feel bad': 'I feel sad and depressed',
            'not good': 'I feel sad and hopeless'
        }
        
        enhanced_text = text
        for original, replacement in replacements.items():
            if original.lower() in enhanced_text.lower():
                enhanced_text = enhanced_text.replace(original, replacement)
    
    return enhanced_text

def reload_models_if_needed():
    """Reload models if they're not working"""
    global MODELS
    if not MODELS:
        print("Models not loaded, reloading...")
        MODELS = load_models()
    return MODELS is not None

def analyze_text(text, language):
    """Analyze text using the appropriate ML model"""
    print(f"=== Analyze Text Debug ===")
    print(f"Language: {language}")
    print(f"Text length: {len(text) if text else 0}")
    print(f"Text preview: {text[:200] if text else 'None'}...")
    print(f"MODELS available: {MODELS is not None}")
    print(f"Available languages: {list(MODELS.keys()) if MODELS else 'None'}")    
    # Try to reload models if they're not loaded
    if not MODELS:
        print("Models not loaded, attempting to reload...")
        if not reload_models_if_needed():
            return {'error': 'AI models not available'}
    
    if not text or not text.strip():
        print("Empty or None text provided")
        return {'error': 'No text provided for analysis'}
        
    if language not in MODELS:
        print(f"Language {language} not available in models")
        return {'error': f'Language {language} not supported'}
    
    try:
        # Clean text
        cleaned_text = preprocess_text(text)
        print(f"Cleaned text length: {len(cleaned_text)}")
        print(f"Cleaned text preview: {cleaned_text[:200]}...")
        
        # Enhance depression keywords for better detection
        enhanced_text = enhance_depression_keywords(cleaned_text, language)
        print(f"Enhanced text: {enhanced_text[:200]}...")
        
        if not enhanced_text.strip():
            print("Text became empty after processing, using fallback")
            enhanced_text = "No meaningful content detected for analysis"
        
        # Get model and vectorizer
        model_data = MODELS[language]
        if not model_data or 'model' not in model_data or 'vectorizer' not in model_data:
            print(f"Invalid model data for language {language}")
            return {'error': f'Invalid model configuration for {language}'}
            
        model = model_data['model']
        vectorizer = model_data['vectorizer']
        
        print(f"Model type: {type(model)}")
        print(f"Vectorizer type: {type(vectorizer)}")
        
        # Vectorize enhanced text
        try:
            text_vector = vectorizer.transform([enhanced_text])
            print(f"Text vectorized successfully, shape: {text_vector.shape}")
        except Exception as vec_error:
            print(f"Vectorization error: {vec_error}")
            return {'error': f'Text vectorization failed: {str(vec_error)}'}
        
        # Make prediction
        try:
            prediction = model.predict(text_vector)[0]
            probabilities = model.predict_proba(text_vector)[0]
            confidence = probabilities.max()
            
            print(f"Prediction: {prediction}")
            print(f"Probabilities: {probabilities}")
            print(f"Confidence: {confidence}")
            
            result = {
                'prediction': int(prediction),
                'confidence': float(confidence),
                'is_depressed': bool(prediction == 1)
            }
            
            print(f"Final result: {result}")
            return result
            
        except Exception as pred_error:
            print(f"Prediction error: {pred_error}")
            return {'error': f'Prediction failed: {str(pred_error)}'}
        
    except Exception as e:
        print(f"General error in analyze_text: {str(e)}")
        import traceback
        traceback.print_exc()
        return {'error': f'Analysis failed: {str(e)}'}

def fetch_tweets(username):
    """Fetch recent tweets from a user"""
    client = get_twitter_client()
    if not client:
        # Demo mode - inform user that Twitter API is not configured
        return {
            'error': 'Twitter API not configured. Please use the manual text input below instead.',
            'demo_mode': True
        }
    
    try:
        # Get user by username
        user = client.get_user(username=username)
        if not user.data:
            return {'error': 'User not found'}
        
        user_id = user.data.id
        
        # Get recent tweets
        tweets = client.get_users_tweets(
            id=user_id,
            max_results=10,
            tweet_fields=['created_at', 'text']
        )
        
        if not tweets.data:
            return {'error': 'No tweets found'}
        
        tweet_texts = [tweet.text for tweet in tweets.data]
        return {'tweets': tweet_texts}
    
    except Exception as e:
        return {'error': f'Failed to fetch tweets: {str(e)}'}

def get_chatbot_questions(language):
    """Return 10 mental health questions based on language"""
    questions = {
        'english': [
            "How have you been feeling lately overall?",
            "Have you noticed any changes in your sleep patterns recently?",
            "How would you describe your energy levels during the day?",
            "Are you enjoying activities that you used to find pleasurable?",
            "How has your appetite been lately?",
            "Do you find it difficult to concentrate on daily tasks?",
            "How do you feel about your future prospects?",
            "Have you been feeling more irritable or anxious than usual?",
            "How connected do you feel to your friends and family?",
            "Is there anything specific that's been bothering you lately?"
        ],
        'arabic': [
            "كيف كان شعورك مؤخراً بشكل عام؟",
            "هل لاحظت أي تغييرات في أنماط نومك مؤخراً؟",
            "كيف تصف مستويات طاقتك خلال النهار؟",
            "هل ما زلت تستمتع بالأنشطة التي كنت تجدها ممتعة من قبل؟",
            "كيف كانت شهيتك للطعام مؤخراً؟",
            "هل تجد صعوبة في التركيز على المهام اليومية؟",
            "كيف تشعر حول آفاقك المستقبلية؟",
            "هل كنت تشعر بالانزعاج أو القلق أكثر من المعتاد؟",
            "ما مدى شعورك بالاتصال مع أصدقائك وعائلتك؟",
            "هل هناك شيء محدد يزعجك مؤخراً؟"
        ]
    }
    return questions.get(language, questions['english'])

@app.route('/')
def index():
    """Home page with language selection"""
    return render_template('index.html')

@app.route('/set_language', methods=['POST'])
def set_language():
    """Set user's preferred language"""
    language = request.form.get('language')
    if language in ['english', 'arabic']:
        session['language'] = language
        return redirect(url_for('dashboard'))
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard after language selection"""
    if 'language' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html', language=session['language'])

@app.route('/twitter_analysis')
def twitter_analysis():
    """Twitter analysis page"""
    if 'language' not in session:
        return redirect(url_for('index'))
    return render_template('twitter_analysis.html', language=session['language'])

@app.route('/analyze_twitter', methods=['POST'])
def analyze_twitter():
    """Analyze Twitter user's tweets"""
    if 'language' not in session:
        return jsonify({'error': 'Language not set'})
    
    username = request.form.get('username')
    if not username:
        return jsonify({'error': 'Username required'})
    
    # Fetch tweets
    tweet_result = fetch_tweets(username)
    if 'error' in tweet_result:
        return jsonify(tweet_result)
      # Analyze all tweets
    combined_text = ' '.join(tweet_result['tweets'])
    
    # Auto-detect the language of the tweets content
    detected_language = detect_text_language(combined_text)
    print(f"Detected language for tweets: {detected_language}")
    print(f"User selected language: {session['language']}")
    
    # Use the detected language for analysis instead of user's UI language
    analysis_result = analyze_text(combined_text, detected_language)
    
    if 'error' in analysis_result:
        return jsonify(analysis_result)
    
    # Store result in session
    session['analysis_result'] = analysis_result
    session['analysis_type'] = 'twitter'
    
    return jsonify({
        'success': True,
        'result': analysis_result,
        'tweet_count': len(tweet_result['tweets'])
    })

@app.route('/chatbot')
def chatbot():
    """Chatbot questionnaire page"""
    if 'language' not in session:
        return redirect(url_for('index'))
    
    questions = get_chatbot_questions(session['language'])
    session['questions'] = questions
    session['answers'] = []
    session['current_question'] = 0
    
    return render_template('chatbot.html', 
                         language=session['language'],
                         question=questions[0],
                         question_number=1,
                         total_questions=len(questions))

@app.route('/submit_answer', methods=['POST'])
def submit_answer():
    """Submit answer to current question"""
    try:
        print(f"=== Submit Answer Debug ===")
        print(f"Session keys: {list(session.keys())}")
        print(f"Form data: {dict(request.form)}")
        
        if 'language' not in session:
            print("Language not in session")
            return jsonify({'error': 'Language not set. Please restart from the beginning.'})
            
        if 'questions' not in session:
            print("Questions not in session")
            return jsonify({'error': 'Questions not found. Please restart from the beginning.'})
        
        answer = request.form.get('answer')
        if not answer or not answer.strip():
            print("No answer provided")
            return jsonify({'error': 'Answer required'})
        
        print(f"Received answer: {answer[:100]}...")  # Debug log
        
        # Initialize session data if missing
        if 'answers' not in session:
            session['answers'] = []
        if 'current_question' not in session:
            session['current_question'] = 0
        
        # Store answer
        session['answers'].append(answer.strip())
        session['current_question'] += 1
        
        print(f"Current question: {session['current_question']}, Total: {len(session['questions'])}")
        print(f"Answers so far: {len(session['answers'])}")
        
        # Mark session as modified to ensure it's saved
        session.modified = True
        
        # Check if all questions answered
        if session['current_question'] >= len(session['questions']):
            print("All questions answered, analyzing...")
            
            # Combine all answers
            combined_answers = ' '.join(session['answers'])
            print(f"Combined answers length: {len(combined_answers)}")
            
            if not combined_answers.strip():
                print("Empty combined answers")
                return jsonify({'error': 'No valid answers to analyze'})
            
            # Analyze the text
            analysis_result = analyze_text(combined_answers, session['language'])
            print(f"Analysis result: {analysis_result}")
            
            if not analysis_result or 'error' in analysis_result:
                error_msg = analysis_result.get('error', 'Unknown analysis error') if analysis_result else 'Analysis failed completely'
                print(f"Analysis error: {error_msg}")
                return jsonify({'error': f"Analysis failed: {error_msg}"})
            
            # Store result in session
            session['analysis_result'] = analysis_result
            session['analysis_type'] = 'chatbot'
            session.modified = True
            
            print("Analysis completed successfully")
            return jsonify({
                'completed': True,
                'result': analysis_result
            })
        
        # Return next question
        next_question = session['questions'][session['current_question']]
        return jsonify({
            'completed': False,
            'question': next_question,
            'question_number': session['current_question'] + 1,
            'total_questions': len(session['questions'])
        })
        
    except Exception as e:
        print(f"Error in submit_answer: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'})

@app.route('/results')
def results():
    """Display analysis results"""
    if 'language' not in session or 'analysis_result' not in session:
        return redirect(url_for('index'))
    
    result = session['analysis_result']
    analysis_type = session.get('analysis_type', 'unknown')
    
    return render_template('results.html', 
                         language=session['language'],
                         result=result,
                         analysis_type=analysis_type)

@app.route('/recommendations')
def recommendations():
    """Mental health recommendations page"""
    if 'language' not in session:
        return redirect(url_for('index'))
    
    language = session['language']
    
    # Mental health platforms by language
    platforms = {
        'english': [
            {
                'name': 'BetterHelp',
                'url': 'https://www.betterhelp.com',
                'description': 'Professional online counseling and therapy'
            },
            {
                'name': 'Talkspace',
                'url': 'https://www.talkspace.com',
                'description': 'Online therapy with licensed therapists'
            },
            {
                'name': 'NAMI',
                'url': 'https://www.nami.org',
                'description': 'National Alliance on Mental Illness - Support and resources'
            },
            {
                'name': 'Crisis Text Line',
                'url': 'https://www.crisistextline.org',
                'description': 'Free, 24/7 crisis counseling via text'
            }
        ],
        'arabic': [
            {
                'name': 'شيزلونج (Shezlong)',
                'url': 'https://www.shezlong.com',
                'description': 'منصة استشارات نفسية باللغة العربية'
            },
            {
                'name': 'خطوة (Takestep)',
                'url': 'https://takestep.com',
                'description': 'تطبيق الصحة النفسية والعلاج النفسي'
            },
            {
                'name': 'لبيه',
                'url': 'https://labayh.net',
                'description': 'منصة استشارات نفسية متخصصة'
            },
            {
                'name': 'نفسي',
                'url': 'https://nafsy.com',
                'description': 'خدمات الدعم النفسي والاستشارات'
            }
        ]
    }
    
    emergency_contacts = {
        'english': [
            {'name': 'National Suicide Prevention Lifeline', 'number': '988'},
            {'name': 'Crisis Text Line', 'number': 'Text HOME to 741741'},
            {'name': 'Emergency Services', 'number': '911'}
        ],
        'arabic': [
            {'name': 'خط المساعدة النفسية', 'number': '920033360'},
            {'name': 'الطوارئ', 'number': '911'},
            {'name': 'خط الأمان النفسي', 'number': '8002470000'}
        ]
    }
    
    return render_template('recommendations.html',
                         language=language,
                         platforms=platforms[language],
                         emergency_contacts=emergency_contacts[language])

def detect_text_language(text):
    """Detect if text is primarily Arabic or English"""
    # Count Arabic characters vs English characters
    arabic_chars = len(re.findall(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    
    # If more than 30% Arabic characters, consider it Arabic
    total_chars = arabic_chars + english_chars
    if total_chars == 0:
        return 'english'  # Default to English if no clear language
    
    arabic_ratio = arabic_chars / total_chars
    if arabic_ratio > 0.3:
        return 'arabic'
    else:
        return 'english'

if __name__ == '__main__':
    # Load models when starting the app
    MODELS = load_models()
    if not MODELS:
        print("❌ Failed to load models! Application may not work correctly.")
    else:
        print("🚀 Starting Flask application...")
    
    # Get port from environment variable for Docker compatibility
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
