# GlowGuide — AI-Assisted Skin Analysis & Personalized Skincare

A computer vision-based skincare analysis and personalized recommendation application combining facial image processing, ingredient intelligence, and skincare routine generation.

## Overview

GlowGuide is a Python-based skincare analysis and recommendation web application built using Flask, OpenCV, and MediaPipe.

The application combines facial-region analysis, skin profile construction, ingredient compatibility checks, and product recommendation logic to help users explore cosmetic skin observations and generate personalized morning (AM) and evening (PM) skincare routines.

Users can upload a facial image for computer vision-based observations or complete a questionnaire to receive recommendations without uploading a photo.

GlowGuide also supports ingredient label scanning, product suggestions, budget-aware routine generation, application guidance, progress tracking, and optional deep learning-based acne classification.

**Disclaimer:** GlowGuide is a cosmetic information prototype, not a medical device. Its image-derived scores are heuristic and not clinically validated. It cannot diagnose skin conditions or replace professional medical advice.

## Key Features

### Facial Skin Analysis

- Supports JPG, JPEG, PNG, and WebP image uploads.
- Uses MediaPipe FaceMesh for facial landmark detection and region identification.
- Includes an OpenCV Haar-cascade fallback for approximate facial region detection.
- Analyzes forehead, cheeks, nose, chin, and under-eye regions.
- Generates heuristic observations for redness, blemishes, pigmentation, texture, shine, fine lines, and dark circles.
- Provides regional scores, confidence estimates, photo-quality notes, annotated overlays, and heatmap visualizations.
- Processes facial images locally without storing the original uploaded photos.

### Personalized Skincare Routine Generation

- Builds personalized skin profiles using questionnaire responses and optional image analysis.
- Generates morning and evening skincare routines.
- Recommends ingredient categories based on reported skin concerns and profile information.
- Provides application instructions, ingredient rationale, and usage schedules.
- Generates weekly schedules for selected active ingredients.
- Incorporates sensitivity, beginner experience, and supported ingredient-exclusion conditions into recommendations.

### Ingredient Label Scanner

- Accepts cosmetic ingredient lists as text input.
- Identifies recognized ingredients using a local ingredient knowledge base.
- Helps users explore ingredient functions and potential compatibility concerns.
- Supports ingredient-level analysis of existing skincare products.

### Ingredient Compatibility Engine

- Checks selected ingredient combinations for compatibility concerns.
- Identifies combinations categorized as avoid, caution, or other supported compatibility levels.
- Evaluates ingredient combinations within generated skincare routines.
- Helps users identify potential conflicts between existing products and recommended ingredients.

### Product Recommendation and Budget Optimization

- Recommends products using a locally maintained product catalog.
- Supports country-aware product selection and currency handling.
- Provides alternative products when available.
- Estimates skincare routine costs based on product pricing and assumed usage duration.
- Attempts lower-cost substitutions when a specified monthly budget is exceeded.

### Application Guidance and Climate Context

- Provides skincare ingredient application instructions.
- Includes product layering guidance.
- Generates usage recommendations and active ingredient schedules.
- Supports city-based climate context when available.

### Optional Deep Learning Acne Classification

- Supports an optional MobileNetV3-Small acne severity classification checkpoint.
- Enables inference using a compatible trained PyTorch model.
- Supports `.pt` and `.pth` model checkpoint formats.
- Provides an optional experimental deep learning classification baseline.

The trained model checkpoint is not bundled with the repository. This classifier is experimental and is not a clinically validated diagnostic tool.

### Privacy and Security

- Requires explicit consent for facial image analysis.
- Processes uploaded images in memory without persisting original photos.
- Stores progress history separately from facial images.
- Includes basic per-IP API rate limiting.
- Validates image formats, dimensions, and upload sizes.

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Computer Vision | OpenCV |
| Facial Landmark Detection | MediaPipe FaceMesh |
| Image Processing | Pillow, NumPy |
| Frontend | HTML, CSS, JavaScript |
| Data Storage | SQLite |
| Knowledge Base | JSON |
| Testing | Pytest |
| Optional Deep Learning | PyTorch, Torchvision |

## Project Structure

```text
GlowGuide/
├── app.py                      # Flask server and API endpoints
├── core/
│   ├── skin_analysis.py        # Facial analysis, scores, overlays and heatmaps
│   ├── skin_profile.py         # Skin profile construction
│   ├── ingredient_engine.py    # Ingredient recommendations and label scanning
│   ├── compatibility.py        # Ingredient compatibility checks
│   ├── routine_generator.py    # AM/PM skincare routine generation
│   ├── product_engine.py       # Product selection, pricing and alternatives
│   ├── application_guide.py    # Application and layering guidance
│   ├── climate.py              # Climate context
│   ├── knowledge.py             # Ingredient knowledge base
│   └── db.py                    # SQLite history and progress storage
├── data/
│   ├── ingredients.json        # Ingredient dataset
│   └── products.json           # Product catalog
├── models/
│   └── acne_classifier/        # Optional trained model checkpoint
├── static/
│   ├── app.js                  # Frontend JavaScript
│   └── style.css               # UI styling
├── templates/
│   └── index.html              # Main web interface
├── tests/
│   └── test_core.py             # Core logic and API tests
├── requirements.txt             # Python dependencies
├── pytest.ini                   # Pytest configuration
└── README.md                    # Project documentation
```

## Installation and Setup

### Prerequisites

- Python 3.11
- pip package manager
- Modern web browser

MediaPipe is pinned to version `0.10.14` because the project uses its FaceMesh API.

### 1. Clone the Repository

```bash
git clone https://github.com/Moulya-Reddy/GlowGuide_AI_Assisted_Skin_Analysis_Personalized_Skincare.git
cd GlowGuide_AI_Assisted_Skin_Analysis_Personalized_Skincare
```

### 2. Create a Virtual Environment

macOS or Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

Stop the development server using `Ctrl+C`.

## Running Tests

Run the test suite from the project root:

```bash
python -m pytest
```

The test suite covers areas including:

- Ingredient compatibility rules
- Budget-aware product selection
- Skin profile construction
- Ingredient exclusion rules
- Sensitive-skin ingredient limits
- Ingredient label scanning
- Routine application guidance
- Questionnaire-based plan generation
- Photo consent and invalid image handling
- No-face image handling
- Flask application rendering

## API Reference

The Flask application exposes the following endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the main web interface |
| POST | `/api/analyze` | Analyzes questionnaire data and optional facial image |
| POST | `/api/label` | Scans cosmetic ingredient labels |
| POST | `/api/save` | Saves user-consented progress data |
| GET | `/api/history` | Retrieves saved progress history |
| DELETE | `/api/history` | Deletes saved progress history |

### Skin Analysis and Routine Generation

**Endpoint:** `POST /api/analyze`

Accepts questionnaire information and an optional consented facial image.

Example request:

```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -F "country=IN" \
  -F "budget=budget" \
  -F "skin_type=dry" \
  -F "concerns=acne" \
  -F "concerns=pigmentation"
```

The response includes:

- Skin analysis results when an image is provided
- Generated skin profile
- Recommended ingredients
- AM and PM routines
- Ingredient compatibility warnings
- Weekly treatment schedule
- Budget estimate
- Climate context
- Application guidance

### Ingredient Label Scanning

**Endpoint:** `POST /api/label`

Example JSON request:

```json
{
  "text": "Aqua, Glycerin, Niacinamide"
}
```

Returns recognized ingredient information and label scan results.

### Progress Saving

**Endpoint:** `POST /api/save`

Saves user-consented progress and score information without retaining original facial photos.

### History Retrieval

**Endpoint:** `GET /api/history`

Retrieves saved history associated with the browser device identifier.

### History Deletion

**Endpoint:** `DELETE /api/history`

Deletes saved progress history associated with the browser device identifier.

## API Safety Limits

- Maximum upload size: 12 MB
- Minimum image dimensions: 200 × 200 pixels
- Supported image formats: JPG, JPEG, PNG, WebP
- Basic rate limit: 30 API requests per IP per minute

## Data and Model Information

- Ingredient knowledge is maintained in `data/ingredients.json`.
- Product information is maintained in `data/products.json`.
- Product selection and pricing are handled by the local recommendation engine.
- Product prices and currency conversions are estimates and may not reflect current retail prices.
- MediaPipe FaceMesh is used for detailed facial landmark detection when available.
- Haar-cascade fallback detection provides approximate facial regions with lower precision.
- Optional acne classification requires a compatible trained checkpoint that is not included in the repository.

## Privacy

GlowGuide is designed to process facial images without retaining them.

- Facial images are processed in memory.
- Original uploaded images are not stored by the application.
- Image analysis requires explicit user consent.
- Progress history is stored separately and does not include original facial photos.

Before deploying beyond localhost, review database behavior, cookie configuration, logging, hosting environment, retention policies, and applicable privacy requirements.

## Limitations and Responsible Use

- Image-derived skin scores are heuristic and not clinically validated.
- Lighting, camera quality, makeup, image angle, and resolution can influence results.
- Facial region detection may be less accurate when using the fallback detector.
- Image analysis cannot reliably determine hydration, skin type, or the medical cause of redness.
- Recommendations may not account for every allergy, sensitivity, or medical condition.
- Product pricing, availability, and climate information may be incomplete or outdated.
- The optional acne classifier is experimental and is not a diagnostic tool.

Users with persistent, painful, severe, or worsening skin concerns should consult a qualified healthcare professional.

## Future Improvements

- Improve validation and calibration of computer vision-based observations.
- Expand ingredient and product knowledge bases.
- Improve test coverage for image analysis edge cases.
- Enhance explainability and confidence reporting.
- Add deployment configuration and monitoring.
- Explore more robust machine learning approaches while maintaining privacy safeguards.
