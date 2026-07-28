"""
Growth Predictor Module
Predicts vegetation growth rates based on species, season, and climate factors.
"""

from datetime import datetime, timedelta
from typing import Optional


class GrowthPredictor:
    """
    Predicts vegetation growth timelines based on:
    - Plant/tree type and current size
    - Seasonal growth patterns
    - Geographic/climate factors
    """

    # Growth rates in meters per month by vegetation type and season
    # Based on botanical research averages
    GROWTH_RATES = {
        'small_shrub': {
            'spring': 0.08,    # Fast growth season
            'summer': 0.12,    # Peak growth
            'autumn': 0.03,    # Slowing down
            'winter': 0.01     # Dormant
        },
        'medium_bush': {
            'spring': 0.10,
            'summer': 0.15,
            'autumn': 0.04,
            'winter': 0.01
        },
        'small_tree': {
            'spring': 0.12,
            'summer': 0.18,
            'autumn': 0.05,
            'winter': 0.02
        },
        'medium_tree': {
            'spring': 0.15,
            'summer': 0.22,
            'autumn': 0.06,
            'winter': 0.02
        },
        'large_tree': {
            'spring': 0.10,
            'summer': 0.15,
            'autumn': 0.04,
            'winter': 0.01
        },
        'climbing_vine': {
            'spring': 0.20,
            'summer': 0.35,    # Vines grow very fast
            'autumn': 0.08,
            'winter': 0.02
        },
        'grass_weed': {
            'spring': 0.15,
            'summer': 0.25,
            'autumn': 0.05,
            'winter': 0.01
        }
    }

    # Lateral (horizontal) spread rates in meters per month
    LATERAL_SPREAD_RATES = {
        'small_shrub': {
            'spring': 0.05, 'summer': 0.08, 'autumn': 0.02, 'winter': 0.005
        },
        'medium_bush': {
            'spring': 0.06, 'summer': 0.10, 'autumn': 0.03, 'winter': 0.005
        },
        'small_tree': {
            'spring': 0.04, 'summer': 0.08, 'autumn': 0.02, 'winter': 0.01
        },
        'medium_tree': {
            'spring': 0.06, 'summer': 0.10, 'autumn': 0.03, 'winter': 0.01
        },
        'large_tree': {
            'spring': 0.08, 'summer': 0.12, 'autumn': 0.04, 'winter': 0.01
        },
        'climbing_vine': {
            'spring': 0.15, 'summer': 0.25, 'autumn': 0.06, 'winter': 0.01
        },
        'grass_weed': {
            'spring': 0.10, 'summer': 0.18, 'autumn': 0.04, 'winter': 0.01
        }
    }

    # Season order for projection
    SEASON_ORDER = ['spring', 'summer', 'autumn', 'winter']

    # Months per season mapping
    SEASON_MONTHS = {
        'spring': [3, 4, 5],
        'summer': [6, 7, 8],
        'autumn': [9, 10, 11],
        'winter': [12, 1, 2]
    }

    def predict(self, vegetation_data: list, current_season: str,
                latitude: Optional[float] = None,
                longitude: Optional[float] = None) -> list:
        """
        Predict growth timelines for detected vegetation.

        Args:
            vegetation_data: List of detected vegetation from analyzer
            current_season: Current season string
            latitude: Optional latitude for climate adjustment
            longitude: Optional longitude for climate adjustment

        Returns:
            List of growth predictions for each vegetation item
        """
        predictions = []
        climate_factor = self._get_climate_factor(latitude, longitude)

        for veg in vegetation_data:
            prediction = self._predict_single(
                veg, current_season, climate_factor
            )
            predictions.append(prediction)

        return predictions

    def _predict_single(self, vegetation: dict, current_season: str,
                        climate_factor: float) -> dict:
        """Generate growth prediction for a single vegetation item."""
        veg_type = vegetation['type']
        current_distance = vegetation['estimated_distance_from_transformer_m']
        current_height = vegetation['estimated_current_height_m']

        # Get growth rates for this type
        height_rates = self.GROWTH_RATES.get(veg_type, self.GROWTH_RATES['medium_bush'])
        lateral_rates = self.LATERAL_SPREAD_RATES.get(
            veg_type, self.LATERAL_SPREAD_RATES['medium_bush']
        )

        # Critical distance threshold (vegetation touching transformer zone)
        critical_distance = 0.5  # meters - direct contact risk

        # Project growth month by month for next 24 months
        monthly_projections = []
        cumulative_height_growth = 0
        cumulative_lateral_growth = 0
        projected_distance = current_distance
        months_to_critical = None
        current_date = datetime.now()

        season_idx = self.SEASON_ORDER.index(current_season)

        for month in range(1, 25):
            # Determine season for this month
            projected_season_idx = (
                season_idx + (month // 3)
            ) % 4
            projected_season = self.SEASON_ORDER[projected_season_idx]

            # Calculate monthly growth with climate factor
            height_growth = height_rates[projected_season] * climate_factor
            lateral_growth = lateral_rates[projected_season] * climate_factor

            cumulative_height_growth += height_growth
            cumulative_lateral_growth += lateral_growth
            projected_distance = max(0, current_distance - cumulative_lateral_growth)

            projected_date = current_date + timedelta(days=month * 30)

            monthly_projections.append({
                'month': month,
                'date': projected_date.strftime('%Y-%m'),
                'season': projected_season,
                'projected_height_m': round(
                    current_height + cumulative_height_growth, 2
                ),
                'projected_distance_m': round(projected_distance, 2),
                'height_growth_this_month_m': round(height_growth, 3),
                'lateral_growth_this_month_m': round(lateral_growth, 3)
            })

            # Check if vegetation reaches critical distance
            if months_to_critical is None and projected_distance <= critical_distance:
                months_to_critical = month

        # Calculate time to reach transformer
        if months_to_critical is not None:
            critical_date = current_date + timedelta(days=months_to_critical * 30)
            time_to_contact = {
                'months': months_to_critical,
                'estimated_date': critical_date.strftime('%Y-%m-%d'),
                'season_at_contact': monthly_projections[months_to_critical - 1]['season']
            }
        elif current_distance <= critical_distance:
            time_to_contact = {
                'months': 0,
                'estimated_date': current_date.strftime('%Y-%m-%d'),
                'season_at_contact': current_season,
                'already_critical': True
            }
        else:
            time_to_contact = {
                'months': None,
                'estimated_date': None,
                'note': 'Not projected to reach critical distance within 24 months'
            }

        # Growth summary by season
        seasonal_summary = self._get_seasonal_summary(
            veg_type, climate_factor
        )

        return {
            'vegetation_id': vegetation['id'],
            'vegetation_type': veg_type,
            'current_height_m': current_height,
            'current_distance_m': current_distance,
            'time_to_critical_contact': time_to_contact,
            'projected_height_12_months': round(
                current_height + sum(
                    p['height_growth_this_month_m']
                    for p in monthly_projections[:12]
                ), 2
            ),
            'projected_distance_12_months': round(
                monthly_projections[11]['projected_distance_m'], 2
            ),
            'seasonal_growth_summary': seasonal_summary,
            'peak_growth_season': max(
                height_rates, key=height_rates.get
            ),
            'monthly_projections': monthly_projections[:12],  # First 12 months
            'climate_adjustment_factor': climate_factor
        }

    def _get_seasonal_summary(self, veg_type: str,
                              climate_factor: float) -> dict:
        """Get growth summary by season."""
        height_rates = self.GROWTH_RATES.get(
            veg_type, self.GROWTH_RATES['medium_bush']
        )
        lateral_rates = self.LATERAL_SPREAD_RATES.get(
            veg_type, self.LATERAL_SPREAD_RATES['medium_bush']
        )

        summary = {}
        for season in self.SEASON_ORDER:
            monthly_height = height_rates[season] * climate_factor
            monthly_lateral = lateral_rates[season] * climate_factor
            summary[season] = {
                'height_growth_per_month_m': round(monthly_height, 3),
                'lateral_spread_per_month_m': round(monthly_lateral, 3),
                'quarterly_height_m': round(monthly_height * 3, 3),
                'quarterly_lateral_m': round(monthly_lateral * 3, 3),
                'growth_intensity': self._intensity_label(monthly_height)
            }
        return summary

    def _intensity_label(self, rate: float) -> str:
        """Convert growth rate to human-readable intensity."""
        if rate >= 0.20:
            return 'very_high'
        elif rate >= 0.12:
            return 'high'
        elif rate >= 0.06:
            return 'moderate'
        elif rate >= 0.03:
            return 'low'
        else:
            return 'dormant'

    def _get_climate_factor(self, latitude: Optional[float],
                            longitude: Optional[float]) -> float:
        """
        Adjust growth rates based on geographic location.
        Tropical regions grow faster, northern regions slower.
        """
        if latitude is None:
            return 1.0  # Default: temperate climate

        abs_lat = abs(latitude)

        if abs_lat < 15:
            return 1.4  # Tropical - fast growth year-round
        elif abs_lat < 30:
            return 1.2  # Subtropical
        elif abs_lat < 45:
            return 1.0  # Temperate
        elif abs_lat < 60:
            return 0.8  # Cool temperate
        else:
            return 0.5  # Subarctic - slow growth
