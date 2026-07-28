"""
Transformer Vegetation Risk Assessment System
AI-driven solution to predict transformer outage risk from surrounding vegetation.
Uses Amazon Bedrock (Claude 3.5 Sonnet) for advanced image analysis.
"""

import os
import uuid
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from vegetation_analyzer import VegetationAnalyzer
from bedrock_analyzer import BedrockVegetationAnalyzer
from growth_predictor import GrowthPredictor
from risk_engine import RiskEngine

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize AI components
vegetation_analyzer = VegetationAnalyzer()  # Fallback: local OpenCV analysis
growth_predictor = GrowthPredictor()
risk_engine = RiskEngine()

# Initialize Bedrock analyzer (primary AI engine)
USE_BEDROCK = os.environ.get('USE_BEDROCK', 'true').lower() == 'true'
bedrock_analyzer = None
if USE_BEDROCK:
    try:
        bedrock_analyzer = BedrockVegetationAnalyzer(
            region_name=os.environ.get('AWS_REGION', 'us-east-1'),
            model_id=os.environ.get('BEDROCK_MODEL_ID')
        )
        print("✅ Amazon Bedrock (Claude) initialized successfully")
    except Exception as e:
        print(f"⚠️  Bedrock initialization failed: {e}")
        print("   Falling back to local OpenCV analysis")
        bedrock_analyzer = None


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_image():
    """
    Main endpoint: accepts a transformer image and returns vegetation risk assessment.
    """
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Use PNG, JPG, JPEG, BMP, or TIFF'}), 400

    # Save uploaded file
    filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # Get optional parameters
    location_lat = request.form.get('latitude', type=float)
    location_lon = request.form.get('longitude', type=float)
    current_season = request.form.get('season', _get_current_season())

    try:
        bedrock_raw = None
        analysis_method = 'local_opencv'

        # Step 1: Analyze vegetation in the image
        if bedrock_analyzer:
            try:
                # Primary: Use Bedrock Claude for advanced AI analysis
                bedrock_raw = bedrock_analyzer.analyze(filepath, current_season)
                vegetation_data = bedrock_analyzer.convert_to_standard_format(
                    bedrock_raw
                )
                analysis_method = 'bedrock_claude'
            except Exception as bedrock_err:
                print(f"⚠️  Bedrock analysis failed: {bedrock_err}")
                print("   Falling back to local OpenCV analysis")
                vegetation_data = vegetation_analyzer.analyze(filepath)
        else:
            # Fallback: Local OpenCV-based analysis
            vegetation_data = vegetation_analyzer.analyze(filepath)

        # Step 2: Predict growth timelines
        growth_predictions = growth_predictor.predict(
            vegetation_data=vegetation_data,
            current_season=current_season,
            latitude=location_lat,
            longitude=location_lon
        )

        # Step 3: Assess risk
        risk_report = risk_engine.assess(
            vegetation_data=vegetation_data,
            growth_predictions=growth_predictions,
            current_season=current_season
        )

        # Build response
        response_data = {
            'success': True,
            'image_id': filename,
            'analysis_date': datetime.now().isoformat(),
            'analysis_method': analysis_method,
            'vegetation_detected': vegetation_data,
            'growth_predictions': growth_predictions,
            'risk_assessment': risk_report
        }

        # Include Bedrock's extra insights if available
        if bedrock_raw:
            response_data['ai_insights'] = {
                'transformer_type': bedrock_raw.get('transformer_type'),
                'transformer_condition': bedrock_raw.get('transformer_condition'),
                'overall_encroachment': bedrock_raw.get(
                    'overall_vegetation_encroachment'
                ),
                'immediate_hazards': bedrock_raw.get('immediate_hazards', []),
                'environment': bedrock_raw.get('environmental_context'),
                'clearance_actions': bedrock_raw.get(
                    'recommended_clearance_actions', []
                ),
                'risk_narrative': bedrock_raw.get('risk_narrative')
            }

        return jsonify(response_data)

    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/api/samples')
def list_samples():
    """List available sample images."""
    samples = [
        {
            'id': 'sample1',
            'name': 'Overgrown Bushes',
            'description': 'Transformer with dense shrubs growing within 1m',
            'risk_level': 'high',
            'image_url': '/static/images/sample1.jpg'
        },
        {
            'id': 'sample2',
            'name': 'Tree Branch Overhang',
            'description': 'Tree branches extending toward transformer equipment',
            'risk_level': 'medium',
            'image_url': '/static/images/sample2.jpg'
        },
        {
            'id': 'sample3',
            'name': 'Climbing Vines',
            'description': 'Vines growing directly on transformer enclosure',
            'risk_level': 'critical',
            'image_url': '/static/images/sample3.jpg'
        },
        {
            'id': 'sample4',
            'name': 'Well Maintained',
            'description': 'Recently cleared transformer with distant vegetation',
            'risk_level': 'low',
            'image_url': '/static/images/sample4.jpg'
        }
    ]
    return jsonify({'samples': samples})


def _get_current_season():
    """Determine current season based on month."""
    month = datetime.now().month
    if month in (3, 4, 5):
        return 'spring'
    elif month in (6, 7, 8):
        return 'summer'
    elif month in (9, 10, 11):
        return 'autumn'
    else:
        return 'winter'


if __name__ == '__main__':
    print("=" * 60)
    print("⚡ Transformer Vegetation Risk Assessment System")
    print("=" * 60)
    print(f"  Current Season : {_get_current_season()}")
    print(f"  AI Engine      : {'Amazon Bedrock (Claude)' if bedrock_analyzer else 'Local OpenCV (fallback)'}")
    print(f"  AWS Region     : {os.environ.get('AWS_REGION', 'us-east-1')}")
    print(f"  Model          : {bedrock_analyzer.model_id if bedrock_analyzer else 'N/A'}")
    print("=" * 60)
    print("  Server: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
