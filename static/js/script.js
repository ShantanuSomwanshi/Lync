/**
 * =========================================================
 * LYNC - UNIFIED JAVASCRIPT ARCHITECTURE
 * =========================================================
 */

let allTeamsData = [
    { id: 1, title: "DeFi Dashboard Build", stack: "React", role: "Frontend", description: "Building a unified dashboard for tracking yields across Uniswap and Aave. Need a strong React dev for the UI.", currentMembers: 2, maxMembers: 4 },
    { id: 2, title: "AI Medical Assistant", stack: "Python", role: "Backend", description: "Hooking up OpenAI APIs to a healthcare dataset. Looking for a Python dev to handle the data pipelines.", currentMembers: 1, maxMembers: 3 },
    { id: 3, title: "NFT Ticketing App", stack: "Solidity", role: "Smart Contract", description: "Creating event tickets as NFTs. Need a dev to write the ERC-721 contracts.", currentMembers: 2, maxMembers: 3 },
    { id: 4, title: "Web3 Social Network", stack: "Figma", role: "UI/UX Designer", description: "Building the next decentralized Twitter. Looking for a designer with dark-mode aesthetic experience.", currentMembers: 3, maxMembers: 4 },
    { id: 5, title: "Algorithmic Trading Bot", stack: "Python", role: "Backend", description: "Writing scripts to detect arbitrage opportunities on Binance. Heavy math focus.", currentMembers: 1, maxMembers: 2 }
];

const API = {
    register: "/api/register",
    login: "/api/login",
    me: "/api/me",
    profileGet: "/api/profile/me",
    profileSave: "/api/profile/save"
};

let isLoginMode = true;

function getToken() {
    return localStorage.getItem("lync_token");
}

function setToken(token) {
    localStorage.setItem("lync_token", token);
}

function clearToken() {
    localStorage.removeItem("lync_token");
}

function authHeaders() {
    const token = getToken();
    return {
        "Content-Type": "application/json",
        ...(token ? { "Authorization": `Bearer ${token}` } : {})
    };
}

document.addEventListener("DOMContentLoaded", async () => {
    const isAuthPage = window.location.pathname.includes("auth.html");
    const token = getToken();

    if (!isAuthPage && !token) {
        window.location.replace("/auth.html");
        return;
    }

    if (!isAuthPage && token) {
        const ok = await isTokenValid();
        if (!ok) {
            clearToken();
            window.location.replace("/auth.html");
            return;
        }
    }

    const authBtn = document.getElementById("btn-login");
    if (authBtn && token) {
        authBtn.textContent = "Logout";
        authBtn.classList.remove("frappe-btn-primary", "dock-action");
        authBtn.classList.add("frappe-btn-secondary");
        authBtn.onclick = function (e) {
            e.preventDefault();
            clearToken();
            window.location.replace("/auth.html");
        };
    }

    if (window.location.hash === "#profile") {
        switchView("profile-view");
    }

    if (document.getElementById("team-feed")) {
        loadFeed();
    }

    initProfilePage();
    initAuthSubmit();
});

async function isTokenValid() {
    try {
        const res = await fetch(API.me, {
            method: "GET",
            headers: authHeaders()
        });
        return res.ok;
    } catch {
        return false;
    }
}

function switchView(viewId, evt) {
    const targetView = document.getElementById(viewId);
    if (!targetView) return;

    document.querySelectorAll(".view-section").forEach((el) => el.classList.add("d-none"));
    targetView.classList.remove("d-none");

    const buttons = document.querySelectorAll(".bottom-dock .dock-btn:not([onclick*='window.location'])");
    buttons.forEach((btn) => btn.classList.remove("active"));

    const clickEvent = evt || window.event;
    if (clickEvent && clickEvent.currentTarget) {
        clickEvent.currentTarget.classList.add("active");
    }
}

function loadFeed() {
    renderTeamFeed(allTeamsData);
}

function applyFilters() {
    const stackFilter = document.getElementById("filter-stack").value;
    const roleFilter = document.getElementById("filter-role").value;

    const filteredData = allTeamsData.filter((team) => {
        const matchesStack = stackFilter === "all" || team.stack === stackFilter;
        const matchesRole = roleFilter === "all" || team.role === roleFilter;
        return matchesStack && matchesRole;
    });

    renderTeamFeed(filteredData);
}

function renderTeamFeed(dataArray) {
    const feed = document.getElementById("team-feed");
    if (!feed) return;

    feed.innerHTML = "";

    if (!dataArray || dataArray.length === 0) {
        feed.innerHTML = "<div class='col-12 text-center text-muted mt-5'>No teams match your current filters.</div>";
        return;
    }

    dataArray.forEach((item) => {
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
        feed.insertAdjacentHTML("beforeend", card);
    });
}

function toggleAuthMode() {
    const title = document.getElementById("auth-title");
    const subtitle = document.getElementById("auth-subtitle");
    const nameField = document.getElementById("field-name");
    const nameInput = document.getElementById("auth-name");
    const submitBtn = document.getElementById("auth-submit-btn");
    const toggleText = document.getElementById("auth-toggle-text");
    const toggleBtn = document.getElementById("auth-toggle-btn");
    const forgotLink = document.getElementById("forgot-password-link");

    if (!title) return;

    isLoginMode = !isLoginMode;

    if (isLoginMode) {
        title.textContent = "Welcome back";
        subtitle.textContent = "Log in to find your next hackathon team.";
        nameField.classList.add("d-none");
        nameInput.removeAttribute("required");
        submitBtn.textContent = "Log In";
        toggleText.textContent = "Don't have an account?";
        toggleBtn.textContent = "Sign up";
        forgotLink.classList.remove("d-none");
    } else {
        title.textContent = "Join LYNC";
        subtitle.textContent = "Create an account to start building.";
        nameField.classList.remove("d-none");
        nameInput.setAttribute("required", "true");
        submitBtn.textContent = "Create Account";
        toggleText.textContent = "Already have an account?";
        toggleBtn.textContent = "Log in";
        forgotLink.classList.add("d-none");
    }
}

function initAuthSubmit() {
    const authForm = document.getElementById("auth-form");
    if (!authForm) return;

    authForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const full_name = (document.getElementById("auth-name")?.value || "").trim();
        const email = (document.getElementById("auth-email")?.value || "").trim();
        const password = (document.getElementById("auth-password")?.value || "").trim();

        const submitBtn = document.getElementById("auth-submit-btn");
        submitBtn.textContent = "Processing...";

        try {
            const endpoint = isLoginMode ? API.login : API.register;
            const payload = isLoginMode ? { email, password } : { full_name, email, password };

            const res = await fetch(endpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();

            if (!res.ok || !data.success) {
                alert(data.message || "Authentication failed");
                submitBtn.textContent = isLoginMode ? "Log In" : "Create Account";
                return;
            }

            setToken(data.token);
            window.location.href = "/feed.html";
        } catch (_err) {
            alert("Server error. Please try again.");
            submitBtn.textContent = isLoginMode ? "Log In" : "Create Account";
        }
    });
}

function initProfilePage() {
    const presetBoxes = document.querySelectorAll(".preset-box");
    const currentBanner = document.getElementById("current-banner");

    if (presetBoxes.length > 0 && currentBanner) {
        presetBoxes.forEach((box) => {
            box.addEventListener("click", function () {
                presetBoxes.forEach((b) => b.classList.remove("active"));
                this.classList.add("active");

                const bgValue = this.getAttribute("data-bg");
                currentBanner.style.background = bgValue;
            });
        });
    }

    const saveBtn = document.getElementById("save-profile-btn");
    if (saveBtn) {
        loadProfile();

        saveBtn.addEventListener("click", async () => {
            const originalText = saveBtn.textContent;
            saveBtn.textContent = "Saving...";

            const activePreset = document.querySelector(".preset-box.active");
            const profileData = {
                name: document.getElementById("prof-name").value,
                experience: document.getElementById("prof-exp").value,
                college: document.getElementById("prof-college").value,
                year: document.getElementById("prof-year").value,
                qualification: document.getElementById("prof-qual").value,
                stack: document.getElementById("prof-stack").value,
                hackathons: document.getElementById("prof-hackathons").value,
                bannerPreset: activePreset ? activePreset.getAttribute("data-bg") : ""
            };

            try {
                const res = await fetch(API.profileSave, {
                    method: "POST",
                    headers: authHeaders(),
                    body: JSON.stringify(profileData)
                });

                const data = await res.json();
                if (!res.ok || !data.success) {
                    alert(data.message || "Failed to save profile");
                    saveBtn.textContent = originalText;
                    return;
                }

                saveBtn.textContent = "Saved!";
                saveBtn.classList.replace("frappe-btn-primary", "frappe-btn-secondary");

                setTimeout(() => {
                    saveBtn.textContent = originalText;
                    saveBtn.classList.replace("frappe-btn-secondary", "frappe-btn-primary");
                }, 1500);
            } catch (_err) {
                alert("Server error while saving profile");
                saveBtn.textContent = originalText;
            }
        });
    }
}

async function loadProfile() {
    try {
        const res = await fetch(API.profileGet, {
            method: "GET",
            headers: authHeaders()
        });

        const data = await res.json();
        if (!res.ok || !data.success) return;

        const p = data.profile;
        document.getElementById("prof-name").value = p.name || "";
        document.getElementById("prof-exp").value = p.experience || "beginner";
        document.getElementById("prof-college").value = p.college || "";
        document.getElementById("prof-year").value = p.grad_year || "";
        document.getElementById("prof-qual").value = p.qualification || "";
        document.getElementById("prof-stack").value = p.stack || "";
        document.getElementById("prof-hackathons").value = p.hackathons || "";
    } catch (_err) {
        // silent fail to keep page usable
    }
}
