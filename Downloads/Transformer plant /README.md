# ⚡ Transformer VegGuard AI

<p align="center">
  <img src="static/images/sample1.jpg" width="600" alt="Transformer Vegetation Risk Assessment"/>
</p>

<p align="center">
  <strong>AI-powered vegetation risk assessment for electrical transformers</strong><br/>
  Predict outage risk from a single photograph using Amazon Bedrock (Claude Vision AI)
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?logo=python" />
  <img src="https://img.shields.io/badge/Flask-3.0.3-lightgrey?logo=flask" />
  <img src="https://img.shields.io/badge/Amazon%20Bedrock-Claude%20Sonnet-orange?logo=amazonaws" />
  <img src="https://img.shields.io/badge/OpenCV-4.10-green?logo=opencv" />
  <img src="https://img.shields.io/badge/License-MIT-yellow" />
</p>

---

> **Developed by Debajit Chandra**

---

## 📖 Table of Contents

- [Overview](#-overview)
- [The Problem](#-the-problem)
- [How It Works](#-how-it-works)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [Running the App](#running-the-app)
- [API Reference](#-api-reference)
- [Risk Levels](#-risk-levels)
- [Sample Results](#-sample-results)
- [Module Breakdown](#-module-breakdown)
- [AWS Bedrock Setup](#-aws-bedrock-setup)
- [Fallback Mode (OpenCV)](#-fallback-mode-opencv)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌿 Overview

**Transformer VegGuard AI** is an intelligent web application that analyzes photographs of electrical transformers and predicts the risk of power outages caused by surrounding vegetation. By combining Amazon Bedrock's Claude Vision AI with botanical growth models and a multi-factor risk engine, the system produces detailed, actionable assessments — including which plants pose a threat, how fast they'll grow, and exactly when they'll become dangerous.

Upload a photo. Get a risk report in seconds. Prevent outages before they happen.

---

## 🔴 The Problem

Electrical transformers installed in neighborhoods, roadsides, and rural areas are constantly surrounded by growing vegetation. When plants grow too close, they cause:

- **Short circuits** and widespread power outages
- **Fire hazards** from dry leaves, branches, and vines
- **Equipment damage** leading to expensive emergency repairs
- **Unplanned blackouts** affecting homes, hospitals, and businesses

Traditional utility companies rely entirely on **manual inspections** — sending crews to physically check each transformer. This approach is:

| Issue | Impact |
|-------|--------|
| Slow | By the time someone visits, it's often too late |
| Expensive | Crew deployments cost time and money at scale |
| Reactive | Fixes happen after outages, not before |
| Inconsistent | Results depend on individual inspector judgment |
| No forecasting | No way to predict when risk becomes critical |

---

## 💡 How It Works

```
📸 Upload Photo
      ↓
🤖 AI Vision Analysis (Amazon Bedrock / Claude)
      ↓
🌿 Vegetation Detection & Classification
      ↓
📈 Growth Prediction (Season + Climate Aware)
      ↓
⚠️  Risk Scoring & Timeline Generation
      ↓
📋 Actionable Report with Recommendations
```

### Step-by-Step

1. **Photo Upload** — A field worker, drone operator, or maintenance crew uploads a transformer photo.

2. **AI Vision Analysis** — Amazon Bedrock (Claude 3.5 Sonnet) analyzes the image to identify:
   - Plant/tree species and categories
   - Estimated distance from transformer
   - Height, density, and growth stage
   - Immediate contact risks and branch overhangs

3. **Growth Prediction** — A botanical model calculates:
   - Monthly growth rates by plant type and season
   - Lateral spread toward the transformer
   - Months until critical contact
   - Climate adjustments by geographic latitude

4. **Risk Assessment** — A weighted scoring engine evaluates:
   - Proximity (35% weight)
   - Growth trajectory speed (25% weight)
   - Vegetation density (20% weight)
   - Seasonal growth factor (20% weight)

5. **Report Generation** — The system produces a complete report with risk level, timeline of events, and prioritized maintenance recommendations.

---

## ✨ Features

### 🧠 Claude Vision AI Analysis
Uses Amazon Bedrock's Claude 3.5 Sonnet to identify specific plant species, estimate real-world distances using transformer dimensions as reference, and generate natural-language risk narratives — not just generic labels.

### 📅 Season-Aware Growth Prediction
Vegetation grows 3–4× faster in summer than in winter. The growth predictor models monthly growth rates across all four seasons and adjusts forecasts based on the current date. Projections span 24 months.

### 🌍 Climate & Geography Adjustment
Growth rates are automatically adjusted based on latitude:
- Tropical regions (< 15°): 1.4× growth multiplier
- Subtropical (15–30°): 1.2× multiplier
- Temperate (30–45°): 1.0× baseline
- Cool temperate (45–60°): 0.8× multiplier
- Subarctic (> 60°): 0.5× multiplier

### 📊 Precise Risk Timelines
Instead of vague warnings, you get specific predictions:
> *"The climbing vine on the left will reach the transformer in approximately 4 months (November 2026) during peak autumn growth."*

### 🔁 Dual Analysis Modes
- **Primary**: Amazon Bedrock (Claude) — advanced species identification, distance estimation, and contextual AI analysis
- **Fallback**: Local OpenCV — color-based HSV segmentation and shape heuristics when Bedrock is unavailable

### 📋 Prioritized Recommendations
Every report includes ranked action items:
- `CRITICAL` — Emergency clearance required
- `HIGH` — Schedule within 1–3 months
- `MEDIUM` — Preventive measures and monitoring
- `LOW` — Include in next routine cycle
- `INFO` — Re-inspection scheduling guidance

### 🖼️ Sample Image Library
Four built-in sample scenarios (overgrown bushes, tree branch overhang, climbing vines, well-maintained) for demonstration and testing.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Web Frontend                      │
│         (HTML + CSS + Vanilla JavaScript)           │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP POST /analyze
┌──────────────────────▼──────────────────────────────┐
│                   Flask API (app.py)                 │
│   /analyze  |  /api/samples  |  /uploads/<file>     │
└───┬──────────────────┬──────────────────────────────┘
    │                  │
    ▼                  ▼
┌─────────────┐  ┌──────────────────────────────────┐
│  Vegetation │  │      Bedrock Analyzer             │
│  Analyzer   │  │  (bedrock_analyzer.py)            │
│  (OpenCV)   │  │  Amazon Bedrock / Claude Vision   │
│  Fallback   │  │  Primary AI Engine                │
└──────┬──────┘  └────────────────┬─────────────────┘
       └─────────────┬────────────┘
                     ▼
          ┌──────────────────────┐
          │   Growth Predictor   │
          │ (growth_predictor.py)│
          │ Seasonal + Climate   │
          │ 24-month Projections │
          └──────────┬───────────┘
                     ▼
          ┌──────────────────────┐
          │    Risk Engine       │
          │  (risk_engine.py)    │
          │  Scoring + Timeline  │
          │  + Recommendations   │
          └──────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.9+, Flask 3.0.3 |
| **AI / Vision** | Amazon Bedrock (Claude 3.5 Sonnet) |
| **Computer Vision (Fallback)** | OpenCV 4.10, NumPy 1.26 |
| **Image Processing** | Pillow (PIL) 10.4 |
| **AWS SDK** | boto3 ≥ 1.34 |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **File Handling** | Werkzeug (secure uploads) |

---

## 📂 Project Structure

```
Transformer VegGuard AI/
│
├── app.py                    # Flask application entry point & API routes
├── bedrock_analyzer.py       # Amazon Bedrock / Claude vision analysis module
├── vegetation_analyzer.py    # OpenCV-based fallback vegetation detection
├── growth_predictor.py       # Season & climate-aware growth prediction engine
├── risk_engine.py            # Multi-factor risk scoring & recommendations
│
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
│
├── static/
│   ├── css/
│   │   └── style.css         # Application stylesheet
│   ├── js/
│   │   └── app.js            # Frontend JavaScript
│   └── images/
│       ├── sample1.jpg       # Overgrown bushes scenario
│       ├── sample2.jpg       # Tree branch overhang scenario
│       ├── sample3.jpg       # Climbing vines scenario (critical)
│       └── sample4.jpg       # Well-maintained transformer scenario
│
├── templates/
│   └── index.html            # Main web interface
│
└── uploads/                  # Runtime: uploaded images (git-ignored)
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- pip package manager
- An AWS account with Amazon Bedrock access (optional — OpenCV fallback works without it)

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/debajitwings/Transformer_VegGuard_-AI.git
cd "Transformer_VegGuard_-AI"
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

### Configuration

**1. Copy the environment template**
```bash
cp .env.example .env
```

**2. Edit `.env` with your values**
```dotenv
# Set to true to use Amazon Bedrock Claude (recommended)
# Set to false to use local OpenCV analysis only
USE_BEDROCK=true

# AWS Region with Bedrock access
AWS_REGION=us-east-1

# Claude model to use
BEDROCK_MODEL_ID=anthropic.claude-sonnet-4-20250514

# AWS credentials (or use IAM role / AWS CLI profile)
AWS_ACCESS_KEY_ID=your-access-key-id
AWS_SECRET_ACCESS_KEY=your-secret-access-key
```

> **Note:** If you have the AWS CLI configured (`aws configure`), you can leave the credential fields commented out and the app will use your default profile automatically.

### Running the App

```bash
python app.py
```

You should see:
```
============================================================
⚡ Transformer Vegetation Risk Assessment System
============================================================
  Current Season : summer
  AI Engine      : Amazon Bedrock (Claude)
  AWS Region     : us-east-1
  Model          : anthropic.claude-sonnet-4-20250514
============================================================
  Server: http://localhost:5000
============================================================
```

Open your browser at **http://localhost:5000**

---

## 📡 API Reference

### `POST /analyze`

Analyze a transformer image for vegetation risk.

**Request (multipart/form-data)**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | file | ✅ | Transformer image (PNG, JPG, JPEG, BMP, TIFF — max 16MB) |
| `latitude` | float | ❌ | GPS latitude for climate adjustment |
| `longitude` | float | ❌ | GPS longitude |
| `season` | string | ❌ | Override season (`spring`, `summer`, `autumn`, `winter`) |

**Response (JSON)**

```json
{
  "success": true,
  "image_id": "abc123_transformer.jpg",
  "analysis_date": "2026-07-28T14:30:00",
  "analysis_method": "bedrock_claude",
  "vegetation_detected": [
    {
      "id": 1,
      "type": "climbing_vine",
      "label": "Kudzu Vine",
      "confidence": 0.92,
      "estimated_current_height_m": 1.2,
      "estimated_distance_from_transformer_m": 0.3,
      "proximity_zone": "critical",
      "density": "high",
      "position": "left"
    }
  ],
  "growth_predictions": [
    {
      "vegetation_id": 1,
      "time_to_critical_contact": {
        "months": 0,
        "already_critical": true
      },
      "projected_height_12_months": 5.4,
      "peak_growth_season": "summer"
    }
  ],
  "risk_assessment": {
    "overall_risk_level": "critical",
    "overall_risk_score": 0.934,
    "risk_summary": "CRITICAL: 1 vegetation item detected. Immediate outage risk identified.",
    "recommendations": [...],
    "next_assessment_date": "2026-08-28"
  },
  "ai_insights": {
    "transformer_type": "pad-mounted",
    "immediate_hazards": ["Vine in direct contact with transformer casing"],
    "risk_narrative": "A fast-growing kudzu vine has made direct contact with the transformer enclosure..."
  }
}
```

---

### `GET /api/samples`

Returns the list of sample images available for demo.

**Response**
```json
{
  "samples": [
    {
      "id": "sample1",
      "name": "Overgrown Bushes",
      "description": "Transformer with dense shrubs growing within 1m",
      "risk_level": "high",
      "image_url": "/static/images/sample1.jpg"
    }
  ]
}
```

---

### `GET /uploads/<filename>`

Serves a previously uploaded image file.

---

## 🚦 Risk Levels

| Level | Score | Meaning | Recommended Action |
|-------|-------|---------|-------------------|
| 🔴 **Critical** | ≥ 0.80 | Vegetation touching or < 0.5m from transformer | Emergency clearance — within days |
| 🟠 **High** | ≥ 0.60 | Contact projected within 3–6 months | Schedule maintenance within 1–3 months |
| 🟡 **Medium** | ≥ 0.40 | Contact projected within 6–12 months | Plan for next maintenance cycle |
| 🟢 **Low** | ≥ 0.20 | Vegetation present but at safe distance | Routine monitoring every 6 months |
| ⚪ **Minimal** | < 0.20 | No significant vegetation detected | Annual check sufficient |

---

## 📊 Sample Results

### Scenario 1 — Climbing Vines (Critical)
```
Risk Level    : 🔴 CRITICAL (Score: 0.934)
Vegetation    : Kudzu Vine — 0.3m from transformer, direct contact risk
Growth Rate   : 0.35m/month in summer
Time to Contact: Already critical
Action        : Emergency trimming required immediately
```

### Scenario 2 — Tree Branch Overhang (Medium)
```
Risk Level    : 🟡 MEDIUM (Score: 0.512)
Vegetation    : Oak Tree — 3.2m from transformer, branch overhang detected
Growth Rate   : 0.22m/month height, 0.10m/month lateral in summer
Time to Contact: ~9 months (April 2027)
Action        : Schedule trimming before spring growth season
```

### Scenario 3 — Well Maintained (Low)
```
Risk Level    : 🟢 LOW (Score: 0.187)
Vegetation    : Small shrubs — 6.5m from transformer
Growth Rate   : 0.08m/month in spring
Time to Contact: Not projected within 24 months
Action        : Continue routine monitoring, reassess in 6 months
```

---

## 🔍 Module Breakdown

### `app.py` — Flask Application
The main entry point. Handles file uploads, orchestrates the analysis pipeline, and returns the JSON response. Supports CORS-friendly endpoints for potential mobile integration.

### `bedrock_analyzer.py` — Claude Vision AI
Sends base64-encoded transformer images to Amazon Bedrock with a structured prompt requesting JSON output. Parses Claude's response into a standardized vegetation list. Supports model fallback through a configurable model chain.

**Supported Claude Models:**
- `anthropic.claude-sonnet-4-20250514` (default, highest quality)
- `anthropic.claude-3-5-sonnet-20241022-v2:0`
- `anthropic.claude-3-5-sonnet-20240620-v1:0`
- `anthropic.claude-3-sonnet-20240229-v1:0`

### `vegetation_analyzer.py` — OpenCV Fallback
Uses HSV color space segmentation to detect green regions. Clusters vegetation contours, classifies them by aspect ratio and relative image size, and estimates proximity using the transformer's detected bounding box as a real-world reference scale (1.2m reference width).

### `growth_predictor.py` — Growth Engine
Contains botanical growth rate tables for 7 vegetation categories across all 4 seasons. Projects height and lateral spread month-by-month for 24 months. Applies a climate factor based on latitude. Calculates the exact month and date when vegetation will reach critical proximity.

**Vegetation Categories:**
`small_shrub` | `medium_bush` | `small_tree` | `medium_tree` | `large_tree` | `climbing_vine` | `grass_weed`

### `risk_engine.py` — Risk Scoring
Applies a weighted scoring model across four factors. Generates a timeline of critical events sorted by urgency. Produces prioritized, actionable maintenance recommendations. Calculates the next recommended assessment date based on risk level.

**Re-assessment Intervals by Risk Level:**
- Critical → 1 month
- High → 2 months
- Medium → 3 months
- Low → 6 months
- Minimal → 12 months

---

## ☁️ AWS Bedrock Setup

### 1. Enable Bedrock Model Access
In the AWS Console → Amazon Bedrock → Model access → Request access for **Claude 3.5 Sonnet** (Anthropic).

### 2. Create IAM User or Role
Attach the following policy:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-*"
    }
  ]
}
```

### 3. Configure Credentials
Option A — Environment variables (`.env` file):
```dotenv
AWS_ACCESS_KEY_ID=AKIAXXXXXXXXXXXXXXXX
AWS_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
AWS_REGION=us-east-1
```

Option B — AWS CLI profile:
```bash
aws configure
```

Option C — IAM Role (recommended for EC2/ECS deployments — no keys needed).

---

## 🖥️ Fallback Mode (OpenCV)

If Bedrock is unavailable or `USE_BEDROCK=false`, the system switches to local OpenCV analysis automatically. This mode:

- Uses HSV color thresholding to detect green regions
- Classifies vegetation by shape and relative size
- Estimates distances using transformer bounding box as reference
- Works entirely offline — no AWS account needed
- Lower accuracy than Claude for species identification

To force fallback mode:
```dotenv
USE_BEDROCK=false
```

---

## 🤝 Contributing

Contributions are welcome. To contribute:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

Please ensure your code follows the existing style and includes comments for new logic.

---

## 📄 License

This project is licensed under the MIT License.

```
MIT License

Copyright (c) 2026 Debajit Chandra

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Built with ❤️ by <strong>Debajit Chandra</strong><br/>
  Powered by <strong>Amazon Bedrock</strong> · <strong>Claude Vision AI</strong> · <strong>Flask</strong> · <strong>OpenCV</strong>
</p>
