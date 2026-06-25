/**
 * MediTrack - Theme Manager
 * Handles light/dark mode toggle with localStorage persistence
 * and system preference detection.
 */

(function () {
    'use strict';

    const THEME_KEY = 'meditrack-theme';

    /**
     * Get the user's preferred theme from localStorage or system preference.
     * @returns {'light' | 'dark'}
     */
    function getPreferredTheme() {
        const saved = localStorage.getItem(THEME_KEY);
        if (saved) return saved;

        // Check system preference
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            return 'dark';
        }
        return 'light';
    }

    /**
     * Apply theme to the document and update toggle icons.
     * @param {'light' | 'dark'} theme
     */
    function applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem(THEME_KEY, theme);

        // Update all theme toggle buttons
        const toggles = document.querySelectorAll('.theme-toggle');
        toggles.forEach(btn => {
            btn.innerHTML = theme === 'dark' ? '☀️' : '🌙';
            btn.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`);
        });

        // Update meta theme-color for mobile browsers
        const metaTheme = document.querySelector('meta[name="theme-color"]');
        if (metaTheme) {
            metaTheme.setAttribute('content', theme === 'dark' ? '#0f172a' : '#f8fafc');
        }
    }

    /**
     * Toggle between light and dark themes.
     */
    function toggleTheme() {
        const current = document.documentElement.getAttribute('data-theme') || 'light';
        const next = current === 'dark' ? 'light' : 'dark';
        applyTheme(next);

        // Show toast notification
        if (window.MediTrack && window.MediTrack.showToast) {
            window.MediTrack.showToast(
                `${next === 'dark' ? '🌙' : '☀️'} ${next.charAt(0).toUpperCase() + next.slice(1)} Mode`,
                'Theme switched successfully',
                'info',
                2000
            );
        }
    }

    // ── Initialize on DOM Ready ───────────────────────────────────
    function init() {
        // Apply saved/preferred theme immediately
        applyTheme(getPreferredTheme());

        // Bind click handlers to all theme toggle buttons
        document.querySelectorAll('.theme-toggle').forEach(btn => {
            btn.addEventListener('click', toggleTheme);
        });

        // Listen for system theme changes
        if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
                if (!localStorage.getItem(THEME_KEY)) {
                    applyTheme(e.matches ? 'dark' : 'light');
                }
            });
        }
    }

    // Apply theme immediately (before DOM ready) to prevent flash
    applyTheme(getPreferredTheme());

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // Expose to global scope
    window.MediTrackTheme = {
        toggle: toggleTheme,
        apply: applyTheme,
        get: getPreferredTheme
    };
})();
