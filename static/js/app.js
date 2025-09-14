// Custom JavaScript for Algorithm Complexity Analyzer

// Global variables
let codeEditor = null;
let currentLanguage = 'python';

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeCodeEditor();
    initializeFormHandling();
    initializeLanguageSelector();
    initializeSmoothScrolling();
    initializeTooltips();
    initializeAnimations();
});

// Initialize CodeMirror editor
function initializeCodeEditor() {
    const codeTextarea = document.getElementById('codeEditor');
    if (!codeTextarea) return;

    codeEditor = CodeMirror.fromTextArea(codeTextarea, {
        lineNumbers: true,
        mode: 'python',
        theme: 'monokai',
        autoCloseBrackets: true,
        matchBrackets: true,
        indentUnit: 4,
        lineWrapping: true,
        extraKeys: {
            "Ctrl-Space": "autocomplete",
            "Tab": function(cm) {
                if (cm.somethingSelected()) {
                    cm.indentSelection("add");
                } else {
                    cm.replaceSelection("    ");
                }
            }
        },
        placeholder: "Paste your algorithm code here..."
    });

    // Don't set any initial code - start completely empty

    // Auto-resize editor
    codeEditor.on('changes', function() {
        const lineCount = codeEditor.lineCount();
        const minHeight = 300;
        const maxHeight = 600;
        const lineHeight = 20;
        const newHeight = Math.max(minHeight, Math.min(maxHeight, lineCount * lineHeight));
        
        codeEditor.setSize(null, newHeight);
    });

    // Update form on editor change with debounce
    let validationTimeout;
    codeEditor.on('change', function() {
        clearTimeout(validationTimeout);
        validationTimeout = setTimeout(validateCode, 300); // 300ms delay
    });
    
    // Initial validation
    setTimeout(validateCode, 500);
}

// Get placeholder code for different languages
function getPlaceholderCode(language) {
    const placeholders = {
        python: `# Example: Bubble Sort Algorithm
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

# This has O(n²) time complexity
# Can you optimize it?`,
        
        javascript: `// Example: Linear Search Algorithm
function linearSearch(arr, target) {
    for (let i = 0; i < arr.length; i++) {
        if (arr[i] === target) {
            return i;
        }
    }
    return -1;
}

// This has O(n) time complexity
// What about binary search?`,
        
        java: `// Example: Fibonacci with Recursion
public class Fibonacci {
    public static int fibonacci(int n) {
        if (n <= 1) {
            return n;
        }
        return fibonacci(n - 1) + fibonacci(n - 2);
    }
}

// This has O(2^n) time complexity
// How can we optimize this?`,
        
        cpp: `// Example: Selection Sort Algorithm
#include <iostream>
#include <vector>
using namespace std;

void selectionSort(vector<int>& arr) {
    int n = arr.size();
    for (int i = 0; i < n - 1; i++) {
        int minIdx = i;
        for (int j = i + 1; j < n; j++) {
            if (arr[j] < arr[minIdx]) {
                minIdx = j;
            }
        }
        swap(arr[i], arr[minIdx]);
    }
}

// This has O(n²) time complexity`
    };
    
    return placeholders[language] || placeholders.python;
}

// Initialize language selector
function initializeLanguageSelector() {
    const languageSelect = document.getElementById('languageSelect');
    if (!languageSelect || !codeEditor) return;

    languageSelect.addEventListener('change', function() {
        const language = this.value;
        currentLanguage = language;
        
        // Update CodeMirror mode
        let mode;
        switch(language) {
            case 'python':
                mode = 'python';
                break;
            case 'javascript':
                mode = 'javascript';
                break;
            case 'java':
                mode = 'text/x-java';
                break;
            case 'cpp':
                mode = 'text/x-c++src';
                break;
            default:
                mode = 'python';
        }
        
        codeEditor.setOption('mode', mode);
        
        // Don't auto-fill with placeholder code anymore
        // Just trigger validation
        validateCode();
        
        // Update algorithm type selector based on language
        updateAlgorithmTypeOptions(language);
    });
}

// Check if current code is placeholder code
function isPlaceholderCode(code) {
    if (!code || code.trim().length === 0) {
        return true;
    }
    
    // Get all placeholder codes
    const placeholders = [
        getPlaceholderCode('python'),
        getPlaceholderCode('javascript'),
        getPlaceholderCode('java'),
        getPlaceholderCode('cpp')
    ];
    
    // Normalize code for comparison (remove extra spaces, but keep structure)
    const normalizedCode = code.replace(/\s+/g, ' ').trim().toLowerCase();
    
    // Check if it exactly matches any placeholder
    for (const placeholder of placeholders) {
        const normalizedPlaceholder = placeholder.replace(/\s+/g, ' ').trim().toLowerCase();
        if (normalizedCode === normalizedPlaceholder) {
            return true;
        }
    }
    
    // Additional check: if code contains specific placeholder comments
    const placeholderSignatures = [
        '# this has o(n²) time complexity',
        '# can you optimize it?',
        '# what about binary search?',
        '// this has o(2^n) time complexity',
        '// how can we optimize this?',
        '// this has o(n²) time complexity'
    ];
    
    const lowerCode = code.toLowerCase();
    for (const signature of placeholderSignatures) {
        if (lowerCode.includes(signature)) {
            return true;
        }
    }
    
    return false;
}

// Update algorithm type options based on language
function updateAlgorithmTypeOptions(language) {
    const algorithmTypeSelect = document.querySelector('select[name="algorithm_type"]');
    if (!algorithmTypeSelect) return;

    const options = {
        general: 'General Algorithm',
        sorting: 'Sorting Algorithm',
        searching: 'Search Algorithm',
        graph: 'Graph Algorithm',
        dynamic: 'Dynamic Programming',
        string: 'String Algorithm',
        tree: 'Tree Algorithm',
        recursive: 'Recursive Algorithm'
    };

    // Clear existing options
    algorithmTypeSelect.innerHTML = '';
    
    // Add options based on language
    for (const [value, text] of Object.entries(options)) {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = text;
        algorithmTypeSelect.appendChild(option);
    }
}

// Initialize form handling
function initializeFormHandling() {
    const analysisForm = document.getElementById('analysisForm');
    if (!analysisForm) return;

    // Remove the required attribute from the original textarea since CodeMirror handles it
    const originalTextarea = document.getElementById('codeEditor');
    if (originalTextarea) {
        originalTextarea.removeAttribute('required');
    }

    analysisForm.addEventListener('submit', function(e) {
        // Update textarea value from CodeMirror before submission
        if (codeEditor) {
            codeEditor.save();
        }
        
        // Validate form
        if (!validateForm()) {
            e.preventDefault();
            return;
        }
        
        // Show loading state
        showLoadingState();
    });
}

// Validate the form
function validateForm() {
    const code = codeEditor ? codeEditor.getValue().trim() : '';
    
    if (!code) {
        showError('Please enter your algorithm code.');
        return false;
    }
    
    if (code.length < 20) {
        showError('Please enter a more substantial algorithm (at least 20 characters).');
        return false;
    }
    
    return true;
}

// Validate code as user types
function validateCode() {
    const code = codeEditor ? codeEditor.getValue().trim() : '';
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (!analyzeBtn) return;
    
    // Simple validation: just check if there's substantial code
    const isValidCode = code.length >= 20;
    
    console.log('Validating code:', {
        length: code.length,
        isValid: isValidCode
    });
    
    if (isValidCode) {
        analyzeBtn.disabled = false;
        analyzeBtn.classList.remove('btn-secondary');
        analyzeBtn.classList.add('btn-primary');
        console.log('Button enabled');
    } else {
        analyzeBtn.disabled = true;
        analyzeBtn.classList.add('btn-secondary');
        analyzeBtn.classList.remove('btn-primary');
        console.log('Button disabled - need at least 20 characters');
    }
}

// Check if code has algorithmic content
function hasAlgorithmicContent(code) {
    if (!code) return false;
    
    // Look for programming constructs in any language
    const algorithmicPatterns = [
        // Control structures
        /\b(for|while|do)\b/i,
        /\b(if|else|elif|switch|case)\b/i,
        
        // Function definitions
        /\b(def|function|void|int|public|private|static)\b/i,
        /\w+\s*\([^)]*\)\s*\{/i, // function with braces
        
        // Common algorithmic operations
        /(\+\+|--|\+=|-=|\*=|\/=)/,
        /(==|!=|<=|>=|<|>)/,
        /\b(return|break|continue)\b/i,
        
        // Data structures
        /(\[|\]|\{|\})/,
        /\b(array|vector|list|map|set)\b/i,
        
        // Assignment or initialization
        /\w+\s*=\s*\w+/,
        /\b(int|float|double|string|bool|char)\b/i
    ];
    
    // Check if at least 2 patterns match (to ensure it's substantial algorithmic code)
    const matchCount = algorithmicPatterns.reduce((count, pattern) => {
        return count + (pattern.test(code) ? 1 : 0);
    }, 0);
    
    return matchCount >= 2;
}

// Show loading state
function showLoadingState() {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const btnText = analyzeBtn?.querySelector('.btn-text');
    const spinner = analyzeBtn?.querySelector('.spinner-border');
    
    if (analyzeBtn && btnText && spinner) {
        btnText.textContent = 'Analyzing...';
        spinner.classList.remove('d-none');
        analyzeBtn.disabled = true;
        
        // Add pulsing animation to the button
        analyzeBtn.classList.add('btn-loading');
    }
}

// Show error message
function showError(message) {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert-danger');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert
    const alert = document.createElement('div');
    alert.className = 'alert alert-danger alert-dismissible fade show';
    alert.innerHTML = `
        <i class="fas fa-exclamation-triangle me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the analyzer section
    const analyzerSection = document.getElementById('analyzer');
    if (analyzerSection) {
        analyzerSection.insertBefore(alert, analyzerSection.firstChild);
        alert.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
}

// Initialize smooth scrolling
function initializeSmoothScrolling() {
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Initialize Bootstrap tooltips
function initializeTooltips() {
    // Initialize tooltips if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
}

// Initialize animations
function initializeAnimations() {
    // Intersection Observer for fade-in animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe elements that should fade in
    document.querySelectorAll('.feature-card, .complexity-card, .analysis-card').forEach(el => {
        observer.observe(el);
    });
}

// Utility functions for the results page
if (typeof Plotly !== 'undefined') {
    // Function to render complexity plot
    function renderComplexityPlot(plotData, containerId) {
        Plotly.newPlot(containerId, plotData.data, plotData.layout, {
            responsive: true,
            displayModeBar: true,
            modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'select2d', 'toImage'],
            modeBarButtonsToAdd: [{
                name: 'Download Plot',
                icon: Plotly.Icons.download,
                click: function() {
                    Plotly.downloadImage(containerId, {
                        format: 'png',
                        width: 800,
                        height: 600,
                        filename: 'complexity-analysis'
                    });
                }
            }]
        });
        
        // Add hover effects
        document.getElementById(containerId).on('plotly_hover', function(data) {
            document.body.style.cursor = 'pointer';
        });
        
        document.getElementById(containerId).on('plotly_unhover', function(data) {
            document.body.style.cursor = 'default';
        });
    }
}

// Copy code functionality
function copyCode(elementId) {
    const codeElement = document.getElementById(elementId);
    if (codeElement) {
        const code = codeElement.textContent;
        navigator.clipboard.writeText(code).then(function() {
            showSuccessMessage('Code copied to clipboard!');
        }).catch(function() {
            // Fallback for older browsers
            const textArea = document.createElement('textarea');
            textArea.value = code;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            showSuccessMessage('Code copied to clipboard!');
        });
    }
}

// Show success message
function showSuccessMessage(message) {
    const toast = document.createElement('div');
    toast.className = 'toast-message success';
    toast.innerHTML = `
        <i class="fas fa-check-circle me-2"></i>
        ${message}
    `;
    
    document.body.appendChild(toast);
    
    // Animate in
    setTimeout(() => toast.classList.add('show'), 100);
    
    // Remove after 3 seconds
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => document.body.removeChild(toast), 300);
    }, 3000);
}

// Export functions for global use
window.AlgorithmAnalyzer = {
    renderComplexityPlot,
    copyCode,
    showSuccessMessage,
    showError,
    // Debug functions
    validateCode: validateCode,
    forceEnableButton: function() {
        const analyzeBtn = document.getElementById('analyzeBtn');
        if (analyzeBtn) {
            analyzeBtn.disabled = false;
            analyzeBtn.classList.remove('btn-secondary');
            analyzeBtn.classList.add('btn-primary');
            console.log('Button force enabled');
        }
    }
};

// Add CSS for toast messages
const toastStyles = `
.toast-message {
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 12px 20px;
    border-radius: 8px;
    color: white;
    font-weight: 500;
    z-index: 9999;
    transform: translateX(400px);
    transition: transform 0.3s ease;
    max-width: 300px;
}

.toast-message.success {
    background: linear-gradient(135deg, #2ecc71, #27ae60);
}

.toast-message.show {
    transform: translateX(0);
}

.btn-loading {
    position: relative;
    overflow: hidden;
}

.btn-loading::after {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
    animation: loading-shimmer 1.5s infinite;
}

@keyframes loading-shimmer {
    0% { left: -100%; }
    100% { left: 100%; }
}
`;

// Inject toast styles
const styleSheet = document.createElement('style');
styleSheet.textContent = toastStyles;
document.head.appendChild(styleSheet);