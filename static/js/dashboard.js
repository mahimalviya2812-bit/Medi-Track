/**
 * MediTrack - Dashboard Module
 * Renders today's medicines, adherence ring, greeting,
 * upcoming reminders, and health tip.
 */

(function () {
    'use strict';

    let todaysMedicines = [];
    let reminderStatus = {};

    // ══════════════════════════════════════════════════════════════
    // Dashboard Initialization
    // ══════════════════════════════════════════════════════════════

    async function initDashboard() {
        renderGreeting();
        await Promise.all([
            loadTodaysMedicines(),
            loadAdherenceOverview(),
            loadHealthTip()
        ]);
    }

    // ══════════════════════════════════════════════════════════════
    // Greeting Section
    // ══════════════════════════════════════════════════════════════

    function renderGreeting() {
        const greetingEl = document.getElementById('greeting-section');
        if (!greetingEl) return;

        const greeting = MediTrack.getGreeting();
        const userName = document.body.getAttribute('data-user-name') || 'there';

        greetingEl.innerHTML = `
            <h1 class="greeting-text">
                <span class="greeting-emoji">${greeting.emoji}</span>
                ${greeting.text}, ${userName}!
            </h1>
            <p class="greeting-sub">Here's your medicine schedule for today</p>
            <p class="greeting-date">📅 ${MediTrack.getTodayFormatted()}</p>
        `;
    }

    // ══════════════════════════════════════════════════════════════
    // Today's Medicines
    // ══════════════════════════════════════════════════════════════

    async function loadTodaysMedicines() {
        try {
            const [medsData, statusData] = await Promise.all([
                MediTrack.api('/api/medicines/today'),
                MediTrack.api('/api/reminders/status')
            ]);

            todaysMedicines = medsData.medicines || [];
            reminderStatus = statusData.status || {};

            renderTodaysMedicines();
            renderStats();
        } catch (error) {
            console.error('Error loading medicines:', error);
        }
    }

    function renderTodaysMedicines() {
        const container = document.getElementById('today-medicines-list');
        if (!container) return;

        if (todaysMedicines.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">💊</div>
                    <h3 class="empty-title">No Medicines for Today</h3>
                    <p class="empty-text">Add your first medicine to start tracking your health journey.</p>
                    <a href="/medicines/add" class="btn btn-primary">
                        ➕ Add Medicine
                    </a>
                </div>
            `;
            return;
        }

        // Group medicines by time
        const timeGroups = {};
        todaysMedicines.forEach(med => {
            (med.reminderTimes || ['08:00']).forEach(time => {
                if (!timeGroups[time]) timeGroups[time] = [];
                timeGroups[time].push(med);
            });
        });

        // Sort by time
        const sortedTimes = Object.keys(timeGroups).sort();
        const now = new Date();
        const currentTime = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;

        let html = '';
        sortedTimes.forEach(time => {
            const isPast = time < currentTime;
            const isCurrent = Math.abs(
                parseInt(time.split(':')[0]) * 60 + parseInt(time.split(':')[1]) -
                now.getHours() * 60 - now.getMinutes()
            ) <= 30;

            const dotClass = isCurrent ? 'current' : isPast ? 'past' : 'upcoming';

            html += `
                <div class="time-group">
                    <div class="time-group-header">
                        <span class="time-dot ${dotClass}"></span>
                        <span class="time-label">${MediTrack.formatTime(time)}</span>
                    </div>
            `;

            timeGroups[time].forEach(med => {
                const statusKey = `${med.medicineId}_${time}`;
                const status = reminderStatus[statusKey] || 'pending';

                html += renderReminderItem(med, time, status);
            });

            html += '</div>';
        });

        container.innerHTML = html;

        // Bind action buttons
        bindReminderActions();
    }

    function renderReminderItem(med, time, status) {
        const emoji = MediTrack.getMedicineEmoji(med.type);
        const statusBadge = getStatusBadge(status);
        const showActions = status === 'pending' || status === 'snoozed';

        return `
            <div class="reminder-item ${status}" data-medicine-id="${med.medicineId}" data-time="${time}">
                <div class="item-icon medicine-type-icon ${med.type}">${emoji}</div>
                <div class="item-details">
                    <div class="item-name">${med.medicineName}</div>
                    <div class="item-meta">${med.dosage} • ${med.type} ${statusBadge}</div>
                </div>
                ${showActions ? `
                    <div class="item-actions">
                        <button class="action-btn take" title="Mark as Taken"
                            onclick="MediTrackDashboard.markTaken('${med.medicineId}', '${med.medicineName}', '${time}')">
                            ✓
                        </button>
                        <button class="action-btn skip" title="Skip"
                            onclick="MediTrackDashboard.markSkipped('${med.medicineId}', '${med.medicineName}', '${time}')">
                            ✕
                        </button>
                        <button class="action-btn snooze" title="Snooze 10min"
                            onclick="MediTrackDashboard.snooze('${med.medicineId}', '${time}')">
                            🔔
                        </button>
                    </div>
                ` : `
                    <span class="badge badge-${status === 'taken' ? 'success' : status === 'skipped' ? 'danger' : 'warning'}">
                        ${status}
                    </span>
                `}
            </div>
        `;
    }

    function getStatusBadge(status) {
        const badges = {
            'taken': '<span class="badge badge-success">✓ Taken</span>',
            'skipped': '<span class="badge badge-danger">✕ Skipped</span>',
            'snoozed': '<span class="badge badge-warning">🔔 Snoozed</span>',
            'pending': ''
        };
        return badges[status] || '';
    }

    // ── Reminder Actions ──────────────────────────────────────────

    async function markTaken(medicineId, medicineName, scheduledTime) {
        try {
            await MediTrack.api('/api/reminders/taken', {
                method: 'POST',
                body: { medicineId, medicineName, scheduledTime }
            });

            MediTrack.showToast('✅ Medicine Taken', `${medicineName} marked as taken`, 'success');
            await loadTodaysMedicines();
            await loadAdherenceOverview();
        } catch (error) {
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    async function markSkipped(medicineId, medicineName, scheduledTime) {
        try {
            await MediTrack.api('/api/reminders/skipped', {
                method: 'POST',
                body: { medicineId, medicineName, scheduledTime }
            });

            MediTrack.showToast('⏭️ Medicine Skipped', `${medicineName} marked as skipped`, 'warning');
            await loadTodaysMedicines();
            await loadAdherenceOverview();
        } catch (error) {
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    async function snooze(medicineId, scheduledTime) {
        try {
            const data = await MediTrack.api('/api/reminders/snooze', {
                method: 'POST',
                body: { medicineId, scheduledTime }
            });

            MediTrack.showToast('🔔 Snoozed', data.message || 'Reminder snoozed for 10 minutes', 'info');
            await loadTodaysMedicines();
        } catch (error) {
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    function bindReminderActions() {
        // Actions are bound via onclick in HTML
    }

    // ══════════════════════════════════════════════════════════════
    // Stats Cards
    // ══════════════════════════════════════════════════════════════

    function renderStats() {
        const totalMeds = todaysMedicines.length;

        let totalReminders = 0;
        let taken = 0;
        let pending = 0;

        todaysMedicines.forEach(med => {
            const times = med.reminderTimes || ['08:00'];
            totalReminders += times.length;

            times.forEach(time => {
                const key = `${med.medicineId}_${time}`;
                const status = reminderStatus[key];
                if (status === 'taken') taken++;
                else if (!status || status === 'pending' || status === 'snoozed') pending++;
            });
        });

        updateStatCard('stat-total-medicines', totalMeds, 'Total Medicines');
        updateStatCard('stat-taken-today', taken, 'Taken Today');
        updateStatCard('stat-pending', pending, 'Pending');
    }

    function updateStatCard(id, value, label) {
        const el = document.getElementById(id);
        if (el) {
            const valueEl = el.querySelector('.stat-value');
            const labelEl = el.querySelector('.stat-label');
            if (valueEl) valueEl.textContent = value;
            if (labelEl) labelEl.textContent = label;
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Adherence Ring
    // ══════════════════════════════════════════════════════════════

    async function loadAdherenceOverview() {
        try {
            const data = await MediTrack.api('/api/adherence/overview?days=7');
            renderAdherenceRing(data.adherence);
        } catch (error) {
            console.error('Error loading adherence:', error);
            renderAdherenceRing({ percentage: 0, taken: 0, skipped: 0, total: 0 });
        }
    }

    function renderAdherenceRing(adherence) {
        const container = document.getElementById('adherence-ring');
        if (!container) return;

        const percentage = adherence.percentage || 0;
        const radius = 60;
        const circumference = 2 * Math.PI * radius;
        const offset = circumference - (percentage / 100) * circumference;

        // Choose color based on percentage
        let strokeColor = '#ef4444'; // red
        if (percentage >= 80) strokeColor = '#22c55e'; // green
        else if (percentage >= 50) strokeColor = '#f59e0b'; // yellow

        container.innerHTML = `
            <div class="progress-ring-container">
                <svg class="progress-ring" width="150" height="150">
                    <circle class="progress-ring-bg" cx="75" cy="75" r="${radius}"
                        stroke-width="10" />
                    <circle class="progress-ring-fill" cx="75" cy="75" r="${radius}"
                        stroke-width="10"
                        stroke="${strokeColor}"
                        stroke-dasharray="${circumference}"
                        stroke-dashoffset="${circumference}"
                        style="transition: stroke-dashoffset 1.5s ease;" />
                </svg>
                <div class="progress-ring-text">
                    <span class="percentage">${percentage}%</span>
                    <span class="label">Weekly</span>
                </div>
            </div>
            <div class="adherence-stats">
                <div class="adherence-stat">
                    <div class="stat-number text-success">${adherence.taken || 0}</div>
                    <div class="stat-text">Taken</div>
                </div>
                <div class="adherence-stat">
                    <div class="stat-number text-danger">${adherence.skipped || 0}</div>
                    <div class="stat-text">Skipped</div>
                </div>
                <div class="adherence-stat">
                    <div class="stat-number">${adherence.total || 0}</div>
                    <div class="stat-text">Total</div>
                </div>
            </div>
        `;

        // Animate the ring after a short delay
        setTimeout(() => {
            const fillCircle = container.querySelector('.progress-ring-fill');
            if (fillCircle) {
                fillCircle.style.strokeDashoffset = offset;
            }
        }, 100);
    }

    // ══════════════════════════════════════════════════════════════
    // Health Tip
    // ══════════════════════════════════════════════════════════════

    async function loadHealthTip() {
        try {
            const data = await MediTrack.api('/api/health-tips');
            renderHealthTip(data.tips?.[0] || '💊 Stay consistent with your medication schedule!');
        } catch (error) {
            renderHealthTip('💊 Stay consistent with your medication schedule!');
        }
    }

    function renderHealthTip(tip) {
        const container = document.getElementById('health-tip');
        if (!container) return;

        container.innerHTML = `
            <div class="health-tip-card">
                <div class="tip-label">💡 Daily Health Tip</div>
                <div class="tip-text">${tip}</div>
            </div>
        `;
    }

    // ══════════════════════════════════════════════════════════════
    // Initialize
    // ══════════════════════════════════════════════════════════════

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            if (document.getElementById('dashboard-page')) {
                initDashboard();
            }
        });
    } else {
        if (document.getElementById('dashboard-page')) {
            initDashboard();
        }
    }

    // Expose global functions for onclick handlers
    window.MediTrackDashboard = {
        markTaken,
        markSkipped,
        snooze,
        refresh: loadTodaysMedicines
    };
})();
