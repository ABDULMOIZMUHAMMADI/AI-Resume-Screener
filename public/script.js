// script.js - Extreme Robustness Edition
let currentMode = 'resume';

function showView(viewId) {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('onclick')?.includes(`'${viewId}'`)) link.classList.add('active');
    });
    document.querySelectorAll('.view-section').forEach(section => section.classList.remove('active'));
    const target = document.getElementById(`${viewId}-view`);
    if (target) target.classList.add('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

async function runAnalysis() {
    console.log("Starting Analysis...");
    const fileInput = document.getElementById('resume-file');
    const loading = document.getElementById('loading');
    const resultsSection = document.getElementById('results-section');
    const sidebarResults = document.getElementById('sidebar-results');
    const introPlaceholder = document.getElementById('intro-placeholder');

    if (!fileInput || !fileInput.files[0]) {
        return;
    }

    loading.style.display = 'block';
    resultsSection.style.display = 'none';
    sidebarResults.style.display = 'none';
    if(introPlaceholder) introPlaceholder.style.display = 'none';

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    try {
        const response = await fetch('/api/analyze/ats', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error(`HTTP Error: ${response.status}`);

        const data = await response.json();
        console.log("Data Received:", data);

        if (data.error) {
            alert(`Analysis Error: ${data.error}`);
            return;
        }

        renderResults(data.gemini_insights);
        resultsSection.style.display = 'block';
        sidebarResults.style.display = 'block';
    } catch (error) {
        console.error("Critical Failure:", error);
        alert(`System failure: ${error.message}. Ensure the backend server is running.`);
        if(introPlaceholder) introPlaceholder.style.display = 'block';
    } finally {
        loading.style.display = 'none';
    }
}

function renderResults(insights) {
    const mainContainer = document.getElementById('results-container');
    const sidebarNav = document.getElementById('nav-categories-list');
    
    document.getElementById('total-score').innerHTML = `<span class="score-number animated-score" data-target="${insights.overall_score || 0}">0</span>`;
    document.getElementById('total-issues').innerText = `${insights.total_issues || 0} Issues`;
    
    if (!mainContainer || !sidebarNav) return;
    
    mainContainer.innerHTML = '';
    sidebarNav.innerHTML = '';

    const formatKeyToName = (k) => k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

    if(insights.categories) {
        for (const [key, category] of Object.entries(insights.categories)) {
            const printableName = formatKeyToName(key);
            
            // Build Sidebar Nav Links
            sidebarNav.innerHTML += `
                <li class="nav-category-item" onclick="scrollToSection('${key}')">
                    <div class="nav-category-title">
                        <span>${printableName}</span>
                        <span style="font-weight: 700;"><span class="score-number animated-score" data-target="${category.score}">0</span>%</span>
                    </div>
                </li>
            `;

            // Build Main Content View
            let itemsHtml = (category.items || []).map(item => {
                const isGood = item.issue_count === 0;
                const badgeClass = isGood ? 'verdict-good' : 'verdict-warn';
                
                let bulletsHtml = '';
                if (item.offending_bullets && item.offending_bullets.length > 0) {
                    bulletsHtml = '<div class="offending-bullets-list">' + 
                        item.offending_bullets.map(b => `<div class="offending-bullet">${b}</div>`).join('') +
                    '</div>';
                }

                return `
                    <div class="issue-item">
                        <div class="issue-header">
                            <span class="issue-title">${item.name}</span>
                        </div>
                        ${item.description ? `<p class="issue-description">${item.description}</p>` : ''}
                        
                        <div class="verdict-box ${badgeClass}">
                            <div style="display: flex; gap: 1.5rem; align-items: flex-start;">
                                ${!isGood ? `<div class="issue-count-big">${item.issue_count}</div>` : ''}
                                <div>
                                    <h4 class="verdict-title">${item.verdict_title || (isGood ? 'Good Job!' : 'Heads up!')}</h4>
                                    <p class="verdict-details">${item.details || ''}</p>
                                </div>
                            </div>
                        </div>
                        
                        ${bulletsHtml}
                    </div>
                `;
            }).join('');

            mainContainer.innerHTML += `
               <div class="category-block" id="section-${key}">
                   <div class="category-header">
                       <h3 style="font-size: 1.8rem; color: #fff; font-family: 'Outfit'; text-transform: uppercase;">${printableName}</h3>
                       <div class="category-score-circle"><span class="score-number animated-score" data-target="${category.score}">0</span>%</div>
                   </div>
                   <div class="category-items">
                       ${itemsHtml}
                   </div>
               </div>
            `;
        }
    }
    
    // Trigger animation after render
    setTimeout(animateScores, 100);
}

function animateScores() {
    const animatedElements = document.querySelectorAll('.animated-score');
    animatedElements.forEach(el => {
        const target = parseInt(el.getAttribute('data-target')) || 0;
        let current = 0;
        const duration = 1200; // ms
        const increment = target / (duration / 20); // 20ms frames
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                el.innerText = target;
                clearInterval(timer);
            } else {
                el.innerText = Math.floor(current);
            }
        }, 20);
    });
}

function scrollToSection(key) {
    const el = document.getElementById(`section-${key}`);
    if(el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // We remove initial view toggling to start strictly on the analyzer view if we want, 
    // but we can preserve the original function
    showView('analyzer');
});

