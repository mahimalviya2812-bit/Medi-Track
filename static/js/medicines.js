/**
 * MediTrack - Medicine Management Module
 * Add, edit, delete medicines with form handling,
 * search suggestions, and medicine list rendering.
 */

(function () {
    'use strict';

    // ══════════════════════════════════════════════════════════════
    // Medicine List Page
    // ══════════════════════════════════════════════════════════════

    async function loadMedicines() {
        const container = document.getElementById('medicines-list');
        if (!container) return;

        try {
            const data = await MediTrack.api('/api/medicines');
            const medicines = data.medicines || [];

            if (medicines.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-icon">💊</div>
                        <h3 class="empty-title">No Medicines Added</h3>
                        <p class="empty-text">Start by adding your first medicine to track your health.</p>
                        <a href="/medicines/add" class="btn btn-primary">➕ Add Medicine</a>
                    </div>
                `;
                return;
            }

            container.innerHTML = medicines.map(med => `
                <div class="medicine-card animate-fade-in" data-id="${med.medicineId}">
                    <div class="medicine-type-icon ${med.type}">
                        ${MediTrack.getMedicineEmoji(med.type)}
                    </div>
                    <div class="medicine-details">
                        <div class="medicine-name">${med.medicineName}</div>
                        <div class="medicine-meta">
                            ${med.dosage} • ${MediTrack.getFrequencyText(med.frequency)}
                            • ${(med.reminderTimes || []).map(t => MediTrack.formatTime(t)).join(', ')}
                        </div>
                        <div class="medicine-meta">
                            📅 ${MediTrack.formatDate(med.startDate)}
                            ${med.endDate ? ' → ' + MediTrack.formatDate(med.endDate) : ' (Ongoing)'}
                            <span class="badge badge-${med.status === 'active' ? 'success' : 'neutral'}">${med.status}</span>
                        </div>
                    </div>
                    <div class="medicine-actions">
                        <a href="/medicines/edit/${med.medicineId}" class="btn btn-ghost btn-sm" title="Edit">✏️</a>
                        <button class="btn btn-ghost btn-sm" title="Delete"
                            onclick="MediTrackMedicines.deleteMedicine('${med.medicineId}', '${med.medicineName}')">
                            🗑️
                        </button>
                    </div>
                </div>
            `).join('');

        } catch (error) {
            MediTrack.showToast('Error', 'Failed to load medicines', 'error');
            console.error(error);
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Add / Edit Medicine Form
    // ══════════════════════════════════════════════════════════════

    async function initMedicineForm() {
        const form = document.getElementById('medicine-form');
        if (!form) return;

        // Check if editing
        const editId = form.getAttribute('data-edit-id');
        if (editId) {
            await loadMedicineForEdit(editId);
        }

        // Handle frequency change → update time fields
        const frequencySelect = document.getElementById('med-frequency');
        if (frequencySelect) {
            frequencySelect.addEventListener('change', updateTimeFields);
            updateTimeFields(); // Initialize
        }

        // Medicine name search suggestions
        const nameInput = document.getElementById('med-name');
        if (nameInput) {
            nameInput.addEventListener('input', MediTrack.debounce(handleNameSearch, 300));
            nameInput.addEventListener('blur', () => {
                setTimeout(() => hideSuggestions(), 200);
            });
        }

        // Form submit
        form.addEventListener('submit', handleMedicineSubmit);
    }

    async function loadMedicineForEdit(medicineId) {
        try {
            const data = await MediTrack.api(`/api/medicines/${medicineId}`);
            const med = data.medicine;

            if (!med) {
                MediTrack.showToast('Error', 'Medicine not found', 'error');
                return;
            }

            // Populate form
            setField('med-name', med.medicineName);
            setField('med-dosage', med.dosage);
            setField('med-type', med.type);
            setField('med-frequency', med.frequency);
            setField('med-start-date', med.startDate);
            setField('med-end-date', med.endDate);
            setField('med-notes', med.notes);

            // Update time fields then set values
            updateTimeFields();
            setTimeout(() => {
                (med.reminderTimes || []).forEach((time, i) => {
                    const input = document.getElementById(`med-time-${i}`);
                    if (input) input.value = time;
                });
            }, 100);

            // Update form title
            const title = document.querySelector('.form-page-title');
            if (title) title.textContent = 'Edit Medicine';

            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) submitBtn.textContent = '💾 Save Changes';

        } catch (error) {
            MediTrack.showToast('Error', 'Failed to load medicine details', 'error');
        }
    }

    function setField(id, value) {
        const el = document.getElementById(id);
        if (el && value !== undefined && value !== null) {
            el.value = value;
        }
    }

    // ── Time Fields Based on Frequency ────────────────────────────
    function updateTimeFields() {
        const frequency = document.getElementById('med-frequency')?.value || 'once';
        const container = document.getElementById('time-fields');
        if (!container) return;

        const timeCount = { 'once': 1, 'twice': 2, 'thrice': 3, 'custom': 4 };
        const count = timeCount[frequency] || 1;
        const labels = ['Morning', 'Afternoon', 'Evening', 'Night'];
        const defaults = ['08:00', '13:00', '19:00', '22:00'];

        let html = '';
        for (let i = 0; i < count; i++) {
            html += `
                <div class="form-group" style="flex: 1; min-width: 120px;">
                    <label class="form-label" for="med-time-${i}">${labels[i] || `Time ${i + 1}`}</label>
                    <input type="time" id="med-time-${i}" class="form-input" value="${defaults[i]}" required>
                </div>
            `;
        }

        container.innerHTML = html;
        container.style.display = 'flex';
        container.style.gap = '12px';
        container.style.flexWrap = 'wrap';
    }

    // ── Medicine Name Search ──────────────────────────────────────
    async function handleNameSearch() {
        const input = document.getElementById('med-name');
        const query = input?.value.trim();

        if (!query || query.length < 2) {
            hideSuggestions();
            return;
        }

        try {
            const data = await MediTrack.api(`/api/medicines/search?q=${encodeURIComponent(query)}`);
            showSuggestions(data.suggestions || []);
        } catch (error) {
            hideSuggestions();
        }
    }

    function showSuggestions(suggestions) {
        let dropdown = document.getElementById('name-suggestions');
        const wrapper = document.getElementById('med-name')?.parentElement;

        if (!wrapper) return;

        if (!dropdown) {
            dropdown = document.createElement('div');
            dropdown.id = 'name-suggestions';
            dropdown.className = 'suggestions-dropdown';
            wrapper.style.position = 'relative';
            wrapper.appendChild(dropdown);
        }

        if (suggestions.length === 0) {
            dropdown.style.display = 'none';
            return;
        }

        dropdown.innerHTML = suggestions.map(name =>
            `<div class="suggestion-item" onclick="MediTrackMedicines.selectSuggestion('${name}')">${name}</div>`
        ).join('');
        dropdown.style.display = 'block';
    }

    function hideSuggestions() {
        const dropdown = document.getElementById('name-suggestions');
        if (dropdown) dropdown.style.display = 'none';
    }

    function selectSuggestion(name) {
        const input = document.getElementById('med-name');
        if (input) input.value = name;
        hideSuggestions();
    }

    // ── Form Submit ───────────────────────────────────────────────
    async function handleMedicineSubmit(e) {
        e.preventDefault();

        const form = e.target;
        const editId = form.getAttribute('data-edit-id');
        const submitBtn = form.querySelector('button[type="submit"]');

        // Collect form data
        const medicineName = document.getElementById('med-name')?.value.trim();
        const dosage = document.getElementById('med-dosage')?.value.trim();
        const type = document.getElementById('med-type')?.value;
        const frequency = document.getElementById('med-frequency')?.value;
        const startDate = document.getElementById('med-start-date')?.value;
        const endDate = document.getElementById('med-end-date')?.value;
        const notes = document.getElementById('med-notes')?.value.trim();

        // Collect reminder times
        const reminderTimes = [];
        let i = 0;
        while (document.getElementById(`med-time-${i}`)) {
            const timeVal = document.getElementById(`med-time-${i}`).value;
            if (timeVal) reminderTimes.push(timeVal);
            i++;
        }

        // Validation
        if (!medicineName || !dosage || !type || !frequency || !startDate) {
            MediTrack.showToast('Validation Error', 'Please fill all required fields', 'error');
            return;
        }

        if (reminderTimes.length === 0) {
            MediTrack.showToast('Validation Error', 'Please set at least one reminder time', 'error');
            return;
        }

        const medicineData = {
            medicineName, dosage, type, frequency,
            reminderTimes, startDate, endDate, notes
        };

        submitBtn.disabled = true;
        submitBtn.textContent = 'Saving...';

        try {
            if (editId) {
                await MediTrack.api(`/api/medicines/${editId}`, {
                    method: 'PUT',
                    body: medicineData
                });
                MediTrack.showToast('✅ Updated', `${medicineName} updated successfully`, 'success');
            } else {
                await MediTrack.api('/api/medicines', {
                    method: 'POST',
                    body: medicineData
                });
                MediTrack.showToast('✅ Added', `${medicineName} added successfully`, 'success');
            }

            setTimeout(() => {
                window.location.href = '/medicines';
            }, 1000);

        } catch (error) {
            MediTrack.showToast('Error', error.message, 'error');
            submitBtn.disabled = false;
            submitBtn.textContent = editId ? '💾 Save Changes' : '💊 Add Medicine';
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Delete Medicine
    // ══════════════════════════════════════════════════════════════

    async function deleteMedicine(medicineId, medicineName) {
        if (!confirm(`Are you sure you want to delete "${medicineName}"? This action cannot be undone.`)) {
            return;
        }

        try {
            await MediTrack.api(`/api/medicines/${medicineId}`, { method: 'DELETE' });
            MediTrack.showToast('🗑️ Deleted', `${medicineName} removed`, 'success');

            // Remove card from DOM with animation
            const card = document.querySelector(`[data-id="${medicineId}"]`);
            if (card) {
                card.style.transform = 'translateX(100%)';
                card.style.opacity = '0';
                setTimeout(() => card.remove(), 300);
            }

            // Reload if no more medicines
            setTimeout(() => {
                const remaining = document.querySelectorAll('.medicine-card');
                if (remaining.length === 0) loadMedicines();
            }, 400);

        } catch (error) {
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Initialize
    // ══════════════════════════════════════════════════════════════

    function init() {
        if (document.getElementById('medicines-page')) {
            loadMedicines();
        }
        if (document.getElementById('medicine-form')) {
            initMedicineForm();
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // Expose for global onclick handlers
    window.MediTrackMedicines = {
        deleteMedicine,
        selectSuggestion,
        refresh: loadMedicines
    };
})();
