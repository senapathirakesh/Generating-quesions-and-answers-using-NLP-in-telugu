// Main application logic for Telugu NLP Question-Answer Generator

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const teluguInput = document.getElementById('teluguInput');
const processBtn = document.getElementById('processBtn');
const loading = document.getElementById('loading');
const resultsSection = document.getElementById('resultsSection');
const qaResults = document.getElementById('qaResults');
const errorDiv = document.getElementById('error');

// Sample Telugu text for testing
const sampleTeluguText = `తెలంగాణ రాష్ట్రం 2014 లో ఏర్పడింది. హైదరాబాద్ ఈ రాష్ట్ర రాజధాని. రాము ఒక మంచి విద్యార్థి.`;

// Set sample text on page load
window.addEventListener('load', () => {
    teluguInput.value = sampleTeluguText;
});

// Process Telugu text and generate Q&A using Python backend
async function processTeluguText() {
    const text = teluguInput.value.trim();
    
    // Clear previous results and errors
    clearResults();
    hideError();
    
    // Basic client-side validation
    if (!text || text.length === 0) {
        showError("దయచేసి తెలుగు పేరాను నమోదు చేయండి");
        return;
    }
    
    if (text.length < 20) {
        showError("పేరా కనీసం 20 అక్షరాలు ఉండాలి");
        return;
    }
    
    // Show loading state
    showLoading();
    
    try {
        // Call Python backend API
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'API request failed');
        }
        
        if (data.success) {
            displayResults(data.qa_pairs);
        } else {
            showError(data.error || 'ప్రశ్నలను జనరేట్ చేయడంలో విఫలమైంది');
        }
        
    } catch (error) {
        console.error('API Error:', error);
        showError('సర్వర్‌కు కనెక్ట్ చేయడంలో లోపం. దయచేసి బ్యాకెండ్ సర్వర్ నడుపుతున్నారో లేదో తనిఖీ చేయండి.');
    } finally {
        hideLoading();
    }
}

// Display generated questions and answers
function displayResults(questions) {
    if (questions.length === 0) {
        showError('ప్రశ్నలను జనరేట్ చేయడంలో విఫలమైంది. దయచేసి వేరే పేరాను ప్రయత్నించండి.');
        return;
    }
    
    qaResults.innerHTML = '';
    
    questions.forEach((qa, index) => {
        const qaElement = document.createElement('div');
        qaElement.className = 'qa-item';
        qaElement.innerHTML = `
            <h3>${index + 1}. ${qa.question}</h3>
            <p><strong>జవాబు:</strong> ${qa.answer}</p>
        `;
        qaResults.appendChild(qaElement);
    });
    
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Show loading animation
function showLoading() {
    loading.style.display = 'block';
    processBtn.disabled = true;
}

// Hide loading animation
function hideLoading() {
    loading.style.display = 'none';
    processBtn.disabled = false;
}

// Show error message
function showError(message) {
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

// Hide error message
function hideError() {
    errorDiv.style.display = 'none';
}

// Clear previous results
function clearResults() {
    qaResults.innerHTML = '';
    resultsSection.style.display = 'none';
}

// Event listeners
processBtn.addEventListener('click', processTeluguText);

// Handle Enter key in textarea
teluguInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
        processTeluguText();
    }
});

// Add some utility functions for better user experience
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('కాపీ చేయబడింది!');
    }).catch(err => {
        console.error('Copy failed:', err);
    });
}

// Add keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl+Enter to process
    if (e.ctrlKey && e.key === 'Enter') {
        processTeluguText();
    }
    
    // Escape to clear input
    if (e.key === 'Escape') {
        teluguInput.value = '';
        clearResults();
        hideError();
    }
});

// Add responsive design enhancements
function checkMobile() {
    if (window.innerWidth < 768) {
        document.body.classList.add('mobile');
    } else {
        document.body.classList.remove('mobile');
    }
}

window.addEventListener('resize', checkMobile);
checkMobile();

// Export for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        processTeluguText,
        displayResults,
        showError,
        hideError
    };
}
