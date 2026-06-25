/**
 * MediTrack - Extras Module
 * Water intake tracker, emergency contacts, and health tips.
 */

(function () {
    'use strict';

    // ══════════════════════════════════════════════════════════════
    // Water Intake Tracker
    // ══════════════════════════════════════════════════════════════

    async function loadWaterIntake() {
        const container = document.getElementById('water-tracker');
        if (!container) return;

        try {
            const data = await MediTrack.api('/api/water');
            renderWaterTracker(data.water);
        } catch (error) {
            renderWaterTracker({ glasses: 0, goal: 8 });
        }
    }

    function renderWaterTracker(water) {
        const container = document.getElementById('water-tracker');
        if (!container) return;

        const glasses = water.glasses || 0;
        const goal = water.goal || 8;
        const percentage = Math.round((glasses / goal) * 100);

        let glassesHtml = '';
        for (let i = 1; i <= goal; i++) {
            glassesHtml += `
                <div class="water-glass ${i <= glasses ? 'filled' : ''}"
                     onclick="MediTrackExtras.toggleWaterGlass(${i})"
                     title="Glass ${i}">
                    <span style="position: relative; z-index: 1; font-size: 1.1rem;">
                        ${i <= glasses ? '💧' : ''}
                    </span>
                </div>
            `;
        }

        container.innerHTML = `
            <div class="water-tracker">
                <div class="water-count">${glasses} / ${goal}</div>
                <div class="water-goal">glasses today (${percentage}%)</div>
                <div class="water-glasses">${glassesHtml}</div>
                <div style="display: flex; gap: 8px; justify-content: center;">
                    <button class="btn btn-secondary btn-sm" onclick="MediTrackExtras.updateWater('remove')">
                        ➖ Remove
                    </button>
                    <button class="btn btn-primary btn-sm" onclick="MediTrackExtras.updateWater('add')">
                        ➕ Add Glass
                    </button>
                </div>
            </div>
        `;
    }

    async function toggleWaterGlass(glassNumber) {
        try {
            await MediTrack.api('/api/water', {
                method: 'POST',
                body: { glasses: glassNumber }
            });
            await loadWaterIntake();
        } catch (error) {
            MediTrack.showToast('Error', 'Failed to update water intake', 'error');
        }
    }

    async function updateWater(action) {
        try {
            const data = await MediTrack.api('/api/water', {
                method: 'POST',
                body: { action }
            });
            renderWaterTracker(data.water);

            if (action === 'add') {
                MediTrack.showToast('💧 Water Added', 'Great job staying hydrated!', 'success', 2000);
            }
        } catch (error) {
            MediTrack.showToast('Error', 'Failed to update water intake', 'error');
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Emergency Contacts
    // ══════════════════════════════════════════════════════════════

    let contacts = [];

    async function loadEmergencyContacts() {
        const container = document.getElementById('emergency-contacts');
        if (!container) return;

        try {
            const data = await MediTrack.api('/api/emergency-contacts');
            contacts = data.contacts || [];
            renderContacts();
        } catch (error) {
            contacts = [];
            renderContacts();
        }
    }

    function renderContacts() {
        const container = document.getElementById('emergency-contacts');
        if (!container) return;

        let html = '';

        if (contacts.length === 0) {
            html = `
                <p class="text-muted" style="text-align: center; padding: 16px 0;">
                    No emergency contacts added yet.
                </p>
            `;
        } else {
            contacts.forEach((contact, index) => {
                html += `
                    <div class="medicine-card" style="cursor: default;">
                        <div class="card-icon gradient" style="width: 42px; height: 42px; border-radius: 50%; font-size: 1rem;">
                            👤
                        </div>
                        <div class="medicine-details">
                            <div class="medicine-name">${contact.name}</div>
                            <div class="medicine-meta">📞 ${contact.phone} • ${contact.relation}</div>
                        </div>
                        <button class="btn btn-ghost btn-sm" onclick="MediTrackExtras.removeContact(${index})">🗑️</button>
                    </div>
                `;
            });
        }

        html += `
            <button class="btn btn-secondary btn-sm mt-md" onclick="MediTrackExtras.showAddContactModal()">
                ➕ Add Contact
            </button>
        `;

        container.innerHTML = html;
    }

    function showAddContactModal() {
        const overlay = document.getElementById('contact-modal-overlay');
        if (!overlay) return;

        overlay.innerHTML = `
            <div class="modal">
                <div class="modal-header">
                    <h3 class="modal-title">Add Emergency Contact</h3>
                    <button class="modal-close" onclick="document.getElementById('contact-modal-overlay').classList.remove('active')">✕</button>
                </div>
                <div class="form-group">
                    <label class="form-label" for="contact-name">Name</label>
                    <input type="text" id="contact-name" class="form-input" placeholder="Contact name" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="contact-phone">Phone Number</label>
                    <input type="tel" id="contact-phone" class="form-input" placeholder="+91 98765 43210" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="contact-relation">Relation</label>
                    <select id="contact-relation" class="form-select">
                        <option value="Family">Family</option>
                        <option value="Doctor">Doctor</option>
                        <option value="Friend">Friend</option>
                        <option value="Caretaker">Caretaker</option>
                        <option value="Other">Other</option>
                    </select>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-ghost" onclick="document.getElementById('contact-modal-overlay').classList.remove('active')">Cancel</button>
                    <button class="btn btn-primary" onclick="MediTrackExtras.addContact()">Add Contact</button>
                </div>
            </div>
        `;

        overlay.classList.add('active');
    }

    async function addContact() {
        const name = document.getElementById('contact-name')?.value.trim();
        const phone = document.getElementById('contact-phone')?.value.trim();
        const relation = document.getElementById('contact-relation')?.value;

        if (!name || !phone) {
            MediTrack.showToast('Error', 'Name and phone are required', 'error');
            return;
        }

        contacts.push({ name, phone, relation });

        try {
            await MediTrack.api('/api/emergency-contacts', {
                method: 'POST',
                body: { contacts }
            });

            document.getElementById('contact-modal-overlay')?.classList.remove('active');
            MediTrack.showToast('✅ Contact Added', `${name} added to emergency contacts`, 'success');
            renderContacts();
        } catch (error) {
            contacts.pop(); // Rollback
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    async function removeContact(index) {
        if (!confirm('Remove this emergency contact?')) return;

        const removed = contacts.splice(index, 1)[0];

        try {
            await MediTrack.api('/api/emergency-contacts', {
                method: 'POST',
                body: { contacts }
            });

            MediTrack.showToast('🗑️ Removed', `${removed.name} removed`, 'success');
            renderContacts();
        } catch (error) {
            contacts.splice(index, 0, removed); // Rollback
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Health Tips
    // ══════════════════════════════════════════════════════════════

    async function loadHealthTips() {
        const container = document.getElementById('health-tips-list');
        if (!container) return;

        try {
            const data = await MediTrack.api('/api/health-tips');
            const tips = data.tips || [];

            container.innerHTML = tips.map(tip => `
                <div class="health-tip-card" style="margin-bottom: 12px;">
                    <div class="tip-label">💡 Health Tip</div>
                    <div class="tip-text">${tip}</div>
                </div>
            `).join('');
        } catch (error) {
            container.innerHTML = '<p class="text-muted">Failed to load health tips.</p>';
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Profile Page
    // ══════════════════════════════════════════════════════════════

    async function loadProfile() {
        const container = document.getElementById('profile-info');
        if (!container) return;

        try {
            const data = await MediTrack.api('/api/auth/profile');
            const profile = data.profile;

            document.getElementById('profile-name-input').value = profile.name || '';
            document.getElementById('profile-email-display').textContent = profile.email || '';
        } catch (error) {
            console.error('Failed to load profile:', error);
        }
    }

    async function updateProfile(e) {
        if (e) e.preventDefault();

        const name = document.getElementById('profile-name-input')?.value.trim();

        if (!name) {
            MediTrack.showToast('Error', 'Name is required', 'error');
            return;
        }

        try {
            await MediTrack.api('/api/auth/profile', {
                method: 'PUT',
                body: { name }
            });
            MediTrack.showToast('✅ Updated', 'Profile updated successfully', 'success');
        } catch (error) {
            MediTrack.showToast('Error', error.message, 'error');
        }
    }

    // ══════════════════════════════════════════════════════════════
    // Initialize
    // ══════════════════════════════════════════════════════════════

    function init() {
        if (document.getElementById('extras-page')) {
            loadWaterIntake();
            loadEmergencyContacts();
            loadHealthTips();
        }

        if (document.getElementById('profile-page')) {
            loadProfile();
            loadEmergencyContacts();

            const profileForm = document.getElementById('profile-form');
            if (profileForm) {
                profileForm.addEventListener('submit', updateProfile);
            }
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.MediTrackExtras = {
        toggleWaterGlass,
        updateWater,
        showAddContactModal,
        addContact,
        removeContact
    };
})();
