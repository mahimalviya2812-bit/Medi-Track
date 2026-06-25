/**
 * MediTrack - Service Worker
 * Handles push notifications and caching for offline support.
 */

const CACHE_NAME = 'meditrack-v1';
const OFFLINE_URL = '/login';

// ── Install: Cache essential assets ───────────────────────────────
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            return cache.addAll([
                '/static/css/style.css',
                '/static/css/components.css',
                '/static/css/auth.css',
                '/static/js/theme.js',
                '/static/js/app.js'
            ]);
        })
    );
    self.skipWaiting();
});

// ── Activate: Clean old caches ────────────────────────────────────
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter(name => name !== CACHE_NAME)
                    .map(name => caches.delete(name))
            );
        })
    );
    self.clients.claim();
});

// ── Fetch: Network first, cache fallback ──────────────────────────
self.addEventListener('fetch', (event) => {
    // Skip non-GET requests
    if (event.request.method !== 'GET') return;

    // Skip API requests
    if (event.request.url.includes('/api/')) return;

    event.respondWith(
        fetch(event.request)
            .then((response) => {
                // Cache successful responses
                if (response.ok) {
                    const responseClone = response.clone();
                    caches.open(CACHE_NAME).then(cache => {
                        cache.put(event.request, responseClone);
                    });
                }
                return response;
            })
            .catch(() => {
                // Serve from cache if offline
                return caches.match(event.request).then(cachedResponse => {
                    return cachedResponse || caches.match(OFFLINE_URL);
                });
            })
    );
});

// ── Push Notification Handler ─────────────────────────────────────
self.addEventListener('push', (event) => {
    let data = { title: '💊 MediTrack', body: 'Time for your medicine!' };

    if (event.data) {
        try {
            data = event.data.json();
        } catch (e) {
            data.body = event.data.text();
        }
    }

    const options = {
        body: data.body,
        icon: '/static/images/icon-192.png',
        badge: '/static/images/icon-72.png',
        vibrate: [200, 100, 200],
        tag: data.tag || 'meditrack-notification',
        requireInteraction: true,
        actions: [
            { action: 'take', title: '✓ Take' },
            { action: 'snooze', title: '🔔 Snooze' },
            { action: 'skip', title: '✕ Skip' }
        ]
    };

    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

// ── Notification Click Handler ────────────────────────────────────
self.addEventListener('notificationclick', (event) => {
    event.notification.close();

    const action = event.action;

    if (action === 'take' || action === 'snooze' || action === 'skip') {
        // Open the app and handle the action
        event.waitUntil(
            clients.matchAll({ type: 'window' }).then(clientList => {
                // Focus existing window or open new one
                for (const client of clientList) {
                    if (client.url.includes('/dashboard') && 'focus' in client) {
                        return client.focus();
                    }
                }
                return clients.openWindow('/dashboard');
            })
        );
    } else {
        // Default: open dashboard
        event.waitUntil(clients.openWindow('/dashboard'));
    }
});
