/**
 * =========================================================
 * LYNC - UNIFIED JAVASCRIPT ARCHITECTURE
 * =========================================================
 */

document.addEventListener('DOMContentLoaded', () => {
    // Check url hash on load to see if we should open the profile view automatically
    if (window.location.hash === '#profile') {
        switchView('profile-view');
    }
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

/* --- 2. FEED RENDERER (Used in index.html) --- */
function renderTeamFeed(dataArray) {
    const feed = document.getElementById('team-feed');
    if (!feed) return; 

    feed.innerHTML = '';

    if (!dataArray || dataArray.length === 0) {
        feed.innerHTML = `<div class="col-12 text-center text-muted mt-5">No active posts found.</div>`;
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
                    
                    <div class="d-flex gap-2">
                        <span class="skill-pill">${item.stack}</span>
                        <span class="skill-pill">${item.role}</span>
                    </div>
                </div>
            </div>
        `;
        feed.insertAdjacentHTML('beforeend', card);
    });
}

/* --- 3. PROFILE POPULATOR (Used in index.html) --- */
function renderProfile(userObj) {
    if (!userObj || !document.getElementById('user-name')) return;

    document.getElementById('user-name').textContent = userObj.name;
    document.getElementById('user-edu').textContent = userObj.education;
    document.getElementById('user-bio').textContent = userObj.bio;

    if (userObj.avatarImg) {
        const avatarEl = document.getElementById('user-avatar');
        avatarEl.style.backgroundImage = `url('${userObj.avatarImg}')`;
        avatarEl.style.backgroundSize = 'cover';
        avatarEl.style.backgroundPosition = 'center';
    }

    const skillsContainer = document.getElementById('user-skills');
    skillsContainer.innerHTML = '';
    userObj.skills.forEach(skill => {
        skillsContainer.insertAdjacentHTML('beforeend', `<span class="skill-pill">${skill}</span>`);
    });

    const historyContainer = document.getElementById('user-history');
    historyContainer.innerHTML = '';
    userObj.history.forEach(eventStr => {
        historyContainer.insertAdjacentHTML('beforeend', `<li>${eventStr}</li>`);
    });
}

/* --- 4. AUTHENTICATION TOGGLE (Used in auth.html) --- */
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
        // Switch to Login UI
        title.textContent = "Welcome back";
        subtitle.textContent = "Log in to find your next hackathon team.";
        nameField.classList.add('d-none');
        nameInput.removeAttribute('required');
        submitBtn.textContent = "Log In";
        toggleText.textContent = "Don't have an account?";
        toggleBtn.textContent = "Sign up";
        forgotLink.classList.remove('d-none');
    } else {
        // Switch to Sign Up UI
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