"""
Bedrock Vision Analyzer Module
Uses Amazon Bedrock (Claude 3.5 Sonnet) for advanced vegetation analysis around transformers.
"""

import base64
import json
import os
from pathlib import Path

import boto3


class BedrockVegetationAnalyzer:
    """
    Uses Amazon Bedrock's Claude vision model to:
    - Identify specific plant/tree species near transformers
    - Estimate distances and heights from visual cues
    - Assess vegetation density and growth stage
    - Provide risk context from the image
    """

    # Default model - Claude 3.5 Sonnet (vision-capable)
    DEFAULT_MODEL_ID = "anthropic.claude-sonnet-4-20250514"

    # Fallback models in order of preference
    FALLBACK_MODELS = [
        "anthropic.claude-sonnet-4-20250514",
        "anthropic.claude-3-5-sonnet-20241022-v2:0",
        "anthropic.claude-3-5-sonnet-20240620-v1:0",
        "anthropic.claude-3-sonnet-20240229-v1:0",
    ]

    def __init__(self, region_name=None, model_id=None):
        """
        Initialize Bedrock client.

        Args:
            region_name: AWS region (defaults to AWS_REGION env var or us-east-1)
            model_id: Bedrock model ID to use
        """
        self.region = region_name or os.environ.get('AWS_REGION', 'us-east-1')
        self.model_id = model_id or os.environ.get(
            'BEDROCK_MODEL_ID', self.DEFAULT_MODEL_ID
        )

        self.client = boto3.client(
            'bedrock-runtime',
            region_name=self.region
        )

    def analyze(self, image_path: str, current_season: str = 'summer') -> dict:
        """
        Analyze a transformer image using Bedrock Claude vision.

        Args:
            image_path: Path to the transformer image
            current_season: Current season for context

        Returns:
            Structured vegetation analysis from Claude
        """
        # Read and encode the image
        image_data = self._encode_image(image_path)
        media_type = self._get_media_type(image_path)

        # Build the analysis prompt
        prompt = self._build_analysis_prompt(current_season)

        # Call Bedrock
        response = self._invoke_model(image_data, media_type, prompt)

        # Parse structured response
        analysis = self._parse_response(response)

        return analysis

    def _encode_image(self, image_path: str) -> str:
        """Read and base64 encode the image."""
        with open(image_path, 'rb') as f:
            return base64.standard_b64encode(f.read()).decode('utf-8')

    def _get_media_type(self, image_path: str) -> str:
        """Determine MIME type from file extension."""
        ext = Path(image_path).suffix.lower()
        mime_map = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
            '.bmp': 'image/bmp',
            '.tiff': 'image/tiff',
            '.tif': 'image/tiff',
        }
        return mime_map.get(ext, 'image/jpeg')

    def _build_analysis_prompt(self, current_season: str) -> str:
        """Build the detailed analysis prompt for Claude."""
        return f"""You are an expert utility vegetation management analyst. Analyze this image of an electrical transformer and its surrounding vegetation.

Current season: {current_season}

Provide a detailed JSON analysis with the following structure. Be precise and specific:

{{
    "transformer_detected": true/false,
    "transformer_type": "pad-mounted/pole-mounted/substation/unknown",
    "transformer_condition": "description of visible transformer condition",
    "vegetation_items": [
        {{
            "id": 1,
            "species_or_type": "specific species if identifiable, otherwise general type (e.g., 'Oak tree', 'Privet hedge', 'Bamboo', 'Kudzu vine')",
            "category": "small_shrub/medium_bush/small_tree/medium_tree/large_tree/climbing_vine/grass_weed",
            "estimated_current_height_m": 0.0,
            "estimated_distance_from_transformer_m": 0.0,
            "growth_stage": "seedling/juvenile/mature/overgrown",
            "density": "low/medium/high",
            "health_status": "healthy/stressed/dormant/dead",
            "position_relative_to_transformer": "left/right/behind/front/above/surrounding",
            "immediate_contact_risk": true/false,
            "branch_overhang": true/false,
            "root_proximity_concern": true/false,
            "estimated_annual_growth_rate_m": 0.0,
            "confidence": 0.0
        }}
    ],
    "overall_vegetation_encroachment": "none/minimal/moderate/significant/severe",
    "immediate_hazards": ["list of any immediate risks observed"],
    "environmental_context": "description of the surrounding environment (urban, rural, near water, etc.)",
    "recommended_clearance_actions": ["specific actions recommended"],
    "risk_narrative": "A 2-3 sentence summary of the risk situation"
}}

Important guidelines:
- Estimate distances using the transformer as a reference (typical pad-mounted transformer is 1.0-1.5m wide, 1.2-1.8m tall)
- For pole-mounted transformers, the pole is typically 10-12m tall
- Be conservative with distance estimates (err on the side of closer)
- Consider both vertical growth (toward overhead lines) and lateral growth (toward transformer body)
- Note any signs of previous trimming or maintenance
- Identify climbing vines separately as they pose the highest short-term risk
- Only return valid JSON, no other text before or after"""

    def _invoke_model(self, image_data: str, media_type: str,
                      prompt: str) -> str:
        """Call Bedrock Claude with the image and prompt."""
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ]

        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "temperature": 0.1,  # Low temperature for consistent analysis
            "messages": messages
        })

        response = self.client.invoke_model(
            modelId=self.model_id,
            contentType="application/json",
            accept="application/json",
            body=body
        )

        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text']

    def _parse_response(self, response_text: str) -> dict:
        """Parse Claude's JSON response into structured data."""
        # Clean up response - sometimes Claude wraps in markdown code blocks
        text = response_text.strip()
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
        text = text.strip()

        try:
            analysis = json.loads(text)
        except json.JSONDecodeError:
            # Fallback: try to extract JSON from the response
            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0 and end > start:
                analysis = json.loads(text[start:end])
            else:
                raise ValueError(
                    f"Could not parse Bedrock response as JSON: {text[:200]}"
                )

        return analysis

    def convert_to_standard_format(self, bedrock_analysis: dict) -> list:
        """
        Convert Bedrock analysis to the standard format expected by
        GrowthPredictor and RiskEngine.

        Args:
            bedrock_analysis: Raw analysis from Bedrock Claude

        Returns:
            List of vegetation items in standard format
        """
        standard_items = []

        for item in bedrock_analysis.get('vegetation_items', []):
            # Map proximity zone
            distance = item.get('estimated_distance_from_transformer_m', 5.0)
            if distance <= 0.5:
                zone = 'critical'
            elif distance <= 3.0:
                zone = 'warning'
            else:
                zone = 'safe'

            standard_items.append({
                'id': item.get('id', 0),
                'type': item.get('category', 'medium_bush'),
                'label': item.get('species_or_type', 'Unknown vegetation'),
                'confidence': item.get('confidence', 0.8),
                'estimated_current_height_m': item.get(
                    'estimated_current_height_m', 1.0
                ),
                'estimated_distance_from_transformer_m': distance,
                'proximity_zone': zone,
                'coverage_percentage': 0,  # Not applicable for Bedrock analysis
                'density': item.get('density', 'medium'),
                'position': item.get(
                    'position_relative_to_transformer', 'unknown'
                ),
                'bounding_box': None,
                # Extra fields from Bedrock
                'species': item.get('species_or_type'),
                'growth_stage': item.get('growth_stage', 'mature'),
                'health_status': item.get('health_status', 'healthy'),
                'immediate_contact_risk': item.get(
                    'immediate_contact_risk', False
                ),
                'branch_overhang': item.get('branch_overhang', False),
                'root_proximity_concern': item.get(
                    'root_proximity_concern', False
                ),
                'ai_estimated_annual_growth_m': item.get(
                    'estimated_annual_growth_rate_m', 0
                )
            })

        return standard_items
