# ⚡ Transformer Vegetation Risk Assessment System

An AI-driven solution that analyzes images of electrical transformers surrounded by vegetation and predicts the risk timeline for short circuits caused by plant/tree growth.

## Problem Statement

Electrical transformers surrounded by small plants and trees face increasing outage risk as vegetation grows. Without proactive monitoring, plants can grow into critical proximity causing:
- Short circuits from branch contact with power lines
- Equipment damage from root growth
- Fire hazards from dry vegetation
- Unplanned service outages

## Solution

This system provides:
1. **Image-based vegetation detection** - Upload a photo of any transformer
2. **AI classification** - Identifies vegetation types (shrubs, trees, vines, etc.)
3. **Growth prediction** - Calculates growth rates adjusted for season and climate
4. **Risk timeline** - Predicts exactly when vegetation will reach dangerous proximity
5. **Actionable recommendations** - Prioritized maintenance guidance

## Architecture

```
┌─────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│  Image Upload   │────▶│  Vegetation Analyzer │────▶│  Growth Predictor   │
│  (Web UI)       │     │  - Green detection   │     │  - Species rates    │
│                 │     │  - Transformer loc   │     │  - Seasonal adjust  │
│                 │     │  - Classification    │     │  - Climate factor   │
└─────────────────┘     └──────────────────────┘     └─────────────────────┘
                                                              │
                                                              ▼
                                                     ┌─────────────────────┐
                                                     │  Risk Engine        │
                                                     │  - Scoring          │
                                                     │  - Timeline         │
                                                     │  - Recommendations  │
                                                     └─────────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.9+
- pip

### Installation

```bash
pip install -r requirements.txt
```

### Run

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

## How It Works

### 1. Image Analysis (vegetation_analyzer.py)
- Detects green vegetation regions using HSV color-space segmentation
- Identifies transformer location (grey/metallic structures)
- Clusters vegetation into distinct groups
- Classifies each cluster: shrub, bush, small/medium/large tree, vine, grass
- Estimates proximity using transformer size as reference scale

### 2. Growth Prediction (growth_predictor.py)
- Applies species-specific growth rates (height + lateral spread)
- Adjusts for seasonal patterns:
  - **Spring**: Moderate-fast growth (awakening)
  - **Summer**: Peak growth period
  - **Autumn**: Growth slowing
  - **Winter**: Dormant/minimal
- Climate factor based on latitude (tropical vs temperate vs subarctic)
- Projects month-by-month growth for 24 months

### 3. Risk Assessment (risk_engine.py)
- Weighted scoring: proximity (35%), growth speed (25%), density (20%), season (20%)
- Risk levels: Minimal → Low → Medium → High → Critical
- Urgency classification: Monitoring → Long-term → Medium-term → Short-term → Urgent → Immediate
- Generates prioritized maintenance recommendations
- Calculates next assessment date based on risk level

## API

### POST /analyze

Upload an image for analysis.

**Form Data:**
- `image` (file, required): Transformer image
- `season` (string, optional): spring/summer/autumn/winter
- `latitude` (float, optional): Location latitude for climate adjustment
- `longitude` (float, optional): Location longitude

**Response:**
```json
{
  "success": true,
  "vegetation_detected": [...],
  "growth_predictions": [...],
  "risk_assessment": {
    "overall_risk_level": "high",
    "overall_risk_score": 0.72,
    "recommendations": [...],
    "timeline": {...}
  }
}
```

## Growth Rate Data

| Vegetation Type  | Spring (m/mo) | Summer (m/mo) | Autumn (m/mo) | Winter (m/mo) |
|-----------------|---------------|---------------|---------------|---------------|
| Small Shrub     | 0.08          | 0.12          | 0.03          | 0.01          |
| Medium Bush     | 0.10          | 0.15          | 0.04          | 0.01          |
| Small Tree      | 0.12          | 0.18          | 0.05          | 0.02          |
| Medium Tree     | 0.15          | 0.22          | 0.06          | 0.02          |
| Climbing Vine   | 0.20          | 0.35          | 0.08          | 0.02          |

## Future Enhancements

- Integration with fine-tuned YOLOv8 model for precise plant species detection
- Historical image comparison for actual growth tracking
- Weather API integration for precipitation-adjusted predictions
- GIS integration for automated location-based climate factors
- Fleet management dashboard for multiple transformer sites
- Automated drone image capture scheduling
- Integration with utility maintenance work order systems
