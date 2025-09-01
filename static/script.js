// CreepyCrawler Web Interface JavaScript

class CreepyCrawlerApp {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        this.resetUI();
    }

    bindEvents() {
        // Form submission
        document.getElementById('scanForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.startScan();
        });

        // Enter key in URL input
        document.getElementById('urlInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.startScan();
            }
        });
    }

    async startScan() {
        const url = document.getElementById('urlInput').value.trim();
        
        if (!url) {
            this.showError('Please enter a URL');
            return;
        }

        if (!this.isValidUrl(url)) {
            this.showError('Please enter a valid URL (include http:// or https://)');
            return;
        }

        this.showLoading();
        
        try {
            const response = await fetch('/scan', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Scan failed');
            }

            this.showResults(data);
            
        } catch (error) {
            console.error('Scan error:', error);
            this.showError(error.message || 'An error occurred during scanning');
        }
    }

    isValidUrl(string) {
        try {
            new URL(string);
            return true;
        } catch (_) {
            return false;
        }
    }

    showLoading() {
        // Hide any previous results or errors
        this.hideError();
        this.hideResults();
        
        // Show loading
        document.getElementById('loadingSection').classList.remove('d-none');
        
        // Update button state
        const btn = document.getElementById('scanBtn');
        const btnText = document.getElementById('scanBtnText');
        const btnLoader = document.getElementById('scanBtnLoader');
        
        btn.disabled = true;
        btnText.classList.add('d-none');
        btnLoader.classList.remove('d-none');
    }

    hideLoading() {
        document.getElementById('loadingSection').classList.add('d-none');
        
        // Reset button state
        const btn = document.getElementById('scanBtn');
        const btnText = document.getElementById('scanBtnText');
        const btnLoader = document.getElementById('scanBtnLoader');
        
        btn.disabled = false;
        btnText.classList.remove('d-none');
        btnLoader.classList.add('d-none');
    }

    showError(message) {
        this.hideLoading();
        this.hideResults();
        
        document.getElementById('errorMessage').textContent = message;
        document.getElementById('errorAlert').classList.remove('d-none');
        
        // Scroll to error
        document.getElementById('errorAlert').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });
    }

    hideError() {
        document.getElementById('errorAlert').classList.add('d-none');
    }

    showResults(data) {
        this.hideLoading();
        this.hideError();
        
        // Update result sections
        this.updateSection('socialLinks', 'socialCount', data.social_links, this.createLinkItem);
        this.updateSection('subdomains', 'subdomainCount', data.subdomains, this.createTextItem);
        this.updateSection('emails', 'emailCount', data.emails, this.createEmailItem);
        this.updateSection('files', 'fileCount', data.files, this.createLinkItem);
        this.updateSection('loginPages', 'loginCount', data.login_pages, this.createLinkItem);
        this.updateSection('interesting', 'interestingCount', data.interesting, this.createTextItem);
        this.updateSection('cloudStorage', 'cloudCount', data.cloud_storage, this.createTextItem);
        this.updateSection('jsSources', 'jsCount', data.js_sources, this.createLinkItem);
        
        // Show results section
        document.getElementById('resultsSection').classList.remove('d-none');
        
        // Scroll to results
        document.getElementById('resultsSection').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start' 
        });
    }

    hideResults() {
        document.getElementById('resultsSection').classList.add('d-none');
    }

    updateSection(sectionId, countId, items, createItemFunc) {
        const section = document.getElementById(sectionId);
        const countElement = document.getElementById(countId);
        
        // Update count
        countElement.textContent = items.length;
        
        // Clear existing content
        section.innerHTML = '';
        
        if (items.length === 0) {
            section.innerHTML = '<p class="text-muted mb-0">No results found</p>';
        } else {
            // Create items
            items.forEach(item => {
                const element = createItemFunc.call(this, item);
                section.appendChild(element);
            });
        }
    }

    createLinkItem(url) {
        const div = document.createElement('div');
        div.className = 'result-item d-flex justify-content-between align-items-center';
        
        const link = document.createElement('a');
        link.href = url;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.textContent = url;
        link.className = 'flex-grow-1';
        
        const copyBtn = document.createElement('button');
        copyBtn.className = 'btn btn-outline-secondary btn-sm copy-btn';
        copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
        copyBtn.title = 'Copy to clipboard';
        copyBtn.onclick = (e) => {
            e.preventDefault();
            this.copyToClipboard(url);
        };
        
        div.appendChild(link);
        div.appendChild(copyBtn);
        
        return div;
    }

    createTextItem(text) {
        const div = document.createElement('div');
        div.className = 'result-item d-flex justify-content-between align-items-center';
        
        const span = document.createElement('span');
        span.textContent = text;
        span.className = 'flex-grow-1';
        
        const copyBtn = document.createElement('button');
        copyBtn.className = 'btn btn-outline-secondary btn-sm copy-btn';
        copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
        copyBtn.title = 'Copy to clipboard';
        copyBtn.onclick = (e) => {
            e.preventDefault();
            this.copyToClipboard(text);
        };
        
        div.appendChild(span);
        div.appendChild(copyBtn);
        
        return div;
    }

    createEmailItem(email) {
        const div = document.createElement('div');
        div.className = 'result-item d-flex justify-content-between align-items-center';
        
        const link = document.createElement('a');
        link.href = `mailto:${email}`;
        link.textContent = email;
        link.className = 'flex-grow-1 email-item';
        
        const copyBtn = document.createElement('button');
        copyBtn.className = 'btn btn-outline-secondary btn-sm copy-btn';
        copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
        copyBtn.title = 'Copy to clipboard';
        copyBtn.onclick = (e) => {
            e.preventDefault();
            this.copyToClipboard(email);
        };
        
        div.appendChild(link);
        div.appendChild(copyBtn);
        
        return div;
    }

    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.showToast('Copied to clipboard!');
        } catch (err) {
            console.error('Failed to copy to clipboard:', err);
            // Fallback method
            this.fallbackCopyToClipboard(text);
        }
    }

    fallbackCopyToClipboard(text) {
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.top = '0';
        textArea.style.left = '0';
        textArea.style.position = 'fixed';
        
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        
        try {
            document.execCommand('copy');
            this.showToast('Copied to clipboard!');
        } catch (err) {
            console.error('Fallback copy failed:', err);
            this.showToast('Failed to copy to clipboard', 'error');
        }
        
        document.body.removeChild(textArea);
    }

    showToast(message, type = 'success') {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type === 'error' ? 'danger' : 'success'} border-0 position-fixed`;
        toast.style.top = '20px';
        toast.style.right = '20px';
        toast.style.zIndex = '9999';
        toast.setAttribute('role', 'alert');
        
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    <i class="fas fa-${type === 'error' ? 'exclamation-circle' : 'check-circle'} me-2"></i>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        // Initialize and show toast
        const bsToast = new bootstrap.Toast(toast, {
            autohide: true,
            delay: 3000
        });
        
        bsToast.show();
        
        // Remove toast element after it's hidden
        toast.addEventListener('hidden.bs.toast', () => {
            document.body.removeChild(toast);
        });
    }

    resetUI() {
        this.hideLoading();
        this.hideError();
        this.hideResults();
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new CreepyCrawlerApp();
});

// Add some utility functions for enhanced UX
document.addEventListener('DOMContentLoaded', () => {
    // Auto-focus on URL input
    document.getElementById('urlInput').focus();
    
    // Add protocol if missing when user leaves the input
    document.getElementById('urlInput').addEventListener('blur', (e) => {
        let url = e.target.value.trim();
        if (url && !url.startsWith('http://') && !url.startsWith('https://')) {
            // Default to https
            e.target.value = 'https://' + url;
        }
    });
    
    // Clear results when starting a new scan
    document.getElementById('urlInput').addEventListener('focus', () => {
        if (document.getElementById('urlInput').value.trim() === '') {
            document.getElementById('resultsSection').classList.add('d-none');
            document.getElementById('errorAlert').classList.add('d-none');
        }
    });
});
