/**
 * MediTrack - History Page Module
 * Displays medicine history with date and status filters.
 */

(function () {
    'use strict';

    // ══════════════════════════════════════════════════════════════
    // Load & Render History
    // ══════════════════════════════════════════════════════════════

    async function loadHistory() {
        const container = document.getElementById('history-list');
        if (!container) return;

        const startDate = document.getElementById('filter-start-date')?.value || '';
        const endDate = document.getElementById('filter-end-date')?.value || '';
        const action = document.getElementById('filter-action')?.value || 'all';

        try {
            let url = '/api/history?';
            if (startDate) url += `startDate=${startDate}&`;
            if (endDate) url += `endDate=${endDate}&`;
            if (action) url += `action=${action}`;

            const data = await MediTrack.api(url);
            const history = data.history || [];

            if (history.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-icon">📋</div>
                        <h3 class="empty-title">No History Found</h3>
                        <p class="empty-text">Your medicine history will appear here once you start tracking.</p>
                    </div>
                `;
                return;
            }

            // Group by date
            const grouped = {};
            history.forEach(record => {
                const dateKey = record.date;
                if (!grouped[dateKey]) grouped[dateKey] = [];
                grouped[dateKey].push(record);
            });

            let html = '';
            Object.keys(grouped).sort().reverse().forEach(dateKey => {
                html += `
                    <div class="history-date-group animate-fade-in">
                        <h3 class="history-date-header">
                            📅 ${MediTrack.formatDate(dateKey)}
                        </h3>
                        <div class="history-items">
                `;

                grouped[dateKey].forEach(record => {
                    const icon = record.action === 'taken' ? '✅' : '❌';
                    const badgeClass = record.action === 'taken' ? 'badge-success' : 'badge-danger';
                    const time = MediTrack.formatTime(record.scheduledTime);
                    const actionTime = new Date(record.actionTime).toLocaleTimeString('en-IN', {
                        hour: '2-digit',
                        minute: '2-digit'
                    });

                    html += `
                        <div class="history-item">
                            <span class="history-icon">${icon}</span>
                            <div class="history-details">
                                <div class="history-name">${record.medicineName}</div>
                                <div class="history-meta">
                                    Scheduled: ${time} • Recorded: ${actionTime}
                                </div>
                            </div>
                            <span class="badge ${badgeClass}">${record.action}</span>
                        </div>
                    `;
                });

                html += `</div></div>`;
            });

            container.innerHTML = html;

        } catch (error) {
            MediTrack.showToast('Error', 'Failed to load history', 'error');
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Initialize
    // ══════════════════════════════════════════════════════════════

    function init() {
        if (!document.getElementById('history-page')) return;

        loadHistory();

        // Bind filter change handlers
        ['filter-start-date', 'filter-end-date', 'filter-action'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener('change', loadHistory);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.MediTrackHistory = { refresh: loadHistory };
})();
