/**
 * MediTrack - Main Application Logic
 * Core utilities: API helper, toast notifications, navigation,
 * sidebar toggle, and global event handlers.
 */

(function () {
    'use strict';

    // ── Global App Object ─────────────────────────────────────────
    window.MediTrack = window.MediTrack || {};

    // ══════════════════════════════════════════════════════════════
    // API Helper - Fetch wrapper with auth and error handling
    // ══════════════════════════════════════════════════════════════

    /**
     * Make an authenticated API request.
     * @param {string} url - API endpoint
     * @param {Object} options - Fetch options (method, body, etc.)
     * @returns {Promise<Object>} Parsed JSON response
     */
    MediTrack.api = async function (url, options = {}) {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'same-origin'
        };

        const config = { ...defaultOptions, ...options };

        if (options.body && typeof options.body === 'object') {
            config.body = JSON.stringify(options.body);
        }

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok && !data.success) {
                throw new Error(data.error || `Request failed (${response.status})`);
            }

            return data;
        } catch (error) {
            if (error.name === 'TypeError' && error.message === 'Failed to fetch') {
                throw new Error('Network error. Please check your connection.');
            }
            throw error;
        }
    };

    // ══════════════════════════════════════════════════════════════
    // Toast Notification System
    // ══════════════════════════════════════════════════════════════

    const TOAST_ICONS = {
        success: '✅',
        error: '❌',
        warning: '⚠️',
        info: 'ℹ️'
    };

    /**
     * Show a toast notification.
     * @param {string} title - Toast title
     * @param {string} message - Toast message
     * @param {'success'|'error'|'warning'|'info'} type - Toast type
     * @param {number} duration - Auto-dismiss duration in ms (default: 4000)
     */
    MediTrack.showToast = function (title, message, type = 'info', duration = 4000) {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <span class="toast-icon">${TOAST_ICONS[type] || 'ℹ️'}</span>
            <div class="toast-content">
                <div class="toast-title">${title}</div>
                ${message ? `<div class="toast-message">${message}</div>` : ''}
            </div>
            <button class="toast-close" onclick="this.closest('.toast').remove()">✕</button>
        `;

        container.appendChild(toast);

        // Auto dismiss
        if (duration > 0) {
            setTimeout(() => {
                toast.classList.add('toast-removing');
                setTimeout(() => toast.remove(), 300);
            }, duration);
        }
    };

    // ══════════════════════════════════════════════════════════════
    // Navigation & Sidebar
    // ══════════════════════════════════════════════════════════════

    /**
     * Toggle sidebar visibility on mobile/tablet.
     */
    MediTrack.toggleSidebar = function () {
        const sidebar = document.getElementById('sidebar');
        const overlay = document.getElementById('sidebar-overlay');

        if (sidebar) sidebar.classList.toggle('open');
        if (overlay) overlay.classList.toggle('active');
    };

    /**
     * Close sidebar.
     */
    MediTrack.closeSidebar = function () {
        const sidebar = document.getElementById('sidebar');
        const overlay = document.getElementById('sidebar-overlay');

        if (sidebar) sidebar.classList.remove('open');
        if (overlay) overlay.classList.remove('active');
    };

    /**
     * Set active navigation link based on current URL.
     */
    function setActiveNavLink() {
        const path = window.location.pathname;
        const links = document.querySelectorAll('.nav-link, .bottom-nav-item');

        links.forEach(link => {
            link.classList.remove('active');
            const href = link.getAttribute('href');
            if (href && path.startsWith(href) && href !== '/') {
                link.classList.add('active');
            } else if (href === '/dashboard' && (path === '/' || path === '/dashboard')) {
                link.classList.add('active');
            }
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Button Ripple Effect
    // ══════════════════════════════════════════════════════════════

    function addRippleEffect(e) {
        const btn = e.currentTarget;
        const ripple = document.createElement('span');
        const rect = btn.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;

        ripple.className = 'ripple';
        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';

        btn.appendChild(ripple);
        setTimeout(() => ripple.remove(), 600);
    }

    // ══════════════════════════════════════════════════════════════
    // Utility Functions
    // ══════════════════════════════════════════════════════════════

    /**
     * Format a date string for display.
     * @param {string} dateStr - ISO date string or YYYY-MM-DD
     * @returns {string} Formatted date string
     */
    MediTrack.formatDate = function (dateStr) {
        if (!dateStr) return '';
        const d = new Date(dateStr);
        return d.toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'short',
            year: 'numeric'
        });
    };

    /**
     * Format time for display (12-hour format).
     * @param {string} timeStr - Time in HH:MM format
     * @returns {string} Formatted time (e.g., "8:00 AM")
     */
    MediTrack.formatTime = function (timeStr) {
        if (!timeStr) return '';
        const [hours, minutes] = timeStr.split(':').map(Number);
        const period = hours >= 12 ? 'PM' : 'AM';
        const displayHours = hours % 12 || 12;
        return `${displayHours}:${minutes.toString().padStart(2, '0')} ${period}`;
    };

    /**
     * Get medicine type emoji.
     * @param {string} type - Medicine type
     * @returns {string} Emoji
     */
    MediTrack.getMedicineEmoji = function (type) {
        const emojis = {
            'tablet': '💊',
            'capsule': '🔵',
            'syrup': '🧴',
            'injection': '💉'
        };
        return emojis[type] || '💊';
    };

    /**
     * Get frequency display text.
     * @param {string} freq - Frequency key
     * @returns {string} Display text
     */
    MediTrack.getFrequencyText = function (freq) {
        const texts = {
            'once': 'Once Daily',
            'twice': 'Twice Daily',
            'thrice': 'Three Times Daily',
            'custom': 'Custom Schedule'
        };
        return texts[freq] || freq;
    };

    /**
     * Get greeting based on time of day.
     * @returns {string} Greeting text with emoji
     */
    MediTrack.getGreeting = function () {
        const hour = new Date().getHours();
        if (hour < 12) return { text: 'Good Morning', emoji: '🌅' };
        if (hour < 17) return { text: 'Good Afternoon', emoji: '☀️' };
        if (hour < 21) return { text: 'Good Evening', emoji: '🌆' };
        return { text: 'Good Night', emoji: '🌙' };
    };

    /**
     * Get today's date formatted.
     * @returns {string} e.g., "Tuesday, 17 June 2025"
     */
    MediTrack.getTodayFormatted = function () {
        return new Date().toLocaleDateString('en-IN', {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
            year: 'numeric'
        });
    };

    /**
     * Debounce function.
     * @param {Function} func - Function to debounce
     * @param {number} wait - Wait time in ms
     * @returns {Function} Debounced function
     */
    MediTrack.debounce = function (func, wait = 300) {
        let timeout;
        return function (...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    };

    /**
     * Show/hide loading overlay.
     * @param {boolean} show - Show or hide
     */
    MediTrack.setLoading = function (show) {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.classList.toggle('active', show);
        }
    };

    // ══════════════════════════════════════════════════════════════
    // Initialization
    // ══════════════════════════════════════════════════════════════

    function init() {
        // Set active navigation
        setActiveNavLink();

        // Add ripple effect to all buttons
        document.querySelectorAll('.btn').forEach(btn => {
            btn.addEventListener('click', addRippleEffect);
        });

        // Sidebar overlay click to close
        const sidebarOverlay = document.getElementById('sidebar-overlay');
        if (sidebarOverlay) {
            sidebarOverlay.addEventListener('click', MediTrack.closeSidebar);
        }

        // Close sidebar on nav link click (mobile)
        document.querySelectorAll('.sidebar .nav-link').forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth < 1024) {
                    MediTrack.closeSidebar();
                }
            });
        });

        console.log('💊 MediTrack App initialized');
    }

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
