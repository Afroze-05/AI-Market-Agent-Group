const API_BASE_URL = 'http://localhost:8080';

document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const analyzeBtn = document.getElementById('analyze-btn');
    const regenerateBtn = document.getElementById('regenerate-btn');
    const downloadReportBtn = document.getElementById('download-report-btn');
    const startupIdeaInput = document.getElementById('startup-idea');
    const loadingDiv = document.getElementById('loading');
    const resultsSection = document.getElementById('results');
    const historyList = document.getElementById('history-list');
    const historySearch = document.getElementById('history-search');
    const clearHistoryBtn = document.getElementById('clear-history-btn');
    
    // Image Elements
    const generateImageBtn = document.getElementById('generate-image-btn');
    const regenerateImageBtn = document.getElementById('regenerate-image-btn');
    const downloadImageBtn = document.getElementById('download-image-btn');
    const previewImageBtn = document.getElementById('preview-image-btn');
    const brandImage = document.getElementById('brand-image');
    const imagePlaceholder = document.getElementById('image-placeholder');
    const imageActions = document.getElementById('image-actions');
    const imageModal = document.getElementById('image-modal');
    const modalImg = document.getElementById('modal-img');
    const modalClose = document.querySelector('.modal-close');

    let currentAnalysisData = null;
    let fullHistory = [];

    // Initialize
    loadHistory();

    // --- Core Analysis Logic ---
    async function performAnalysis() {
        const idea = startupIdeaInput.value.trim();
        if (!idea) {
            alert('Please enter a startup idea.');
            return;
        }

        // Reset UI
        analyzeBtn.disabled = true;
        loadingDiv.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        
        // FIX 1: Proper Animated Loading workflow
        await showLoadingSequence();

        try {
            const response = await fetch(`${API_BASE_URL}/analyze`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ startup_idea: idea })
            });

            if (!response.ok) throw new Error('Analysis failed');

            const data = await response.json();
            currentAnalysisData = data;
            displayResults(data);
            loadHistory();
            
            regenerateBtn.classList.remove('hidden');
            downloadReportBtn.classList.remove('hidden');
        } catch (error) {
            console.error(error);
            alert('Something went wrong during analysis.');
        } finally {
            analyzeBtn.disabled = false;
            loadingDiv.classList.add('hidden');
        }
    }

    // FIX 1: Show one step at a time with visible text
    async function showLoadingSequence() {
        const steps = ['market', 'competitor', 'psychology', 'risk', 'branding', 'growth'];
        // Reset all steps
        steps.forEach(s => {
            const el = document.getElementById(`step-${s}`);
            el.className = 'step';
            el.querySelector('i').className = getStepIcon(s);
        });

        for (const s of steps) {
            const el = document.getElementById(`step-${s}`);
            el.classList.add('visible', 'active');
            await new Promise(r => setTimeout(r, 1000)); // Visible delay
            el.classList.remove('active');
            el.classList.add('completed');
            el.querySelector('i').className = 'fas fa-check-circle';
        }
    }

    function getStepIcon(step) {
        const icons = {
            market: 'fas fa-chart-bar',
            competitor: 'fas fa-users-viewfinder',
            psychology: 'fas fa-brain',
            risk: 'fas fa-exclamation-triangle',
            branding: 'fas fa-award',
            growth: 'fas fa-seedling'
        };
        return icons[step];
    }

    analyzeBtn.addEventListener('click', performAnalysis);
    regenerateBtn.addEventListener('click', performAnalysis);

    // --- Display Results ---
    function displayResults(data) {
        renderCardContent('market-analysis', data.market_analysis);
        renderCardContent('competitor-insights', data.competitor_insights);
        renderCardContent('customer-psychology', data.customer_psychology);
        renderCardContent('risk-analysis', data.risk_analysis);
        renderCardContent('branding-suggestions', data.branding_suggestions);
        renderCardContent('growth-opportunities', data.growth_opportunities);
        
        renderWorkflow(data.business_workflow);
        renderReferences(data.references);

        // Reset Image Section
        brandImage.src = '';
        imagePlaceholder.classList.remove('hidden');
        imageActions.classList.add('hidden');
        
        resultsSection.classList.remove('hidden');
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }

    // FIX 2: Better formatting for large responses
    function renderCardContent(id, text) {
        const el = document.getElementById(id);
        const lines = text.split('\n').filter(line => line.trim().length > 0);
        let html = '<ul>';
        lines.forEach(line => {
            // Clean up common AI markers like "**" or "-"
            const cleanLine = line.replace(/^\s*[\*\-•]\s*/, '').replace(/\*\*/g, '');
            if (cleanLine.length > 5) {
                html += `<li>${cleanLine}</li>`;
            }
        });
        html += '</ul>';
        el.innerHTML = html;
    }

    function renderWorkflow(workflowText) {
        const container = document.getElementById('business-workflow');
        container.innerHTML = '';
        const steps = workflowText.split('\n').filter(line => line.toLowerCase().includes('step'));
        steps.forEach((step, index) => {
            const div = document.createElement('div');
            div.className = 'workflow-step glass';
            div.textContent = step.replace(/Step \d+:?\s*/i, '').trim();
            container.appendChild(div);
        });
    }

    // FIX 3: Actual direct links for references
    function renderReferences(refText) {
        const container = document.getElementById('references-list');
        container.innerHTML = '';
        const lines = refText.split('\n').filter(line => line.trim().length > 5);
        
        lines.forEach(line => {
            let type = 'Google';
            let icon = 'fab fa-google';
            let url = 'https://www.google.com';
            
            const lowerLine = line.toLowerCase();
            const idea = startupIdeaInput.value.trim();

            if (lowerLine.includes('youtube')) {
                type = 'YouTube'; icon = 'fab fa-youtube';
                url = `https://www.youtube.com/results?search_query=${encodeURIComponent(idea + ' marketing strategy')}`;
            } else if (lowerLine.includes('instagram')) {
                type = 'Instagram'; icon = 'fab fa-instagram';
                url = `https://www.instagram.com/explore/tags/${encodeURIComponent(idea.split(' ')[0])}/`;
            } else if (lowerLine.includes('trends')) {
                type = 'Google Trends'; icon = 'fas fa-chart-line';
                url = `https://trends.google.com/trends/explore?q=${encodeURIComponent(idea)}`;
            } else if (lowerLine.includes('competitor') || lowerLine.includes('check out')) {
                type = 'Competitor'; icon = 'fas fa-globe';
                url = `https://www.google.com/search?q=${encodeURIComponent(idea + ' competitors')}`;
            }

            const a = document.createElement('a');
            a.className = 'ref-card glass';
            a.href = url;
            a.target = '_blank';
            a.innerHTML = `
                <div class="ref-title"><i class="${icon}"></i> ${type}</div>
                <div class="ref-desc">${line.replace(/\[.*?\]/, '').trim()}</div>
            `;
            container.appendChild(a);
        });
    }

    // --- Image Logic (FIX 4, 5, 6) ---
    async function handleGenerateImage() {
        const idea = startupIdeaInput.value.trim();
        if (!idea) {
            alert('Please enter a startup idea first.');
            return;
        }

        // UI state
        generateImageBtn.disabled = true;
        generateImageBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating AI Logo...';
        imagePlaceholder.classList.remove('hidden');
        imageActions.classList.add('hidden');
        brandImage.classList.add('hidden');

        try {
            const response = await fetch(`${API_BASE_URL}/generate-image`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt: idea })
            });

            if (!response.ok) throw new Error('Image generation failed');

            const data = await response.json();
            if (data.success && data.image) {
                // Success: Display the image
                brandImage.src = data.image;
                brandImage.onload = () => {
                    brandImage.classList.remove('hidden');
                    imagePlaceholder.classList.add('hidden');
                    imageActions.classList.remove('hidden');
                };
            } else {
                throw new Error(data.error || 'Unknown error');
            }
        } catch (error) {
            console.error('Image Generation Error:', error);
            alert('Failed to generate image: ' + error.message);
        } finally {
            generateImageBtn.disabled = false;
            generateImageBtn.innerHTML = '<i class="fas fa-paint-brush"></i> Generate Brand Visual';
        }
    }

    generateImageBtn.addEventListener('click', handleGenerateImage);
    regenerateImageBtn.addEventListener('click', handleGenerateImage);
    
    downloadImageBtn.addEventListener('click', () => {
        if (!brandImage.src) return;
        const link = document.createElement('a');
        link.href = brandImage.src;
        link.download = `MarketMind_Brand_${new Date().getTime()}.webp`;
        link.click();
    });

    previewImageBtn.addEventListener('click', () => {
        if (!brandImage.src) return;
        modalImg.src = brandImage.src;
        imageModal.style.display = 'flex';
    });

    modalClose.addEventListener('click', () => imageModal.style.display = 'none');
    window.onclick = (e) => { if (e.target == imageModal) imageModal.style.display = 'none'; };

    // --- History Logic ---
    async function loadHistory() {
        try {
            const response = await fetch(`${API_BASE_URL}/history`);
            fullHistory = await response.json();
            renderHistory(fullHistory);
        } catch (error) {
            console.error('History load error:', error);
        }
    }

    function renderHistory(items) {
        historyList.innerHTML = '';
        items.forEach(item => {
            const div = document.createElement('div');
            div.className = 'history-item';
            div.innerHTML = `
                <div class="timestamp">${new Date(item.created_at).toLocaleDateString()}</div>
                <div class="query">${item.user_input}</div>
                <button class="delete-btn" onclick="event.stopPropagation(); deleteHistoryItem(${item.id})">
                    <i class="fas fa-times"></i>
                </button>
            `;
            div.onclick = () => {
                startupIdeaInput.value = item.user_input;
                const data = JSON.parse(item.response);
                currentAnalysisData = data;
                displayResults(data);
                document.querySelectorAll('.history-item').forEach(el => el.classList.remove('active'));
                div.classList.add('active');
                regenerateBtn.classList.remove('hidden');
                downloadReportBtn.classList.remove('hidden');
            };
            historyList.appendChild(div);
        });
    }

    historySearch.addEventListener('input', (e) => {
        const term = e.target.value.toLowerCase();
        const filtered = fullHistory.filter(item => item.user_input.toLowerCase().includes(term));
        renderHistory(filtered);
    });

    window.deleteHistoryItem = async (id) => {
        if (!confirm('Delete this item?')) return;
        try {
            await fetch(`${API_BASE_URL}/history/${id}`, { method: 'DELETE' });
            loadHistory();
        } catch (error) { alert('Failed to delete.'); }
    };

    clearHistoryBtn.addEventListener('click', async () => {
        if (!confirm('Clear all history?')) return;
        try {
            await fetch(`${API_BASE_URL}/history`, { method: 'DELETE' });
            loadHistory();
        } catch (error) { alert('Failed to clear.'); }
    });

    // --- Download Report ---
    downloadReportBtn.addEventListener('click', () => {
        if (!currentAnalysisData) return;
        let content = `MARKETMIND AI - REPORT\nIdea: ${startupIdeaInput.value}\n\n`;
        ['market_analysis', 'competitor_insights', 'customer_psychology', 'risk_analysis', 'branding_suggestions', 'growth_opportunities'].forEach(key => {
            content += `${key.toUpperCase().replace('_', ' ')}\n${currentAnalysisData[key]}\n\n`;
        });
        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `Report_${new Date().getTime()}.txt`;
        link.click();
    });
});
