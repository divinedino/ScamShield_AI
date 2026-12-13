document.addEventListener('DOMContentLoaded', () => {
    // UI elements
    const messageInput = document.getElementById('message-input');
    const charCounter = document.getElementById('char-counter');
    const clearBtn = document.getElementById('clear-btn');
    const analyzeBtn = document.getElementById('analyze-btn');
    const presetPills = document.querySelectorAll('.preset-pill');
    
    const resultsIdle = document.getElementById('results-idle');
    const resultsLoading = document.getElementById('results-loading');
    const resultsActive = document.getElementById('results-active');
    
    const riskPercentage = document.getElementById('risk-percentage');
    const gaugeFill = document.getElementById('gauge-fill');
    const scamBadge = document.getElementById('scam-badge');
    const scamCategory = document.getElementById('scam-category');
    const verdictVal = document.getElementById('verdict-val');
    const highlightedTextBox = document.getElementById('highlighted-text-box');
    const explanationText = document.getElementById('explanation-text');
    const chartBarsContainer = document.getElementById('chart-bars-container');
    const globalKeywordsContainer = document.getElementById('global-keywords-container');

    // Const for SVG circle circumference (2 * PI * r = 2 * 3.14159 * 40 = 251.2)
    const GAUGE_CIRCUMFERENCE = 251.2;

    function updateCounter(text) {
        const words = text.trim() ? text.trim().split(/\s+/).length : 0;
        charCounter.textContent = `${text.length} chars · ${words} words`;
    }

    // Character & word counter (unlimited length)
    messageInput.addEventListener('input', () => {
        updateCounter(messageInput.value);
    });

    // Clear input
    clearBtn.addEventListener('click', () => {
        messageInput.value = '';
        updateCounter('');
        resetResultsUI();
    });

    // Preset examples click
    presetPills.forEach(pill => {
        pill.addEventListener('click', () => {
            const text = pill.getAttribute('data-text');
            messageInput.value = text;
            updateCounter(text);
            analyzeMessage(text);
        });
    });

    // Analyze button click
    analyzeBtn.addEventListener('click', () => {
        const text = messageInput.value.trim();
        if (!text) {
            alert('Please enter a message to analyze.');
            return;
        }
        analyzeMessage(text);
    });

    // Reset UI to idle state
    function resetResultsUI() {
        resultsActive.classList.add('hidden');
        resultsLoading.classList.add('hidden');
        resultsIdle.classList.remove('hidden');
    }

    // Call detection API
    async function analyzeMessage(text) {
        // Show loading state
        resultsIdle.classList.add('hidden');
        resultsActive.classList.add('hidden');
        resultsLoading.classList.remove('hidden');

        try {
            const response = await fetch('/api/detect', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: text })
            });

            if (!response.ok) {
                throw new Error('Failed to analyze the message.');
            }

            const data = await response.json();
            renderResults(text, data);
        } catch (error) {
            console.error('Error:', error);
            alert('Error running scam analysis. Is the FastAPI server running?');
            resetResultsUI();
        }
    }

    // Format highlighted text using risk keywords
    function highlightRiskTerms(originalText, riskTerms) {
        if (!riskTerms || riskTerms.length === 0) {
            return escapeHTML(originalText);
        }

        // Sort terms by length descending to match phrases before individual words
        const sortedTerms = [...riskTerms].sort((a, b) => b.word.length - a.word.length);
        
        let highlighted = escapeHTML(originalText);

        // Escape regular expression special characters
        const escapeRegExp = (string) => {
            return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        };

        sortedTerms.forEach(term => {
            const termEscaped = escapeRegExp(term.word);
            // Case-insensitive replacement matching complete word or phrase
            const regex = new RegExp(`\\b(${termEscaped})\\b`, 'gi');
            
            // To prevent double-wrapping terms that contain other terms, we use a placeholder representation
            // or replace in a single pass. For simple local tool, replacing matched terms works if we do it carefully.
            // A simple regex replacement:
            highlighted = highlighted.replace(regex, (match) => {
                return `<span class="scam-highlight" data-score-label="Risk Weight: +${term.score.toFixed(2)}">${match}</span>`;
            });
        });

        return highlighted;
    }

    // Escape HTML helper
    function escapeHTML(str) {
        return str
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

    // Render results on the UI
    function renderResults(originalText, data) {
        resultsLoading.classList.add('hidden');
        resultsActive.classList.remove('hidden');

        const prob = data.scam_probability;
        const percentage = Math.round(prob * 100);
        
        // 1. Update Gauge
        riskPercentage.textContent = `${percentage}%`;
        const offset = GAUGE_CIRCUMFERENCE - (prob * GAUGE_CIRCUMFERENCE);
        gaugeFill.style.strokeDashoffset = offset;
        
        // Set Gauge colors depending on risk
        let colorClass = '';
        let strokeColor = '';
        let verdictText = '';
        
        if (prob >= 0.70) {
            strokeColor = 'var(--neon-red)';
            colorClass = 'verdict-high';
            verdictText = 'High Scam Risk';
            scamBadge.textContent = 'SUSPECTED SCAM';
            scamBadge.className = 'result-badge alert';
        } else if (prob >= 0.40) {
            strokeColor = 'var(--neon-yellow)';
            colorClass = 'verdict-medium';
            verdictText = 'Suspicious / Medium Risk';
            scamBadge.textContent = 'SUSPICIOUS MESSAGE';
            scamBadge.className = 'result-badge warning';
        } else {
            strokeColor = 'var(--neon-green)';
            colorClass = 'verdict-low';
            verdictText = 'Safe / Low Risk';
            scamBadge.textContent = 'SAFE MESSAGE';
            scamBadge.className = 'result-badge safe';
        }
        
        gaugeFill.style.stroke = strokeColor;
        verdictVal.textContent = verdictText;
        verdictVal.className = colorClass;

        // 2. Set Category & Explanation
        scamCategory.textContent = data.category;
        
        // Render explanation (bolding markdown asterisks)
        let explanationHtml = escapeHTML(data.explanation);
        explanationHtml = explanationHtml.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        explanationText.innerHTML = explanationHtml;

        // 3. Highlighted text
        highlightedTextBox.innerHTML = highlightRiskTerms(originalText, data.risk_terms);

        // 4. Render Chart Bars
        chartBarsContainer.innerHTML = '';
        if (data.risk_terms && data.risk_terms.length > 0) {
            // Find max score to normalize chart widths
            const maxScore = Math.max(...data.risk_terms.map(t => t.score));
            
            data.risk_terms.forEach(term => {
                const widthPercent = maxScore > 0 ? (term.score / maxScore) * 100 : 0;
                const row = document.createElement('div');
                row.className = 'chart-bar-row';
                row.innerHTML = `
                    <div class="bar-label-info">
                        <span class="bar-word">${escapeHTML(term.word)}</span>
                        <span class="bar-val">+${term.score.toFixed(2)}</span>
                    </div>
                    <div class="bar-bg">
                        <div class="bar-fill" style="width: 0%"></div>
                    </div>
                `;
                chartBarsContainer.appendChild(row);
                
                // Animate bar filling
                setTimeout(() => {
                    row.querySelector('.bar-fill').style.width = `${widthPercent}%`;
                }, 100);
            });
        } else {
            chartBarsContainer.innerHTML = '<p style="color: var(--text-muted); font-size: 0.82rem; font-style: italic;">No specific risk terms triggered classification.</p>';
        }
    }

    // Load global model info
    async function loadModelInfo() {
        try {
            const response = await fetch('/api/model-info');
            if (!response.ok) return;
            const data = await response.json();
            
            if (data.status === 'Loaded' && data.top_scam_features) {
                globalKeywordsContainer.innerHTML = '';
                data.top_scam_features.forEach(feat => {
                    const badge = document.createElement('span');
                    badge.className = 'keyword-badge';
                    badge.innerHTML = `
                        <span class="word-text">${escapeHTML(feat.word)}</span>
                        <span class="coef-score">+${feat.coefficient.toFixed(2)}</span>
                    `;
                    globalKeywordsContainer.appendChild(badge);
                });
            } else {
                globalKeywordsContainer.innerHTML = '<span class="loading-inline">Model loaded, run training script to see coefficients.</span>';
            }
        } catch (error) {
            console.error('Error fetching model info:', error);
            globalKeywordsContainer.innerHTML = '<span class="loading-inline">Failed to load global coefficients. API offline.</span>';
        }
    }

    // Initialize model info
    loadModelInfo();
});
