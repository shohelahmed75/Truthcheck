document.addEventListener('DOMContentLoaded', () => {
    
    // --- State ---
    let wordsData = [];
    
    // --- Navigation Logic ---
    const navLinks = document.querySelectorAll('.nav-links li');
    const views = document.querySelectorAll('.view');
    const pageTitle = document.getElementById('page-title');
    const pageSubtitle = document.getElementById('page-subtitle');
    
    const titles = {
        'dashboard-view': { title: 'Dashboard', sub: "Monitor Trump's Truth Social posts in real-time." },
        'words-view': { title: 'Target Words', sub: 'Manage keywords to trigger email alerts.' },
        'settings-view': { title: 'Settings', sub: 'Configure SMTP credentials.' }
    };

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            // Update active state
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            // Show corresponding view
            const targetId = link.getAttribute('data-target');
            views.forEach(v => {
                v.classList.remove('active');
                if(v.id === targetId) v.classList.add('active');
            });
            
            // Update headers
            pageTitle.textContent = titles[targetId].title;
            pageSubtitle.textContent = titles[targetId].sub;
        });
    });

    // --- Toast Notifications ---
    function showToast(message, type = 'success') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icon = type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle';
        toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${message}</span>`;
        
        container.appendChild(toast);
        
        setTimeout(() => {
            toast.classList.add('fade-out');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // --- API Calls & UI Updates ---

    // 1. Fetch and render Settings
    async function loadSettings() {
        try {
            const res = await fetch('/api/settings');
            const data = await res.json();
            
            if(data.SENDER_EMAIL) document.getElementById('setting-sender-email').value = data.SENDER_EMAIL;
            if(data.SENDER_PASSWORD) document.getElementById('setting-sender-password').value = data.SENDER_PASSWORD;
            if(data.RECIPIENT_EMAIL) document.getElementById('setting-recipient-email').value = data.RECIPIENT_EMAIL;
            if(data.SMTP_SERVER) document.getElementById('setting-smtp-server').value = data.SMTP_SERVER;
            if(data.SMTP_PORT) document.getElementById('setting-smtp-port').value = data.SMTP_PORT;
        } catch (e) {
            console.error("Failed to load settings", e);
        }
    }

    // Prepare settings form submit
    document.getElementById('settings-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const payload = {
            SENDER_EMAIL: document.getElementById('setting-sender-email').value,
            SENDER_PASSWORD: document.getElementById('setting-sender-password').value,
            RECIPIENT_EMAIL: document.getElementById('setting-recipient-email').value,
            SMTP_SERVER: document.getElementById('setting-smtp-server').value,
            SMTP_PORT: document.getElementById('setting-smtp-port').value
        };
        
        try {
            const res = await fetch('/api/settings', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                showToast('Settings saved successfully!');
            }
        } catch (e) {
            showToast('Error saving settings', 'error');
        }
    });

    // 2. Fetch and render Words
    async function loadWords() {
        try {
            const res = await fetch('/api/words');
            wordsData = await res.json();
            renderWordsList();
            renderDashboard();
        } catch (e) {
            console.error("Failed to load words", e);
        }
    }

    // Utility: highlight keyword in text
    function highlightKeyword(text, keyword) {
        if (!keyword) return text;
        const regex = new RegExp(`(${keyword})`, 'gi');
        return text.replace(regex, '<mark>$1</mark>');
    }

    // Render the Dashboard discoveries vs empty state
    function renderDashboard() {
        document.getElementById('stat-tracking-count').textContent = `${wordsData.length} words`;
        
        const foundWords = wordsData.filter(w => w.is_found);
        document.getElementById('stat-found-count').textContent = `${foundWords.length} hits`;
        
        const container = document.getElementById('discoveries-container');
        container.innerHTML = '';
        
        if (foundWords.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fa-regular fa-folder-open"></i>
                    <p>No targeted words found yet. The system is actively monitoring.</p>
                </div>
            `;
            return;
        }
        
        // Render cards for found items
        // We might have multiple reports inside found_info for a single word
        foundWords.forEach(wordObj => {
            wordObj.found_info.forEach(info => {
                const card = document.createElement('div');
                card.className = 'discovery-card';
                
                // create relative date
                let timeStr = "Recently";
                if(info.timestamp) {
                    const dt = new Date(info.timestamp * 1000);
                    timeStr = dt.toLocaleString();
                }

                card.innerHTML = `
                    <div class="discovery-header">
                        <span class="discovery-word"><i class="fa-solid fa-tag"></i> &nbsp; ${wordObj.word}</span>
                        <span class="discovery-time">${timeStr}</span>
                    </div>
                    <div class="discovery-content">
                        ${highlightKeyword(info.text, wordObj.word)}
                    </div>
                    <a href="${info.url}" target="_blank" class="btn-link">View Original Post <i class="fa-solid fa-arrow-up-right-from-square"></i></a>
                `;
                container.appendChild(card);
            });
        });
    }

    // Render the Target Words Management List
    function renderWordsList() {
        const list = document.getElementById('words-list');
        list.innerHTML = '';
        
        if (wordsData.length === 0) {
            list.innerHTML = `<div class="empty-state" style="padding:2rem;"><p>No words added yet.</p></div>`;
            return;
        }
        
        wordsData.forEach(w => {
            const li = document.createElement('li');
            li.className = 'word-item';
            
            const statusClass = w.is_found ? 'found' : 'waiting';
            const statusText = w.is_found ? 'Found in Posts' : 'Listening...';
            
            li.innerHTML = `
                <div class="word-info">
                    <span class="word-text">${w.word}</span>
                    <span class="status-badge ${statusClass}">${statusText}</span>
                </div>
                <button class="btn btn-danger btn-icon-only delete-word-btn" data-word="${w.word}">
                    <i class="fa-solid fa-trash-can"></i>
                </button>
            `;
            list.appendChild(li);
        });
        
        // Attach delete handlers
        document.querySelectorAll('.delete-word-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const wordToDelete = e.currentTarget.getAttribute('data-word');
                try {
                    const res = await fetch(`/api/words/${encodeURIComponent(wordToDelete)}`, { method: 'DELETE' });
                    if(res.ok) {
                        showToast(`Deleted "${wordToDelete}"`);
                        loadWords(); // refresh
                    }
                } catch(err) {
                    showToast("Failed to delete", "error");
                }
            });
        });
    }

    // Prepare Word Add Form
    document.getElementById('add-word-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const input = document.getElementById('new-word-input');
        const word = input.value.trim();
        if(!word) return;
        
        try {
            const res = await fetch('/api/words', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({word})
            });
            const data = await res.json();
            
            if(res.ok) {
                showToast(`Tracking started for "${word}"`);
                input.value = '';
                loadWords();
            } else {
                showToast(data.error || "Failed to add word", "error");
            }
        } catch(err) {
            showToast("Server error", "error");
        }
    });

    // Check Trigger
    document.getElementById('btn-trigger-check').addEventListener('click', async () => {
        const loader = document.getElementById('trigger-loader');
        const icon = document.querySelector('#btn-trigger-check i');
        
        icon.classList.add('fa-spin');
        
        try {
            await fetch('/api/trigger_check', {method: 'POST'});
            showToast("Force check initiated. Background task started.");
            
            // Reload words after a delay assuming check finishes in ~10s
            setTimeout(() => {
                icon.classList.remove('fa-spin');
                loadWords();
                showToast("Check completed. View updated.");
            }, 10000);
            
        } catch(e) {
            icon.classList.remove('fa-spin');
            showToast("Failed to trigger check", "error");
        }
    });

    // Initial Load
    loadSettings();
    loadWords();
    
    // Auto-refresh words every 30 seconds to update dashboard
    setInterval(loadWords, 30000);
});
