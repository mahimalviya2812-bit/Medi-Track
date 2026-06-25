/**
 * MediTrack - Reminder System Module
 * Browser notification integration, periodic reminder checking,
 * and notification permission management.
 */

(function () {
    'use strict';

    let reminderCheckInterval = null;
    let notifiedReminders = new Set(); // Track already notified to avoid duplicates

    // ══════════════════════════════════════════════════════════════
    // Notification Permission
    // ══════════════════════════════════════════════════════════════

    /**
     * Request browser notification permission.
     * @returns {Promise<string>} Permission status
     */
    async function requestNotificationPermission() {
        if (!('Notification' in window)) {
            console.log('Browser does not support notifications');
            return 'unsupported';
        }

        if (Notification.permission === 'granted') {
            return 'granted';
        }

        if (Notification.permission !== 'denied') {
            const permission = await Notification.requestPermission();
            return permission;
        }

        return Notification.permission;
    }

    /**
     * Show a browser notification.
     * @param {string} title
     * @param {string} body
     * @param {Object} options
     */
    function showNotification(title, body, options = {}) {
        if (Notification.permission !== 'granted') return;

        const notification = new Notification(title, {
            body: body,
            icon: '/static/images/icon-192.png',
            badge: '/static/images/icon-72.png',
            tag: options.tag || 'meditrack-reminder',
            vibrate: [200, 100, 200],
            requireInteraction: true,
            ...options
        });

        notification.onclick = function () {
            window.focus();
            notification.close();
            if (options.onclick) options.onclick();
        };

        // Auto close after 30 seconds
        setTimeout(() => notification.close(), 30000);
    }

    // ══════════════════════════════════════════════════════════════
    // Reminder Checker - Runs every 30 seconds
    // ══════════════════════════════════════════════════════════════

    /**
     * Check if any medicines are due for a reminder.
     */
    async function checkReminders() {
        try {
            const [medsData, statusData] = await Promise.all([
                MediTrack.api('/api/medicines/today'),
                MediTrack.api('/api/reminders/status')
            ]);

            const medicines = medsData.medicines || [];
            const status = statusData.status || {};
            const now = new Date();
            const currentMinutes = now.getHours() * 60 + now.getMinutes();

            medicines.forEach(med => {
                (med.reminderTimes || []).forEach(time => {
                    const [h, m] = time.split(':').map(Number);
                    const reminderMinutes = h * 60 + m;
                    const statusKey = `${med.medicineId}_${time}`;
                    const reminderKey = `${statusKey}_${now.toDateString()}`;

                    // Check if within 2 minutes of reminder time and not already actioned
                    if (Math.abs(currentMinutes - reminderMinutes) <= 2 &&
                        !status[statusKey] &&
                        !notifiedReminders.has(reminderKey)) {

                        notifiedReminders.add(reminderKey);

                        // Show browser notification
                        showNotification(
                            `💊 Time for ${med.medicineName}`,
                            `${med.dosage} - ${MediTrack.formatTime(time)}`,
                            {
                                tag: `reminder-${statusKey}`,
                                onclick: () => window.location.href = '/dashboard'
                            }
                        );

                        // Also show in-app reminder modal
                        showReminderModal(med, time);
                    }
                });
            });
        } catch (error) {
            // Silently fail - will retry next interval
            console.debug('Reminder check failed:', error.message);
        }
    }

    // ══════════════════════════════════════════════════════════════
    // In-App Reminder Modal
    // ══════════════════════════════════════════════════════════════

    function showReminderModal(medicine, time) {
        const overlay = document.getElementById('reminder-modal-overlay');
        if (!overlay) return;

        overlay.innerHTML = `
            <div class="modal">
                <div class="reminder-alert">
                    <div class="alert-icon">💊</div>
                    <h3 class="alert-title">Time for Your Medicine!</h3>
                    <p class="alert-subtitle">
                        <strong>${medicine.medicineName}</strong><br>
                        ${medicine.dosage} • ${MediTrack.formatTime(time)}
                    </p>
                    <div class="alert-actions">
                        <button class="btn btn-success" id="reminder-take-btn">
                            ✓ Take Now
                        </button>
                        <button class="btn btn-warning" id="reminder-snooze-btn">
                            🔔 Snooze (10 min)
                        </button>
                        <button class="btn btn-ghost" id="reminder-skip-btn">
                            ✕ Skip
                        </button>
                    </div>
                </div>
            </div>
        `;

        overlay.classList.add('active');

        // Bind buttons
        document.getElementById('reminder-take-btn')?.addEventListener('click', async () => {
            await MediTrack.api('/api/reminders/taken', {
                method: 'POST',
                body: {
                    medicineId: medicine.medicineId,
                    medicineName: medicine.medicineName,
                    scheduledTime: time
                }
            });
            overlay.classList.remove('active');
            MediTrack.showToast('✅ Medicine Taken', `${medicine.medicineName} marked as taken`, 'success');
            if (window.MediTrackDashboard) MediTrackDashboard.refresh();
        });

        document.getElementById('reminder-snooze-btn')?.addEventListener('click', async () => {
            await MediTrack.api('/api/reminders/snooze', {
                method: 'POST',
                body: { medicineId: medicine.medicineId, scheduledTime: time }
            });
            overlay.classList.remove('active');
            MediTrack.showToast('🔔 Snoozed', 'Reminder in 10 minutes', 'info');
        });

        document.getElementById('reminder-skip-btn')?.addEventListener('click', async () => {
            await MediTrack.api('/api/reminders/skipped', {
                method: 'POST',
                body: {
                    medicineId: medicine.medicineId,
                    medicineName: medicine.medicineName,
                    scheduledTime: time
                }
            });
            overlay.classList.remove('active');
            MediTrack.showToast('⏭️ Skipped', `${medicine.medicineName} skipped`, 'warning');
            if (window.MediTrackDashboard) MediTrackDashboard.refresh();
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Service Worker Registration
    // ══════════════════════════════════════════════════════════════

    async function registerServiceWorker() {
        if ('serviceWorker' in navigator) {
            try {
                const registration = await navigator.serviceWorker.register('/static/sw.js');
                console.log('Service Worker registered:', registration.scope);
            } catch (error) {
                console.log('Service Worker registration failed:', error);
            }
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Initialize
    // ══════════════════════════════════════════════════════════════

    async function init() {
        // Only run on authenticated pages
        const isAuthPage = window.location.pathname.includes('/login') ||
                          window.location.pathname.includes('/signup') ||
                          window.location.pathname.includes('/forgot');

        if (isAuthPage) return;

        // Request notification permission
        await requestNotificationPermission();

        // Register service worker
        await registerServiceWorker();

        // Start periodic reminder checker (every 30 seconds)
        checkReminders(); // Immediate first check
        reminderCheckInterval = setInterval(checkReminders, 30000);

        // Clean up on page unload
        window.addEventListener('beforeunload', () => {
            if (reminderCheckInterval) clearInterval(reminderCheckInterval);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.MediTrackReminders = {
        requestPermission: requestNotificationPermission,
        check: checkReminders
    };
})();
