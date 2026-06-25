/**
 * MediTrack - Adherence Charts Module
 * Chart.js integration for daily, weekly, and monthly adherence reports.
 */

(function () {
    'use strict';

    let weeklyChart = null;
    let monthlyChart = null;

    // ══════════════════════════════════════════════════════════════
    // Chart.js Theme Colors
    // ══════════════════════════════════════════════════════════════

    function getChartColors() {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        return {
            taken: '#22c55e',
            skipped: '#ef4444',
            line: '#3b82f6',
            grid: isDark ? 'rgba(148, 163, 184, 0.1)' : 'rgba(148, 163, 184, 0.15)',
            text: isDark ? '#94a3b8' : '#64748b',
            bg: isDark ? 'rgba(34, 197, 94, 0.1)' : 'rgba(34, 197, 94, 0.15)',
            bgSkipped: isDark ? 'rgba(239, 68, 68, 0.1)' : 'rgba(239, 68, 68, 0.15)'
        };
    }

    // ══════════════════════════════════════════════════════════════
    // Weekly Chart
    // ══════════════════════════════════════════════════════════════

    async function loadWeeklyChart() {
        try {
            const data = await MediTrack.api('/api/adherence/weekly');
            const report = data.report;
            renderWeeklyChart(report);
            updateOverallStat('weekly-overall', report.overall);
        } catch (error) {
            console.error('Failed to load weekly chart:', error);
        }
    }

    function renderWeeklyChart(report) {
        const canvas = document.getElementById('weekly-chart');
        if (!canvas) return;

        const colors = getChartColors();

        if (weeklyChart) weeklyChart.destroy();

        weeklyChart = new Chart(canvas.getContext('2d'), {
            type: 'bar',
            data: {
                labels: report.labels,
                datasets: [
                    {
                        label: 'Taken',
                        data: report.taken,
                        backgroundColor: colors.taken,
                        borderRadius: 6,
                        borderSkipped: false
                    },
                    {
                        label: 'Skipped',
                        data: report.skipped,
                        backgroundColor: colors.skipped,
                        borderRadius: 6,
                        borderSkipped: false
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            color: colors.text,
                            usePointStyle: true,
                            pointStyle: 'circle',
                            padding: 16,
                            font: { family: "'Inter', sans-serif", size: 12 }
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleFont: { family: "'Inter', sans-serif" },
                        bodyFont: { family: "'Inter', sans-serif" },
                        cornerRadius: 8,
                        padding: 12
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: colors.text, font: { family: "'Inter', sans-serif" } }
                    },
                    y: {
                        beginAtZero: true,
                        grid: { color: colors.grid },
                        ticks: {
                            color: colors.text,
                            stepSize: 1,
                            font: { family: "'Inter', sans-serif" }
                        }
                    }
                }
            }
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Monthly Chart
    // ══════════════════════════════════════════════════════════════

    async function loadMonthlyChart() {
        try {
            const data = await MediTrack.api('/api/adherence/monthly');
            const report = data.report;
            renderMonthlyChart(report);
            updateOverallStat('monthly-overall', report.overall);
            renderWeeklyBreakdown(report.weeklyBreakdown);
        } catch (error) {
            console.error('Failed to load monthly chart:', error);
        }
    }

    function renderMonthlyChart(report) {
        const canvas = document.getElementById('monthly-chart');
        if (!canvas) return;

        const colors = getChartColors();

        if (monthlyChart) monthlyChart.destroy();

        monthlyChart = new Chart(canvas.getContext('2d'), {
            type: 'line',
            data: {
                labels: report.labels,
                datasets: [
                    {
                        label: 'Adherence %',
                        data: report.percentages,
                        borderColor: colors.line,
                        backgroundColor: colors.bg,
                        fill: true,
                        tension: 0.4,
                        pointRadius: 3,
                        pointHoverRadius: 6,
                        borderWidth: 2
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            color: colors.text,
                            usePointStyle: true,
                            font: { family: "'Inter', sans-serif", size: 12 }
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        cornerRadius: 8,
                        padding: 12,
                        callbacks: {
                            label: function (context) {
                                return `Adherence: ${context.parsed.y}%`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: {
                            color: colors.text,
                            maxTicksLimit: 10,
                            font: { family: "'Inter', sans-serif" }
                        }
                    },
                    y: {
                        beginAtZero: true,
                        max: 100,
                        grid: { color: colors.grid },
                        ticks: {
                            color: colors.text,
                            callback: val => val + '%',
                            font: { family: "'Inter', sans-serif" }
                        }
                    }
                }
            }
        });
    }

    // ══════════════════════════════════════════════════════════════
    // Weekly Breakdown Table
    // ══════════════════════════════════════════════════════════════

    function renderWeeklyBreakdown(breakdown) {
        const container = document.getElementById('weekly-breakdown');
        if (!container || !breakdown) return;

        let html = '<div class="breakdown-cards">';
        breakdown.forEach(week => {
            const color = week.percentage >= 80 ? 'success' : week.percentage >= 50 ? 'warning' : 'danger';
            html += `
                <div class="stat-card">
                    <div class="card-icon ${color === 'success' ? 'green' : color === 'warning' ? 'orange' : 'red'}">
                        ${week.percentage >= 80 ? '🎯' : week.percentage >= 50 ? '📊' : '⚠️'}
                    </div>
                    <div class="stat-info">
                        <div class="stat-value">${week.percentage}%</div>
                        <div class="stat-label">${week.week}</div>
                    </div>
                </div>
            `;
        });
        html += '</div>';
        container.innerHTML = html;
    }

    // ══════════════════════════════════════════════════════════════
    // Missed Stats
    // ══════════════════════════════════════════════════════════════

    async function loadMissedStats() {
        try {
            const data = await MediTrack.api('/api/adherence/missed');
            renderMissedStats(data.stats);
        } catch (error) {
            console.error('Failed to load missed stats:', error);
        }
    }

    function renderMissedStats(stats) {
        const container = document.getElementById('missed-stats');
        if (!container) return;

        let html = `
            <div class="stat-card">
                <div class="card-icon red">⚠️</div>
                <div class="stat-info">
                    <div class="stat-value">${stats.totalMissed}</div>
                    <div class="stat-label">Total Missed (30 days)</div>
                </div>
            </div>
        `;

        if (stats.mostMissed && stats.mostMissed.length > 0) {
            html += '<h4 style="margin: 16px 0 8px;">Most Missed Medicines</h4>';
            stats.mostMissed.forEach(med => {
                html += `
                    <div class="medicine-card" style="cursor: default;">
                        <div class="medicine-type-icon" style="background: var(--danger-bg);">❌</div>
                        <div class="medicine-details">
                            <div class="medicine-name">${med.medicineName}</div>
                            <div class="medicine-meta">Missed ${med.count} times</div>
                        </div>
                    </div>
                `;
            });
        }

        container.innerHTML = html;
    }

    // ══════════════════════════════════════════════════════════════
    // Helpers
    // ══════════════════════════════════════════════════════════════

    function updateOverallStat(id, value) {
        const el = document.getElementById(id);
        if (el) el.textContent = `${value}%`;
    }

    // Tab switching
    function switchTab(tabName) {
        document.querySelectorAll('.chart-tab').forEach(tab => {
            tab.classList.toggle('active', tab.getAttribute('data-tab') === tabName);
        });

        document.querySelectorAll('.chart-panel').forEach(panel => {
            panel.classList.toggle('hidden', panel.id !== `panel-${tabName}`);
        });

        if (tabName === 'weekly' && !weeklyChart) loadWeeklyChart();
        if (tabName === 'monthly' && !monthlyChart) loadMonthlyChart();
    }

    // ══════════════════════════════════════════════════════════════
    // Initialize
    // ══════════════════════════════════════════════════════════════

    function init() {
        if (!document.getElementById('adherence-page')) return;

        // Load default tab (weekly)
        loadWeeklyChart();
        loadMissedStats();

        // Tab click handlers
        document.querySelectorAll('.chart-tab').forEach(tab => {
            tab.addEventListener('click', () => switchTab(tab.getAttribute('data-tab')));
        });

        // Listen for theme changes to update chart colors
        const observer = new MutationObserver(() => {
            if (weeklyChart) loadWeeklyChart();
            if (monthlyChart) loadMonthlyChart();
        });
        observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.MediTrackCharts = { switchTab };
})();
