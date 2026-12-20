GlowGuide — AI-Assisted Skin Analysis & Personalized Skincare
<p align="center">
  <strong>A privacy-conscious skincare companion that combines classical computer vision, ingredient intelligence, and personalized routine generation.</strong>
</p><p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Flask-Web%20App-black?logo=flask" alt="Flask">
  <img src="https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv" alt="OpenCV">
  <img src="https://img.shields.io/badge/MediaPipe-Face%20Landmarks-blue" alt="MediaPipe">
  <img src="https://img.shields.io/badge/Tests-Pytest-brightgreen?logo=pytest" alt="Pytest">
  <img src="https://img.shields.io/badge/Status-Research%20%2F%20Prototype-orange" alt="Project status">
</p>Overview
GlowGuide is a local, CPU-friendly skincare analysis and recommendation web application. It combines facial-region analysis using computer vision with a skincare knowledge and product engine to help users explore cosmetic skin observations and build a personalized AM/PM routine.

Users can optionally submit a facial photo for image-based observations, or complete a questionnaire to receive a routine without photo analysis. The application can also scan ingredient labels, flag ingredient compatibility concerns, provide application guidance, and estimate routine cost based on its product data.
Important: GlowGuide is a cosmetic information prototype, not a medical device. Its image-derived scores are heuristic measurements and are not clinically validated. It cannot diagnose skin conditions or determine the medical cause of a skin concern.

Key Features
1. Facial Photo Analysis
- Accepts JPG, JPEG, PNG, and WebP images.
- Uses MediaPipe FaceMesh landmarks to define facial regions when available.
- Includes an OpenCV Haar-cascade fallback with approximate facial zones.
- Analyzes regions such as forehead, nose, cheeks, chin, and under-eye areas.
- Computes heuristic observations for redness, blemishes, pigmentation, texture, shine, fine lines, and dark circles.
- Returns photo-quality notes, region scores, confidence estimate, annotated overlay, and a heatmap visualization.
- Performs image analysis locally in the application process; uploaded photos are not stored by the application.
2. Personalized Skincare Routine
- Builds a cosmetic skin profile from questionnaire answers and optional image analysis.
- Generates morning (AM) and evening (PM) routine steps.
- Recommends ingredient categories based on reported concerns and profile information.
- Provides usage/application guidance, rationale, and treatment scheduling.
- Includes a weekly schedule for selected active ingredients.
- Adjusts recommendations for sensitivity, beginner experience, pregnancy-related ingredient exclusions, and other questionnaire conditions supported by the project logic.
3. Ingredient Label Scanner
- Accepts a text list of cosmetic ingredients.
- Identifies recognized ingredients from the local ingredient knowledge base.
- Helps users review ingredients and potential compatibility concerns.
4. Ingredient Compatibility Checks
- Flags selected ingredient combinations as avoid, caution, or other supported compatibility levels.
- Checks combinations in the generated plan and against ingredients detected in current product labels.
- Provides warnings intended to encourage cautious cosmetic use.
5. Product Suggestions & Budget Support
- Looks up products from the bundled product dataset.
- Supports country/currency-aware product selection logic.
- Presents selected products and alternatives where available.
- Estimates routine cost using the application's assumption that each product lasts approximately two months.
- Can attempt lower-cost substitutions when a supplied monthly budget is exceeded.
- Product prices are dataset-based estimates and are not guaranteed to be current retail prices.
6. Application Guidance & Climate Context
- Includes ingredient/product application instructions and layering guidance.
- Can incorporate city-based climate context into routine output when available.
7. Optional Acne Classification Checkpoint
- Supports an optional trained MobileNetV3-Small acne severity checkpoint.
- The model is not bundled with the source project.
- If a compatible .pt or .pth checkpoint is placed in the expected directory and PyTorch dependencies are installed, the application can attempt inference.
- This optional output is a research baseline and is not a clinical assessment.
8. Privacy & Request Safeguards
- Photo analysis requires explicit consent in the request.
- Uploaded photos are processed in memory and are not persisted by the app.
- Saved history stores scores and related routine/progress fields, not the original photo.
- API endpoints include basic per-IP request throttling.
- Image uploads are size-limited and validated for allowed extensions and readable image content.
Tech Stack
Component	Technology
Backend	Python, Flask
Computer vision	OpenCV
Facial landmarks	MediaPipe FaceMesh
Image handling	Pillow, NumPy
Frontend	HTML, CSS, JavaScript
Data	Local JSON ingredient and product datasets
Persistence	SQLite
Testing	Pytest
Optional model inference	PyTorch, Torchvision
Architecture
GlowGuide/
├── app.py                       # Flask application and HTTP API
├── core/
│   ├── skin_analysis.py         # Facial zones, image measurements, overlays, heatmaps
│   ├── skin_profile.py          # Skin profile construction
│   ├── ingredient_engine.py     # Ingredient selection and label scanning
│   ├── compatibility.py         # Ingredient combination checks
│   ├── routine_generator.py     # AM/PM plan and weekly schedule generation
│   ├── product_engine.py        # Product lookup, alternatives, prices and currency
│   ├── application_guide.py     # Application instructions and layering
│   ├── climate.py               # City/climate context
│   ├── knowledge.py             # Ingredient knowledge and active categories
│   ├── db.py                    # SQLite history persistence
│   └── __init__.py
├── data/
│   ├── ingredients.json          # Ingredient data
│   └── products.json             # Product catalog data
├── models/
│   └── acne_classifier/          # Optional compatible .pt/.pth checkpoint
├── static/
│   ├── app.js                    # Frontend behavior
│   └── style.css                 # Application styling
├── templates/
│   └── index.html                # Main web interface
├── tests/
│   └── test_core.py              # Core logic and API tests
├── requirements.txt
├── pytest.ini
└── README.md
Getting Started
Prerequisites
- Python 3.11 recommended (the existing project environment uses Python 3.11).
- pip
- A modern web browser
MediaPipe is pinned to version 0.10.14 because the project uses its FaceMesh API.
1. Clone the repository
git clone https://github.com/Moulya-Reddy/GlowGuide.git
cd GlowGuide
If your repository uses a different name, replace GlowGuide with the correct repository name.
2. Create and activate a virtual environment
macOS / Linux
python3.11 -m venv .venv
source .venv/bin/activate
Windows PowerShell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
4. Run the application
python app.py
Open the local application in your browser:
http://127.0.0.1:5000
Stop the development server with Ctrl+C.
Running Tests
Run the test suite from the project root:
python -m pytest
The included tests cover areas such as:
- Ingredient compatibility rules
- Budget-aware product selection
- Skin profile precedence
- Pregnancy-related retinol exclusion
- Sensitive-skin active ingredient limits
- Ingredient label scanning
- Routine application guidance
- Questionnaire-only plan generation
- Photo consent and invalid upload handling
- No-face image handling
- Main page rendering
API Reference
The Flask application exposes the following routes.
Method	Endpoint	Description
GET	/	Serves the main GlowGuide web interface
POST	/api/analyze	Accepts questionnaire fields and an optional consented photo; returns analysis and routine plan
POST	/api/label	Scans a submitted ingredient label
POST	/api/save	Saves user-consented scores and progress
GET	/api/history	Retrieves saved history for the browser device identifier
DELETE	/api/history	Deletes saved history associated with that identifier
POST /api/analyze
Submit questionnaire values as form fields. The concerns field may be repeated for multiple concerns. To include a photo, send it as a multipart file field named photo and include consent=on.

Example request using curl:
curl -X POST http://127.0.0.1:5000/api/analyze \
  -F "country=IN" \
  -F "budget=budget" \
  -F "skin_type=dry" \
  -F "concerns=acne" \
  -F "concerns=pigmentation"
The response contains:
- analysis: image analysis results, or null when no photo was supplied
- plan: profile, ingredients, compatibility issues, weekly schedule, AM/PM routine, budget estimate, climate context, and notes
POST /api/label
JSON request:
{
  "text": "Aqua, Glycerin, Niacinamide"
}
Returns recognized ingredient IDs and label scan information.
POST /api/save
Saving requires explicit consent and an overall score payload. The application stores score/history data rather than the original photo.
API Safety Limits
- Maximum upload size: 12 MB
- Minimum image dimension: 200 × 200 pixels
- Allowed photo extensions: JPG, JPEG, PNG, WebP
- Basic rate limit: 30 API requests per IP per minute
Data & Model Notes
- Ingredient knowledge and product catalog information are bundled in data/ingredients.json and data/products.json.
- Product selection and price conversion are handled by the local product engine.
- Price values and currency conversions should be treated as estimates unless independently verified.
- MediaPipe FaceMesh is used for detailed facial landmarks where available.
- The fallback face detector produces approximate regions and lower confidence.
- The optional acne classifier requires a compatible trained checkpoint that is not included in this repository.
Privacy
GlowGuide is designed to process facial photos without retaining them:
- Photo processing occurs in memory.
- The application does not save uploaded photo files to disk.
- Photo analysis requires the user to affirm consent.
- Progress history is saved only after separate consent and contains scores/progress data, not photos.
If deploying beyond localhost, review the database behavior, cookie configuration, logging, hosting environment, retention policy, and applicable privacy requirements before accepting real user data.
Limitations & Responsible Use
- Image scores are heuristic computer-vision measurements, not clinically validated skin assessments.
- Lighting, camera quality, image angle, makeup, and image characteristics can affect results.
- The fallback face-zone method is less precise than landmark-based analysis.
- Photo analysis cannot reliably determine hydration, skin type, or the cause of redness.
- Ingredient/product recommendations are informational and may not reflect every user's allergies, medical history, or sensitivities.
- Product prices, availability, and climate context may be incomplete or outdated.
- The optional acne classification model is not a diagnostic tool.
- Users with persistent, painful, severe, or worsening skin concerns should consult a qualified healthcare professional.
Future Improvements
Potential directions for further development:
- Improve validation and calibration of image-derived cosmetic observations.
- Expand ingredient/product datasets and freshness checks.
- Add stronger automated test coverage for image-analysis edge cases.
- Improve explainability and confidence presentation for computer-vision outputs.
- Add deployment configuration, monitoring, and security hardening.
- Explore validated ML approaches while maintaining privacy and responsible-use safeguards.
Related AI & Research Projects
Explore other projects from the author's GitHub portfolio:
- Facial Aging Using SAM
- Multi-Agent Drone Coordination using Deep Reinforcement Learning
- Agentic Task Assistant
- RivalIQ — AI-Powered NBA Strategy Assistant
- More repositories on GitHub
