/**
 * MediTrack - Authentication Module
 * Handles login, signup, forgot password forms
 * with validation and API interactions.
 */

(function () {
    'use strict';

    // ══════════════════════════════════════════════════════════════
    // Form Validation
    // ══════════════════════════════════════════════════════════════

    /**
     * Validate email format.
     * @param {string} email
     * @returns {boolean}
     */
    function isValidEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    }

    /**
     * Calculate password strength (0-4).
     * @param {string} password
     * @returns {{ score: number, label: string, class: string }}
     */
    function getPasswordStrength(password) {
        let score = 0;

        if (password.length >= 6) score++;
        if (password.length >= 8) score++;
        if (/[A-Z]/.test(password) && /[a-z]/.test(password)) score++;
        if (/[0-9]/.test(password)) score++;
        if (/[^A-Za-z0-9]/.test(password)) score++;

        const labels = ['Very Weak', 'Weak', 'Fair', 'Strong', 'Very Strong'];
        const classes = ['weak', 'weak', 'medium', 'strong', 'strong'];

        const idx = Math.min(score, 4);
        return {
            score: idx,
            label: labels[idx],
            class: classes[idx]
        };
    }

    /**
     * Update password strength meter UI.
     * @param {string} password
     */
    function updatePasswordStrength(password) {
        const bars = document.querySelectorAll('.strength-bar');
        const textEl = document.querySelector('.strength-text');

        if (!bars.length) return;

        const strength = getPasswordStrength(password);

        bars.forEach((bar, index) => {
            bar.classList.remove('active', 'weak', 'medium', 'strong');
            if (index < strength.score) {
                bar.classList.add('active', strength.class);
            }
        });

        if (textEl) {
            textEl.textContent = password.length > 0 ? strength.label : '';
            textEl.className = `strength-text ${strength.class}`;
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Show Error/Success Messages
    // ══════════════════════════════════════════════════════════════

    function showAuthAlert(formId, message, type = 'error') {
        const form = document.getElementById(formId);
        if (!form) return;

        // Remove existing alert
        const existing = form.querySelector('.auth-alert');
        if (existing) existing.remove();

        const alert = document.createElement('div');
        alert.className = `auth-alert ${type}`;
        alert.innerHTML = `<span>${type === 'error' ? '❌' : type === 'success' ? '✅' : 'ℹ️'}</span> ${message}`;

        form.insertBefore(alert, form.firstChild);

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (alert.parentNode) {
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 300);
            }
        }, 5000);
    }

    /**
     * Set button loading state.
     * @param {HTMLButtonElement} btn
     * @param {boolean} loading
     */
    function setButtonLoading(btn, loading) {
        if (!btn) return;
        const originalText = btn.getAttribute('data-text') || btn.textContent;

        if (loading) {
            btn.setAttribute('data-text', originalText);
            btn.innerHTML = '<span class="spinner spinner-sm"></span> Please wait...';
            btn.disabled = true;
        } else {
            btn.textContent = originalText;
            btn.disabled = false;
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Login Form Handler
    // ══════════════════════════════════════════════════════════════

    function handleLogin(e) {
        e.preventDefault();

        const email = document.getElementById('login-email')?.value.trim();
        const password = document.getElementById('login-password')?.value;
        const submitBtn = e.target.querySelector('button[type="submit"]');

        // Validation
        if (!email || !password) {
            showAuthAlert('login-form', 'Please fill in all fields');
            return;
        }

        if (!isValidEmail(email)) {
            showAuthAlert('login-form', 'Please enter a valid email address');
            return;
        }

        // Submit
        setButtonLoading(submitBtn, true);

        MediTrack.api('/api/auth/login', {
            method: 'POST',
            body: { email, password }
        })
        .then(data => {
            showAuthAlert('login-form', 'Login successful! Redirecting...', 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 800);
        })
        .catch(error => {
            showAuthAlert('login-form', error.message);
            setButtonLoading(submitBtn, false);
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Signup Form Handler
    // ══════════════════════════════════════════════════════════════

    function handleSignup(e) {
        e.preventDefault();

        const name = document.getElementById('signup-name')?.value.trim();
        const email = document.getElementById('signup-email')?.value.trim();
        const password = document.getElementById('signup-password')?.value;
        const confirmPassword = document.getElementById('signup-confirm-password')?.value;
        const submitBtn = e.target.querySelector('button[type="submit"]');

        // Validation
        if (!name || !email || !password || !confirmPassword) {
            showAuthAlert('signup-form', 'Please fill in all fields');
            return;
        }

        if (name.length < 2) {
            showAuthAlert('signup-form', 'Name must be at least 2 characters');
            return;
        }

        if (!isValidEmail(email)) {
            showAuthAlert('signup-form', 'Please enter a valid email address');
            return;
        }

        if (password.length < 6) {
            showAuthAlert('signup-form', 'Password must be at least 6 characters');
            return;
        }

        if (password !== confirmPassword) {
            showAuthAlert('signup-form', 'Passwords do not match');
            return;
        }

        // Submit
        setButtonLoading(submitBtn, true);

        MediTrack.api('/api/auth/signup', {
            method: 'POST',
            body: { name, email, password }
        })
        .then(data => {
            showAuthAlert('signup-form', 'Account created successfully! Redirecting...', 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 800);
        })
        .catch(error => {
            showAuthAlert('signup-form', error.message);
            setButtonLoading(submitBtn, false);
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Forgot Password Form Handler
    // ══════════════════════════════════════════════════════════════

    function handleForgotPassword(e) {
        e.preventDefault();

        const email = document.getElementById('forgot-email')?.value.trim();
        const submitBtn = e.target.querySelector('button[type="submit"]');

        if (!email) {
            showAuthAlert('forgot-form', 'Please enter your email address');
            return;
        }

        if (!isValidEmail(email)) {
            showAuthAlert('forgot-form', 'Please enter a valid email address');
            return;
        }

        setButtonLoading(submitBtn, true);

        MediTrack.api('/api/auth/forgot-password', {
            method: 'POST',
            body: { email }
        })
        .then(data => {
            showAuthAlert('forgot-form', data.message || 'Password reset link sent to your email!', 'success');
            setButtonLoading(submitBtn, false);
        })
        .catch(error => {
            showAuthAlert('forgot-form', error.message);
            setButtonLoading(submitBtn, false);
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Password Visibility Toggle
    // ══════════════════════════════════════════════════════════════

    function togglePasswordVisibility(inputId) {
        const input = document.getElementById(inputId);
        const toggle = input?.parentElement.querySelector('.password-toggle');

        if (input) {
            const isPassword = input.type === 'password';
            input.type = isPassword ? 'text' : 'password';
            if (toggle) {
                toggle.textContent = isPassword ? '🙈' : '👁️';
            }
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Initialization
    // ══════════════════════════════════════════════════════════════

    function init() {
        // Login form
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', handleLogin);
        }

        // Signup form
        const signupForm = document.getElementById('signup-form');
        if (signupForm) {
            signupForm.addEventListener('submit', handleSignup);
        }

        // Forgot password form
        const forgotForm = document.getElementById('forgot-form');
        if (forgotForm) {
            forgotForm.addEventListener('submit', handleForgotPassword);
        }

        // Password strength meter
        const passwordInput = document.getElementById('signup-password');
        if (passwordInput) {
            passwordInput.addEventListener('input', function () {
                updatePasswordStrength(this.value);
            });
        }

        // Password toggle buttons
        document.querySelectorAll('.password-toggle').forEach(btn => {
            btn.addEventListener('click', function () {
                const inputId = this.getAttribute('data-target');
                togglePasswordVisibility(inputId);
            });
        });
    }

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // Expose for global use
    window.MediTrackAuth = {
        togglePassword: togglePasswordVisibility
    };
})();
