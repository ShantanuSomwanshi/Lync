/**
 * =========================================================
 * LYNC - UNIFIED JAVASCRIPT ARCHITECTURE
 * =========================================================
 */

// --- GLOBAL STATE FOR THE FEED ---
let allTeamsData = [
    { id: 1, title: "DeFi Dashboard Build", stack: "React", role: "Frontend", description: "Building a unified dashboard for tracking yields across Uniswap and Aave. Need a strong React dev for the UI.", currentMembers: 2, maxMembers: 4 },
    { id: 2, title: "AI Medical Assistant", stack: "Python", role: "Backend", description: "Hooking up OpenAI APIs to a healthcare dataset. Looking for a Python dev to handle the data pipelines.", currentMembers: 1, maxMembers: 3 },
    { id: 3, title: "NFT Ticketing App", stack: "Solidity", role: "Smart Contract", description: "Creating event tickets as NFTs. Need a dev to write the ERC-721 contracts.", currentMembers: 2, maxMembers: 3 },
    { id: 4, title: "Web3 Social Network", stack: "Figma", role: "UI/UX Designer", description: "Building the next decentralized Twitter. Looking for a designer with dark-mode aesthetic experience.", currentMembers: 3, maxMembers: 4 },
    { id: 5, title: "Algorithmic Trading Bot", stack: "Python", role: "Backend", description: "Writing scripts to detect arbitrage opportunities on Binance. Heavy math focus.", currentMembers: 1, maxMembers: 2 }
];

document.addEventListener('DOMContentLoaded', () => {
    
    // --- 1. AUTH GUARD ---
    const isLoggedIn = localStorage.getItem('lync_auth_state') === 'true';
    const isAuthPage = window.location.pathname.includes('auth.html');
    
    // If they aren't logged in, and they AREN'T on auth.html, kick them to login
    if (!isLoggedIn && !isAuthPage) {
        window.location.replace('auth.html');
        return; // Stop running the rest of the script
    }

    // --- 2. DYNAMIC BOTTOM DOCK BUTTON ---
    const authBtn = document.getElementById('btn-login');
    if (authBtn && isLoggedIn) {
        authBtn.textContent = 'Logout';
        authBtn.classList.remove('frappe-btn-primary', 'dock-action');
        authBtn.classList.add('frappe-btn-secondary');
        authBtn.onclick = function(e) {
            e.preventDefault();
            localStorage.removeItem('lync_auth_state'); // Destroy session
            window.location.replace('auth.html');
        };
    }

    // --- 3. PAGE SPECIFIC INITIALIZERS ---
    
    // Check url hash on load to see if we should open the profile view automatically
    if (window.location.hash === '#profile') {
        switchView('profile-view');
    }

    // If we are on the feed page, load the feed
    if (document.getElementById('team-feed')) {
        loadFeed();
    }

    // Initialize Profile Edit Logic if we are on the profile page
    initProfilePage();
    
    // Initialize Auth Submit Logic if we are on the auth page
    initAuthSubmit();
});

/* --- 1. ROUTER LOGIC (For Single Page Views like index.html) --- */
function switchView(viewId) {
    const targetView = document.getElementById(viewId);
    if (!targetView) return; 

    document.querySelectorAll('.view-section').forEach(el => el.classList.add('d-none'));
    targetView.classList.remove('d-none');

    const buttons = document.querySelectorAll('.bottom-dock .dock-btn:not([onclick*="window.location"])');
    buttons.forEach(btn => btn.classList.remove('active'));
    
    if (event && event.currentTarget) {
        event.currentTarget.classList.add('active');
    }
}

/* --- 2. FEED RENDERER & LOGIC (Used in feed.html) --- */
function loadFeed() {
    // Later: Fetch from Flask API -> allTeamsData = await response.json();
    renderTeamFeed(allTeamsData);
}

function applyFilters() {
    const stackFilter = document.getElementById('filter-stack').value;
    const roleFilter = document.getElementById('filter-role').value;

    const filteredData = allTeamsData.filter(team => {
        const matchesStack = (stackFilter === 'all') || (team.stack === stackFilter);
        const matchesRole = (roleFilter === 'all') || (team.role === roleFilter);
        return matchesStack && matchesRole;
    });

    renderTeamFeed(filteredData);
}

function renderTeamFeed(dataArray) {
    const feed = document.getElementById('team-feed');
    if (!feed) return; 

    feed.innerHTML = '';

    if (!dataArray || dataArray.length === 0) {
        feed.innerHTML = `<div class="col-12 text-center text-muted mt-5">No teams match your current filters.</div>`;
        return;
    }

    dataArray.forEach(item => {
        const card = `
            <div class="col-md-6 col-lg-4 fade-in">
                <div class="frappe-card p-3 h-100 d-flex flex-column">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <span class="fw-bold">${item.title}</span>
                        <span class="frappe-badge">${item.currentMembers}/${item.maxMembers}</span>
                    </div>
                    <p class="text-muted small flex-grow-1 mb-3">${item.description}</p>
                    
                    <div class="d-flex gap-2 mb-3">
                        <span class="skill-pill">${item.stack}</span>
                        <span class="skill-pill">${item.role}</span>
                    </div>

                    <button class="btn frappe-btn-primary btn-sm w-100 mt-auto">Request to Join</button>
                </div>
            </div>
        `;
        feed.insertAdjacentHTML('beforeend', card);
    });
}

/* --- 3. AUTHENTICATION UI & SUBMIT LOGIC (Used in auth.html) --- */
let isLoginMode = true; 

function toggleAuthMode() {
    const title = document.getElementById('auth-title');
    const subtitle = document.getElementById('auth-subtitle');
    const nameField = document.getElementById('field-name');
    const nameInput = document.getElementById('auth-name');
    const submitBtn = document.getElementById('auth-submit-btn');
    const toggleText = document.getElementById('auth-toggle-text');
    const toggleBtn = document.getElementById('auth-toggle-btn');
    const forgotLink = document.getElementById('forgot-password-link');

    if (!title) return; 

    isLoginMode = !isLoginMode;

    if (isLoginMode) {
        title.textContent = "Welcome back";
        subtitle.textContent = "Log in to find your next hackathon team.";
        nameField.classList.add('d-none');
        nameInput.removeAttribute('required');
        submitBtn.textContent = "Log In";
        toggleText.textContent = "Don't have an account?";
        toggleBtn.textContent = "Sign up";
        forgotLink.classList.remove('d-none');
    } else {
        title.textContent = "Join LYNC";
        subtitle.textContent = "Create an account to start building.";
        nameField.classList.remove('d-none');
        nameInput.setAttribute('required', 'true');
        submitBtn.textContent = "Create Account";
        toggleText.textContent = "Already have an account?";
        toggleBtn.textContent = "Log in";
        forgotLink.classList.add('d-none'); 
    }
}

function initAuthSubmit() {
    const authForm = document.getElementById('auth-form');
    if (!authForm) return;

    authForm.addEventListener('submit', function(event) {
        event.preventDefault(); 
        
        const submitBtn = document.getElementById('auth-submit-btn');
        submitBtn.textContent = 'Processing...';
        
        // --- TEMPORARY LOGIN SIMULATION ---
        // (This will be replaced by the Flask Fetch API call later)
        setTimeout(() => {
            localStorage.setItem('lync_auth_state', 'true'); // Save session
            window.location.href = 'feed.html'; // Redirect to feed
        }, 800);
    });
}

/* --- 4. PROFILE PAGE LOGIC (Used in profile.html) --- */
function initProfilePage() {
    // --- Banner Preset Selection ---
    const presetBoxes = document.querySelectorAll('.preset-box');
    const currentBanner = document.getElementById('current-banner');

    if (presetBoxes.length > 0 && currentBanner) {
        presetBoxes.forEach(box => {
            box.addEventListener('click', function() {
                presetBoxes.forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                
                const bgValue = this.getAttribute('data-bg');
                currentBanner.style.background = bgValue;
            });
        });
    }

    // --- Save Profile Handling ---
    const saveBtn = document.getElementById('save-profile-btn');
    if (saveBtn) {
        saveBtn.addEventListener('click', () => {
            const originalText = saveBtn.textContent;
            saveBtn.textContent = 'Saving...';
            
            const profileData = {
                name: document.getElementById('prof-name').value,
                experience: document.getElementById('prof-exp').value,
                college: document.getElementById('prof-college').value,
                year: document.getElementById('prof-year').value,
                qualification: document.getElementById('prof-qual').value,
                stack: document.getElementById('prof-stack').value,
                hackathons: document.getElementById('prof-hackathons').value,
                bannerPreset: document.querySelector('.preset-box.active').getAttribute('data-bg') 
            };

            console.log("Saving Profile Data:", profileData);

            setTimeout(() => {
                saveBtn.textContent = 'Saved!';
                saveBtn.classList.replace('frappe-btn-primary', 'frappe-btn-secondary');
                
                setTimeout(() => {
                    saveBtn.textContent = originalText;
                    saveBtn.classList.replace('frappe-btn-secondary', 'frappe-btn-primary');
                }, 2000);
            }, 800);
        });
    }
}