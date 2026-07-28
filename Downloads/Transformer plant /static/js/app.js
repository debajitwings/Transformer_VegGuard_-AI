/**
 * Transformer Vegetation Risk Assessment - Frontend Application
 */

document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const imagePreview = document.getElementById('image-preview');
    const previewImg = document.getElementById('preview-img');
    const removeBtn = document.getElementById('remove-image');
    const analyzeBtn = document.getElementById('analyze-btn');
    const loadingSection = document.getElementById('loading');
    const resultsSection = document.getElementById('results');

    let selectedFile = null;

    // Drag and drop handlers
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) handleFile(files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleFile(e.target.files[0]);
    });

    removeBtn.addEventListener('click', () => {
        selectedFile = null;
        imagePreview.classList.add('hidden');
        dropZone.classList.remove('hidden');
        analyzeBtn.disabled = true;
    });

    analyzeBtn.addEventListener('click', analyzeImage);

    // Sample image click handlers
    document.querySelectorAll('.sample-card').forEach(card => {
        card.addEventListener('click', async () => {
            const sampleName = card.dataset.sample;
            const imgSrc = card.querySelector('img').src;

            // Show preview
            previewImg.src = imgSrc;
            imagePreview.classList.remove('hidden');
            dropZone.classList.add('hidden');

            // Fetch sample image as file
            try {
                const response = await fetch(`/static/images/${sampleName}.jpg`);
                const blob = await response.blob();
                selectedFile = new File([blob], `${sampleName}.jpg`, { type: 'image/jpeg' });
                analyzeBtn.disabled = false;

                // Scroll to upload section
                document.getElementById('upload-section').scrollIntoView({ behavior: 'smooth' });
            } catch (err) {
                console.error('Failed to load sample:', err);
            }
        });
    });

    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please upload an image file.');
            return;
        }

        selectedFile = file;

        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            imagePreview.classList.remove('hidden');
            dropZone.classList.add('hidden');
            analyzeBtn.disabled = false;
        };
        reader.readAsDataURL(file);
    }

    async function analyzeImage() {
        if (!selectedFile) return;

        // Show loading
        loadingSection.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        analyzeBtn.disabled = true;

        const formData = new FormData();
        formData.append('image', selectedFile);

        const season = document.getElementById('season-select').value;
        if (season !== 'auto') formData.append('season', season);

        const lat = document.getElementById('latitude').value;
        const lon = document.getElementById('longitude').value;
        if (lat) formData.append('latitude', lat);
        if (lon) formData.append('longitude', lon);

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                displayResults(data);
            } else {
                alert(`Analysis failed: ${data.error}`);
            }
        } catch (error) {
            alert(`Error: ${error.message}`);
        } finally {
            loadingSection.classList.add('hidden');
            analyzeBtn.disabled = false;
        }
    }

    function displayResults(data) {
        resultsSection.classList.remove('hidden');

        // Risk banner
        const riskAssessment = data.risk_assessment;
        const banner = document.getElementById('risk-banner');
        banner.className = `risk-banner ${riskAssessment.overall_risk_level}`;

        const riskIcons = {
            critical: '🚨', high: '⚠️', medium: '⚡', low: '✅', minimal: '🟢'
        };

        document.getElementById('risk-icon').textContent = riskIcons[riskAssessment.overall_risk_level] || '❓';
        document.getElementById('risk-level-text').textContent = `${riskAssessment.overall_risk_level} Risk`;
        document.getElementById('risk-summary').textContent = riskAssessment.risk_summary;
        document.getElementById('risk-score-value').textContent = riskAssessment.overall_risk_score.toFixed(2);

        // Vegetation list
        displayVegetation(data.vegetation_detected, riskAssessment.individual_vegetation_risks);

        // Timeline
        displayTimeline(riskAssessment.timeline);

        // Recommendations
        displayRecommendations(riskAssessment.recommendations);

        // AI Insights (from Bedrock)
        if (data.ai_insights) {
            displayAIInsights(data.ai_insights, data.analysis_method);
        }

        // Growth details
        displayGrowthDetails(data.growth_predictions);

        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }

    function displayVegetation(vegetation, risks) {
        const container = document.getElementById('vegetation-list');
        container.innerHTML = '';

        if (!vegetation || vegetation.length === 0) {
            container.innerHTML = '<p style="color: var(--grey-600)">No significant vegetation detected.</p>';
            return;
        }

        vegetation.forEach((veg, idx) => {
            const risk = risks[idx] || {};
            const zoneClass = veg.proximity_zone;

            const item = document.createElement('div');
            item.className = 'vegetation-item';
            item.innerHTML = `
                <div class="veg-header">
                    <span class="veg-type">#${veg.id} ${veg.label}</span>
                    <span class="veg-badge ${zoneClass}">${zoneClass}</span>
                </div>
                <div class="veg-details">
                    <span>📏 Distance: ${veg.estimated_distance_from_transformer_m}m</span>
                    <span>📐 Height: ${veg.estimated_current_height_m}m</span>
                    <span>🎯 Confidence: ${(veg.confidence * 100).toFixed(0)}%</span>
                    <span>🌱 Density: ${veg.density}</span>
                    <span>📍 Position: ${veg.position}</span>
                    <span>⚠️ Risk: ${risk.risk_level || 'N/A'}</span>
                </div>
            `;
            container.appendChild(item);
        });
    }

    function displayTimeline(timeline) {
        const container = document.getElementById('timeline-content');
        container.innerHTML = '';

        if (!timeline || timeline.total_risk_events === 0) {
            container.innerHTML = '<p style="color: var(--grey-600)">No critical timeline events projected.</p>';
            return;
        }

        // Critical events
        if (timeline.critical_events && timeline.critical_events.length > 0) {
            timeline.critical_events.forEach(event => {
                container.appendChild(createTimelineEvent(event, 'critical'));
            });
        }

        // Upcoming events
        if (timeline.upcoming_events && timeline.upcoming_events.length > 0) {
            timeline.upcoming_events.forEach(event => {
                container.appendChild(createTimelineEvent(event, 'upcoming'));
            });
        }

        // Long-term events
        if (timeline.long_term_events && timeline.long_term_events.length > 0) {
            timeline.long_term_events.forEach(event => {
                container.appendChild(createTimelineEvent(event, 'long-term'));
            });
        }
    }

    function createTimelineEvent(event, type) {
        const div = document.createElement('div');
        div.className = `timeline-event ${type}`;
        div.innerHTML = `
            <div class="event-label">${event.label}</div>
            <div class="event-detail">${event.message}</div>
        `;
        return div;
    }

    function displayRecommendations(recommendations) {
        const container = document.getElementById('recommendations');
        container.innerHTML = '';

        if (!recommendations || recommendations.length === 0) {
            container.innerHTML = '<p style="color: var(--grey-600)">No specific recommendations at this time.</p>';
            return;
        }

        recommendations.forEach(rec => {
            const item = document.createElement('div');
            item.className = `recommendation-item ${rec.priority}`;
            item.innerHTML = `
                <div class="rec-priority">${rec.priority}</div>
                <div class="rec-action">${rec.action}</div>
                <div class="rec-detail">${rec.detail}</div>
            `;
            container.appendChild(item);
        });
    }

    function displayGrowthDetails(predictions) {
        const container = document.getElementById('growth-details');
        container.innerHTML = '';

        if (!predictions || predictions.length === 0) {
            container.innerHTML = '<p style="color: var(--grey-600)">No growth predictions available.</p>';
            return;
        }

        predictions.forEach(pred => {
            const section = document.createElement('div');
            section.style.marginBottom = '1.5rem';

            const title = document.createElement('h4');
            title.style.marginBottom = '0.5rem';
            title.textContent = `Vegetation #${pred.vegetation_id} - ${pred.vegetation_type.replace('_', ' ')}`;
            section.appendChild(title);

            // Summary info
            const info = document.createElement('p');
            info.style.cssText = 'font-size: 0.85rem; color: var(--grey-600); margin-bottom: 0.5rem;';
            info.textContent = `Current: ${pred.current_height_m}m height, ${pred.current_distance_m}m from transformer | ` +
                `12-month projection: ${pred.projected_height_12_months}m height, ${pred.projected_distance_12_months}m distance`;
            section.appendChild(info);

            // Seasonal growth table
            const table = document.createElement('table');
            table.className = 'growth-table';
            table.innerHTML = `
                <thead>
                    <tr>
                        <th>Season</th>
                        <th>Height/Month</th>
                        <th>Lateral/Month</th>
                        <th>Quarterly Height</th>
                        <th>Quarterly Lateral</th>
                        <th>Intensity</th>
                    </tr>
                </thead>
                <tbody>
                    ${Object.entries(pred.seasonal_growth_summary).map(([season, data]) => `
                        <tr>
                            <td style="text-transform: capitalize">${season}</td>
                            <td>${data.height_growth_per_month_m}m</td>
                            <td>${data.lateral_spread_per_month_m}m</td>
                            <td>${data.quarterly_height_m}m</td>
                            <td>${data.quarterly_lateral_m}m</td>
                            <td><span class="intensity-badge ${data.growth_intensity}">${data.growth_intensity.replace('_', ' ')}</span></td>
                        </tr>
                    `).join('')}
                </tbody>
            `;
            section.appendChild(table);

            // Time to critical
            const contact = pred.time_to_critical_contact;
            const contactDiv = document.createElement('p');
            contactDiv.style.cssText = 'margin-top: 0.5rem; font-weight: 600; font-size: 0.9rem;';
            if (contact.already_critical) {
                contactDiv.innerHTML = '🚨 <span style="color: var(--danger)">ALREADY AT CRITICAL PROXIMITY</span>';
            } else if (contact.months !== null) {
                contactDiv.innerHTML = `⏱️ Estimated contact in <strong>${contact.months} months</strong> (${contact.estimated_date}) during ${contact.season_at_contact}`;
            } else {
                contactDiv.innerHTML = '✅ Not projected to reach critical distance within 24 months';
            }
            section.appendChild(contactDiv);

            container.appendChild(section);
        });
    }

    function displayAIInsights(insights, method) {
        const card = document.getElementById('ai-insights-card');
        const container = document.getElementById('ai-insights');

        if (!insights) {
            card.classList.add('hidden');
            return;
        }

        card.classList.remove('hidden');
        container.innerHTML = '';

        // Analysis method badge
        const methodBadge = document.createElement('div');
        methodBadge.style.cssText = 'margin-bottom: 1rem; padding: 0.5rem 1rem; background: #e8f5e9; border-radius: 8px; font-size: 0.85rem;';
        methodBadge.innerHTML = `<strong>Analysis Engine:</strong> ${method === 'bedrock_claude' ? '🧠 Amazon Bedrock - Claude Vision AI' : '📐 Local OpenCV Analysis'}`;
        container.appendChild(methodBadge);

        // Risk narrative
        if (insights.risk_narrative) {
            const narrative = document.createElement('div');
            narrative.style.cssText = 'padding: 1rem; background: var(--grey-50); border-radius: 8px; margin-bottom: 1rem; border-left: 4px solid var(--primary);';
            narrative.innerHTML = `<strong>AI Risk Narrative:</strong><br>${insights.risk_narrative}`;
            container.appendChild(narrative);
        }

        // Details grid
        const grid = document.createElement('div');
        grid.style.cssText = 'display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem;';

        if (insights.transformer_type) {
            grid.innerHTML += `<div class="insight-item"><span class="insight-label">Transformer Type</span><span class="insight-value">${insights.transformer_type}</span></div>`;
        }
        if (insights.transformer_condition) {
            grid.innerHTML += `<div class="insight-item"><span class="insight-label">Condition</span><span class="insight-value">${insights.transformer_condition}</span></div>`;
        }
        if (insights.overall_encroachment) {
            grid.innerHTML += `<div class="insight-item"><span class="insight-label">Encroachment Level</span><span class="insight-value">${insights.overall_encroachment}</span></div>`;
        }
        if (insights.environment) {
            grid.innerHTML += `<div class="insight-item"><span class="insight-label">Environment</span><span class="insight-value">${insights.environment}</span></div>`;
        }
        container.appendChild(grid);

        // Immediate hazards
        if (insights.immediate_hazards && insights.immediate_hazards.length > 0) {
            const hazards = document.createElement('div');
            hazards.style.cssText = 'margin-top: 1rem; padding: 1rem; background: var(--danger-light); border-radius: 8px;';
            hazards.innerHTML = `<strong>⚠️ Immediate Hazards:</strong><ul style="margin-top: 0.5rem; padding-left: 1.5rem;">${insights.immediate_hazards.map(h => `<li>${h}</li>`).join('')}</ul>`;
            container.appendChild(hazards);
        }

        // Clearance actions
        if (insights.clearance_actions && insights.clearance_actions.length > 0) {
            const actions = document.createElement('div');
            actions.style.cssText = 'margin-top: 1rem; padding: 1rem; background: var(--info-light); border-radius: 8px;';
            actions.innerHTML = `<strong>🔧 AI-Recommended Clearance Actions:</strong><ul style="margin-top: 0.5rem; padding-left: 1.5rem;">${insights.clearance_actions.map(a => `<li>${a}</li>`).join('')}</ul>`;
            container.appendChild(actions);
        }
    }
});
