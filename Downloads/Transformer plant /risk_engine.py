"""
Risk Assessment Engine
Evaluates transformer outage risk based on vegetation analysis and growth predictions.
"""

from datetime import datetime


class RiskEngine:
    """
    Assesses the risk of transformer outage due to vegetation encroachment.
    Produces actionable risk reports with priority levels and recommendations.
    """

    # Risk thresholds
    IMMEDIATE_RISK_MONTHS = 3      # Critical if contact within 3 months
    SHORT_TERM_RISK_MONTHS = 6     # High risk if contact within 6 months
    MEDIUM_TERM_RISK_MONTHS = 12   # Medium risk if contact within 12 months

    # Risk scoring weights
    WEIGHTS = {
        'proximity': 0.35,
        'growth_speed': 0.25,
        'vegetation_density': 0.20,
        'season_factor': 0.20
    }

    # Season risk multipliers (growth seasons = higher risk)
    SEASON_RISK = {
        'spring': 0.8,
        'summer': 1.0,
        'autumn': 0.4,
        'winter': 0.2
    }

    def assess(self, vegetation_data: list, growth_predictions: list,
               current_season: str) -> dict:
        """
        Generate comprehensive risk assessment.

        Args:
            vegetation_data: Detected vegetation from analyzer
            growth_predictions: Growth timeline predictions
            current_season: Current season

        Returns:
            Complete risk assessment report
        """
        # Assess each vegetation item
        individual_risks = []
        for veg, prediction in zip(vegetation_data, growth_predictions):
            risk = self._assess_single(veg, prediction, current_season)
            individual_risks.append(risk)

        # Overall site risk (worst case)
        overall_risk = self._calculate_overall_risk(individual_risks)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            individual_risks, overall_risk, current_season
        )

        # Timeline summary
        timeline = self._build_timeline(individual_risks, growth_predictions)

        return {
            'overall_risk_level': overall_risk['level'],
            'overall_risk_score': overall_risk['score'],
            'risk_summary': overall_risk['summary'],
            'individual_vegetation_risks': individual_risks,
            'timeline': timeline,
            'recommendations': recommendations,
            'next_assessment_date': self._next_assessment_date(
                overall_risk['level']
            ),
            'assessed_at': datetime.now().isoformat()
        }

    def _assess_single(self, vegetation: dict, prediction: dict,
                       current_season: str) -> dict:
        """Assess risk for a single vegetation item."""
        # Proximity score (closer = higher risk)
        distance = vegetation['estimated_distance_from_transformer_m']
        if distance <= 0.5:
            proximity_score = 1.0
        elif distance <= 1.0:
            proximity_score = 0.9
        elif distance <= 2.0:
            proximity_score = 0.7
        elif distance <= 3.0:
            proximity_score = 0.5
        elif distance <= 5.0:
            proximity_score = 0.3
        else:
            proximity_score = 0.1

        # Growth speed score
        time_to_critical = prediction['time_to_critical_contact']
        if time_to_critical.get('already_critical'):
            growth_score = 1.0
        elif time_to_critical['months'] is not None:
            months = time_to_critical['months']
            if months <= 3:
                growth_score = 0.95
            elif months <= 6:
                growth_score = 0.75
            elif months <= 12:
                growth_score = 0.5
            else:
                growth_score = 0.25
        else:
            growth_score = 0.1

        # Density score
        density = vegetation.get('density', 'medium')
        density_scores = {'high': 0.9, 'medium': 0.6, 'low': 0.3}
        density_score = density_scores.get(density, 0.5)

        # Season factor
        season_score = self.SEASON_RISK.get(current_season, 0.5)

        # Weighted risk score
        risk_score = (
            self.WEIGHTS['proximity'] * proximity_score +
            self.WEIGHTS['growth_speed'] * growth_score +
            self.WEIGHTS['vegetation_density'] * density_score +
            self.WEIGHTS['season_factor'] * season_score
        )

        # Determine risk level
        risk_level = self._score_to_level(risk_score)

        # Determine urgency
        urgency = self._determine_urgency(time_to_critical, distance)

        return {
            'vegetation_id': vegetation['id'],
            'vegetation_type': vegetation['type'],
            'vegetation_label': vegetation['label'],
            'risk_score': round(risk_score, 3),
            'risk_level': risk_level,
            'urgency': urgency,
            'contributing_factors': {
                'proximity': {
                    'score': round(proximity_score, 2),
                    'distance_m': distance,
                    'zone': vegetation['proximity_zone']
                },
                'growth_trajectory': {
                    'score': round(growth_score, 2),
                    'months_to_contact': time_to_critical.get('months'),
                    'contact_date': time_to_critical.get('estimated_date')
                },
                'density': {
                    'score': round(density_score, 2),
                    'level': density
                },
                'seasonal_risk': {
                    'score': round(season_score, 2),
                    'current_season': current_season
                }
            }
        }

    def _calculate_overall_risk(self, individual_risks: list) -> dict:
        """Calculate overall site risk from individual assessments."""
        if not individual_risks:
            return {
                'level': 'low',
                'score': 0.0,
                'summary': 'No significant vegetation detected near transformer.'
            }

        # Overall score = weighted combination of worst + average
        scores = [r['risk_score'] for r in individual_risks]
        max_score = max(scores)
        avg_score = sum(scores) / len(scores)

        # 70% worst case + 30% average (conservative approach)
        overall_score = 0.7 * max_score + 0.3 * avg_score
        level = self._score_to_level(overall_score)

        # Count by urgency
        urgency_counts = {}
        for r in individual_risks:
            u = r['urgency']
            urgency_counts[u] = urgency_counts.get(u, 0) + 1

        # Build summary
        summary = self._build_summary(level, individual_risks, urgency_counts)

        return {
            'level': level,
            'score': round(overall_score, 3),
            'summary': summary,
            'vegetation_count': len(individual_risks),
            'urgency_breakdown': urgency_counts
        }

    def _generate_recommendations(self, individual_risks: list,
                                  overall_risk: dict,
                                  current_season: str) -> list:
        """Generate actionable maintenance recommendations."""
        recommendations = []

        level = overall_risk['level']

        # Immediate action items
        critical_items = [
            r for r in individual_risks
            if r['urgency'] in ('immediate', 'urgent')
        ]
        if critical_items:
            recommendations.append({
                'priority': 'CRITICAL',
                'action': 'Immediate vegetation clearing required',
                'detail': (
                    f"{len(critical_items)} vegetation item(s) pose immediate "
                    f"risk of transformer contact. Schedule emergency trimming "
                    f"within 1-2 weeks."
                ),
                'vegetation_ids': [r['vegetation_id'] for r in critical_items]
            })

        # Short-term maintenance
        high_risk_items = [
            r for r in individual_risks
            if r['urgency'] == 'short_term'
        ]
        if high_risk_items:
            recommendations.append({
                'priority': 'HIGH',
                'action': 'Schedule vegetation maintenance within 1-3 months',
                'detail': (
                    f"{len(high_risk_items)} vegetation item(s) will reach "
                    f"critical proximity within 6 months. Plan trimming before "
                    f"peak growth season."
                ),
                'vegetation_ids': [r['vegetation_id'] for r in high_risk_items]
            })

        # Seasonal advice
        if current_season in ('spring', 'summer'):
            recommendations.append({
                'priority': 'MEDIUM',
                'action': 'Increase monitoring frequency during growth season',
                'detail': (
                    f"Current season ({current_season}) is peak growth period. "
                    f"Vegetation will grow 2-4x faster than dormant season. "
                    f"Consider monthly visual inspections."
                ),
                'vegetation_ids': []
            })

        # Preventive measures
        if level in ('high', 'critical'):
            recommendations.append({
                'priority': 'MEDIUM',
                'action': 'Install vegetation barriers or growth inhibitors',
                'detail': (
                    'Consider installing root barriers, applying approved '
                    'growth retardants, or replacing nearby vegetation with '
                    'low-growth species to reduce long-term maintenance.'
                ),
                'vegetation_ids': []
            })

        # Long-term planning
        medium_risk_items = [
            r for r in individual_risks
            if r['urgency'] == 'medium_term'
        ]
        if medium_risk_items:
            recommendations.append({
                'priority': 'LOW',
                'action': 'Include in next scheduled maintenance cycle',
                'detail': (
                    f"{len(medium_risk_items)} vegetation item(s) should be "
                    f"addressed in the next routine maintenance window "
                    f"(within 6-12 months)."
                ),
                'vegetation_ids': [r['vegetation_id'] for r in medium_risk_items]
            })

        # Monitoring recommendation
        recommendations.append({
            'priority': 'INFO',
            'action': 'Schedule next image assessment',
            'detail': (
                f"Re-assess this transformer site in "
                f"{self._next_reassessment_months(level)} months or after "
                f"significant weather events (storms, heavy rain periods)."
            ),
            'vegetation_ids': []
        })

        return recommendations

    def _build_timeline(self, individual_risks: list,
                        growth_predictions: list) -> dict:
        """Build a risk timeline showing when issues will occur."""
        events = []

        for risk, prediction in zip(individual_risks, growth_predictions):
            contact_info = prediction['time_to_critical_contact']

            if contact_info.get('already_critical'):
                events.append({
                    'type': 'critical_now',
                    'vegetation_id': risk['vegetation_id'],
                    'label': risk['vegetation_label'],
                    'message': 'Already at critical proximity - immediate risk',
                    'months_from_now': 0
                })
            elif contact_info.get('months') is not None:
                events.append({
                    'type': 'projected_contact',
                    'vegetation_id': risk['vegetation_id'],
                    'label': risk['vegetation_label'],
                    'message': (
                        f"Projected to reach transformer in "
                        f"{contact_info['months']} months "
                        f"({contact_info['estimated_date']})"
                    ),
                    'months_from_now': contact_info['months'],
                    'estimated_date': contact_info['estimated_date'],
                    'season_at_event': contact_info.get('season_at_contact')
                })

        # Sort by urgency (soonest first)
        events.sort(key=lambda e: e['months_from_now'])

        return {
            'critical_events': [e for e in events if e['months_from_now'] <= 3],
            'upcoming_events': [
                e for e in events if 3 < e['months_from_now'] <= 12
            ],
            'long_term_events': [
                e for e in events if e['months_from_now'] > 12
            ],
            'total_risk_events': len(events)
        }

    def _score_to_level(self, score: float) -> str:
        """Convert numeric score to risk level."""
        if score >= 0.8:
            return 'critical'
        elif score >= 0.6:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        elif score >= 0.2:
            return 'low'
        else:
            return 'minimal'

    def _determine_urgency(self, time_to_critical: dict,
                           distance: float) -> str:
        """Determine action urgency."""
        if time_to_critical.get('already_critical') or distance <= 0.5:
            return 'immediate'

        months = time_to_critical.get('months')
        if months is None:
            return 'monitoring'
        elif months <= self.IMMEDIATE_RISK_MONTHS:
            return 'urgent'
        elif months <= self.SHORT_TERM_RISK_MONTHS:
            return 'short_term'
        elif months <= self.MEDIUM_TERM_RISK_MONTHS:
            return 'medium_term'
        else:
            return 'long_term'

    def _build_summary(self, level: str, risks: list,
                       urgency_counts: dict) -> str:
        """Build human-readable risk summary."""
        total = len(risks)

        if level == 'critical':
            return (
                f"CRITICAL: {total} vegetation item(s) detected. "
                f"Immediate outage risk identified. "
                f"{urgency_counts.get('immediate', 0)} require emergency action."
            )
        elif level == 'high':
            return (
                f"HIGH RISK: {total} vegetation item(s) detected with "
                f"significant growth trajectory toward transformer. "
                f"Maintenance action needed within 1-3 months."
            )
        elif level == 'medium':
            return (
                f"MODERATE RISK: {total} vegetation item(s) detected. "
                f"Growth projections indicate potential issues within "
                f"6-12 months. Schedule preventive maintenance."
            )
        else:
            return (
                f"LOW RISK: {total} vegetation item(s) detected at safe "
                f"distance. Continue routine monitoring."
            )

    def _next_assessment_date(self, risk_level: str) -> str:
        """Determine when next assessment should occur."""
        from datetime import timedelta
        months = self._next_reassessment_months(risk_level)
        next_date = datetime.now() + timedelta(days=months * 30)
        return next_date.strftime('%Y-%m-%d')

    def _next_reassessment_months(self, risk_level: str) -> int:
        """Get months until next reassessment based on risk level."""
        intervals = {
            'critical': 1,
            'high': 2,
            'medium': 3,
            'low': 6,
            'minimal': 12
        }
        return intervals.get(risk_level, 6)
