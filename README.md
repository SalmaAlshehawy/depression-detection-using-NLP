# 🧠 Depression Detection Web App - Standalone Version

## 📋 وصف المشروع
تطبيق ويب لكشف علامات الاكتئاب باستخدام الذكاء الاصطناعي. يدعم اللغتين العربية والإنجليزية ويوفر طريقتين للتحليل:
- تحليل تغريدات تويتر
- استبيان تفاعلي ذكي

## ⚡ التشغيل السريع

### 🐳 باستخدام Docker (الأسهل):
```bash
# بناء الصورة
docker build -t depression-detector-standalone .

# تشغيل التطبيق
docker run -d -p 5000:5000 --name depression-app depression-detector-standalone

# فتح المتصفح على
# http://localhost:5000
```

### 🐍 باستخدام Python مباشرة:
```bash
# تثبيت المتطلبات
pip install -r requirements.txt

# تشغيل التطبيق
python app.py

# فتح المتصفح على
# http://localhost:5000
```

### 2. Set Up Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Get Twitter API credentials:
   - Go to [Twitter Developer Portal](https://developer.twitter.com/)
   - Create a new app
   - Get your Bearer Token
   - Add it to your `.env` file

3. Update your `.env` file:
   ```
   TWITTER_BEARER_TOKEN=your_actual_bearer_token
   FLASK_SECRET_KEY=your_secure_secret_key
   ```

### 3. Verify Model Files

Ensure these ML model files are in the project directory:
- `Arabic_model.pkl`
- `Arabic_vectorizer.pkl`  
- `English_model.pkl`
- `English_vectorizer.pkl`

### 4. Run the Application

```bash
python app.py
```

The app will be available at `http://localhost:5000`

## Project Structure

```
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── templates/                 # HTML templates
│   ├── base.html             # Base template
│   ├── index.html            # Home page
│   ├── dashboard.html        # Main dashboard
│   ├── twitter_analysis.html # Twitter analysis page
│   ├── chatbot.html          # Interactive questionnaire
│   ├── results.html          # Analysis results
│   └── recommendations.html  # Mental health resources
├── Arabic_model.pkl          # Arabic depression detection model
├── Arabic_vectorizer.pkl     # Arabic text vectorizer
├── English_model.pkl         # English depression detection model
└── English_vectorizer.pkl    # English text vectorizer
```

## How It Works

### Language Selection
Users first select their preferred language (Arabic or English), which determines:
- Interface language
- ML model selection
- Question language for chatbot
- Resource recommendations

### Twitter Analysis
1. User enters a Twitter username
2. App fetches recent tweets using Twitter API
3. Tweets are preprocessed and analyzed using appropriate ML model
4. Results show depression likelihood with confidence level

### Interactive Questionnaire
1. User answers 10 mental health questions
2. Responses are collected and combined
3. Text is analyzed using the selected language model
4. Final assessment is provided

### Results & Recommendations
- If depression signs are detected, users are redirected to resources page
- Professional platforms and emergency contacts are provided
- Self-care tips and warning signs are displayed

## API Endpoints

- `GET /` - Home page with language selection
- `POST /set_language` - Set user's preferred language
- `GET /dashboard` - Main dashboard
- `GET /twitter_analysis` - Twitter analysis interface
- `POST /analyze_twitter` - Process Twitter analysis
- `GET /chatbot` - Interactive questionnaire
- `POST /submit_answer` - Submit questionnaire answers
- `GET /results` - Display analysis results
- `GET /recommendations` - Mental health resources

## Mental Health Resources

### English Resources
- BetterHelp - Online therapy platform
- Talkspace - Professional counseling
- NAMI - Mental health support
- Crisis Text Line - 24/7 crisis support

### Arabic Resources
- شيزلونج (Shezlong) - Arabic counseling platform
- خطوة (Takestep) - Mental health app
- لبيه - Specialized counseling
- نفسي - Psychological support services

## Security & Privacy

- User data is not permanently stored
- Session-based temporary storage only
- No personal information is saved
- All analysis is done locally

## Important Disclaimers

⚠️ **This tool is for informational purposes only and should not replace professional medical advice.**

- Results are AI-generated and not medical diagnoses
- If experiencing severe symptoms, consult a healthcare professional
- Emergency contacts are provided for crisis situations
- The app is designed to encourage seeking professional help when needed

## Technical Notes

### Model Requirements
- Models should be scikit-learn compatible
- Vectorizers should handle the respective languages
- Both model and vectorizer must be pickled together

### Twitter API Limits
- Standard API allows 300 requests per 15-minute window
- Each user lookup counts as one request
- Tweet fetching is limited to recent tweets

### Supported Browsers
- Chrome/Chromium (recommended)
- Firefox
- Safari
- Edge

## Development

To run in development mode:

```bash
export FLASK_ENV=development  # On Windows: set FLASK_ENV=development
python app.py
```

## License

This project is intended for educational and research purposes. Please ensure compliance with local healthcare regulations when deploying.

## Support

For technical issues or questions about setup, please refer to the documentation or create an issue in the project repository.
