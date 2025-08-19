// DIY Latest Database Viewer Frontend with Real-time Updates
class DatabaseViewer {
    constructor() {
        this.currentApp = 'overview';
        this.currentPage = 1;
        this.itemsPerPage = 12;
        this.apiBaseUrl = 'http://localhost:5000/api';
        this.socketUrl = 'http://localhost:5000';
        this.photos = [];
        this.filters = {
            days: 7,
            camera: '',
            search: ''
        };
        
        // Performance optimizations
        this.cache = new Map();
        this.loadingStates = new Map();
        this.debounceTimers = new Map();
        
        // WebSocket connection
        this.socket = null;
        this.isConnected = false;
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.initWebSocket();
        this.loadOverview();
        this.updateLastUpdate();
    }
    
    bindEvents() {
        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchTab(e.target.closest('.tab-btn').dataset.app);
            });
        });
        
        // Search and filters
        document.getElementById('search-input').addEventListener('input', (e) => {
            this.filters.search = e.target.value;
            this.debounce(() => this.loadPhotos(), 500);
        });
        
        document.getElementById('days-filter').addEventListener('change', (e) => {
            this.filters.days = parseInt(e.target.value);
            this.loadPhotos();
        });
        
        document.getElementById('camera-filter').addEventListener('change', (e) => {
            this.filters.camera = e.target.value;
            this.loadPhotos();
        });
        
        // Refresh button
        document.getElementById('refresh-btn').addEventListener('click', () => {
            this.refresh();
        });
        
        // Pagination
        document.getElementById('prev-page').addEventListener('click', () => {
            if (this.currentPage > 1) {
                this.currentPage--;
                this.loadPhotos();
            }
        });
        
        document.getElementById('next-page').addEventListener('click', () => {
            const totalPages = Math.ceil(this.photos.length / this.itemsPerPage);
            if (this.currentPage < totalPages) {
                this.currentPage++;
                this.loadPhotos();
            }
        });
        
        // Modal close events
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                this.closeModal();
            }
        });
        
        // Keyboard events
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeModal();
            }
        });
    }
    
    initWebSocket() {
        // Initialize WebSocket connection for real-time updates
        try {
            // Load Socket.IO client library
            if (typeof io === 'undefined') {
                const script = document.createElement('script');
                script.src = 'https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.7.2/socket.io.js';
                script.onload = () => this.connectWebSocket();
                document.head.appendChild(script);
            } else {
                this.connectWebSocket();
            }
        } catch (error) {
            console.warn('WebSocket initialization failed:', error);
            // Fallback to polling if WebSocket fails
            this.startPolling();
        }
    }
    
    connectWebSocket() {
        // Connect to WebSocket server
        try {
            this.socket = io(this.socketUrl);
            
            this.socket.on('connect', () => {
                this.isConnected = true;
                this.updateConnectionStatus(true);
                console.log('✅ WebSocket connected');
                
                // Subscribe to current app updates
                this.socket.emit('subscribe', { app_name: this.currentApp });
            });
            
            this.socket.on('disconnect', () => {
                this.isConnected = false;
                this.updateConnectionStatus(false);
                console.log('❌ WebSocket disconnected');
                // Fallback to polling
                this.startPolling();
            });
            
            this.socket.on('new_photo', (data) => {
                this.handleNewPhoto(data);
            });
            
            this.socket.on('photos_update', (data) => {
                this.handlePhotosUpdate(data);
            });
            
            this.socket.on('stats_update', (data) => {
                this.handleStatsUpdate(data);
            });
            
            this.socket.on('overview_update', (data) => {
                this.handleOverviewUpdate(data);
            });
            
            this.socket.on('error', (data) => {
                this.showError('WebSocket error: ' + data.message);
            });
            
        } catch (error) {
            console.warn('WebSocket connection failed:', error);
            // Fallback to polling
            this.startPolling();
        }
    }
    
    startPolling() {
        // Fallback polling mechanism
        console.log('🔄 Starting polling fallback');
        this.pollingInterval = setInterval(() => {
            this.refresh();
        }, 10000); // Poll every 10 seconds
    }
    
    updateConnectionStatus(connected) {
        // Update connection status indicator
        const statusEl = document.getElementById('connection-status');
        if (statusEl) {
            statusEl.textContent = connected ? '🟢 Live' : '🔴 Offline';
            statusEl.className = connected ? 'status-connected' : 'status-disconnected';
        }
    }
    
    handleStatsUpdate(data) {
        // Handle stats update from WebSocket
        if (this.currentApp === 'overview') {
            this.updateOverviewStats(data);
        }
    }
    
    handleOverviewUpdate(data) {
        // Handle overview update from WebSocket
        this.updateOverviewStats(data.overviewStats);
        this.updateRecentPhotos(data.recentPhotos);
    }
    
    handlePhotosUpdate(data) {
        // Handle photos update from WebSocket
        if (data.app_name === this.currentApp) {
            this.photos = data.photos;
            this.updatePhotosDisplay();
        }
    }
    
    handleNewPhoto(data) {
        // Handle new photo from WebSocket
        if (data.app_name === this.currentApp || this.currentApp === 'overview') {
            // Add new photo to the beginning of the list
            this.photos.unshift(data.photo);
            
            // Update display
            this.updatePhotosDisplay();
            
            // Show notification
            this.showNotification(`New ${data.app_name} detection!`);
        }
    }
    
    updateOverviewStats(stats) {
        // Update overview statistics
        const totalPhotos = stats.total_photos || 0;
        document.getElementById('total-photos').textContent = totalPhotos;
        
        // Update app stats
        const appStatsContainer = document.getElementById('app-stats');
        if (appStatsContainer) {
            appStatsContainer.innerHTML = '';
            
            Object.entries(stats.app_stats || {}).forEach(([app, data]) => {
                const statCard = document.createElement('div');
                statCard.className = 'app-stat-card';
                statCard.innerHTML = `
                    <div class="app-stat-header">
                        <span class="app-name">${this.getAppDisplayName(app)}</span>
                        <span class="app-count">${data.total_photos || 0}</span>
                    </div>
                    <div class="app-stat-details">
                        <span>Avg Confidence: ${((data.avg_confidence || 0) * 100).toFixed(1)}%</span>
                    </div>
                `;
                appStatsContainer.appendChild(statCard);
            });
        }
    }
    
    updateRecentPhotos(photos) {
        // Update recent photos in overview
        const recentContainer = document.getElementById('recent-photos');
        if (recentContainer) {
            recentContainer.innerHTML = '';
            
            if (photos && photos.length > 0) {
                photos.slice(0, 5).forEach(photo => {
                    const photoItem = document.createElement('div');
                    photoItem.className = 'recent-photo-item';
                    photoItem.innerHTML = `
                        <div class="recent-photo-info">
                            <span class="recent-app">${this.getAppDisplayName(photo.app_name)}</span>
                            <span class="recent-time">${this.formatDate(photo.sent_at)}</span>
                        </div>
                        <div class="recent-caption">${photo.caption || 'No caption'}</div>
                    `;
                    recentContainer.appendChild(photoItem);
                });
            } else {
                recentContainer.innerHTML = '<p class="no-data">No recent photos</p>';
            }
        }
    }
    
    handlePhotosUpdate(data) {
        """Handle photos update from WebSocket"""
        if (data.app_name === this.currentApp) {
            this.photos = data.photos;
            this.updatePhotosDisplay();
        }
    }
    
    handleStatsUpdate(data) {
        """Handle stats update from WebSocket"""
        this.updateStatsDisplay(data);
    }
    
    handleOverviewUpdate(data) {
        """Handle overview update from WebSocket"""
        if (this.currentApp === 'overview') {
            this.updateOverviewDisplay(data);
        }
    }
    
    showNotification(message) {
        """Show notification toast"""
        const notification = document.createElement('div');
        notification.className = 'notification';
        notification.textContent = message;
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
    
    switchTab(appName) {
        // Update active tab
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-app="${appName}"]`).classList.add('active');
        
        // Update content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        
        this.currentApp = appName;
        this.currentPage = 1;
        
        // Subscribe to new app updates via WebSocket
        if (this.socket && this.isConnected) {
            this.socket.emit('subscribe', { app_name: appName });
        }
        
        if (appName === 'overview') {
            document.getElementById('overview-tab').classList.add('active');
            this.loadOverview();
        } else {
            document.getElementById('app-tabs').classList.add('active');
            this.loadPhotos();
        }
    }
    
    async loadOverview() {
        try {
            this.showLoading();
            
            // Check cache first
            const cacheKey = 'overview';
            if (this.cache.has(cacheKey)) {
                const cached = this.cache.get(cacheKey);
                if (Date.now() - cached.timestamp < 30000) { // 30 second cache
                    this.updateOverviewStats(cached.data.overviewStats);
                    this.updateRecentPhotos(cached.data.recentPhotos);
                    this.hideLoading();
                    return;
                }
            }
            
            // Load overview stats and recent photos
            const [overviewStats, recentPhotos] = await Promise.all([
                this.fetchData('/stats/overview'),
                this.fetchData('/recent?limit=10&days=7')
            ]);
            
            // Cache the results
            this.cache.set(cacheKey, {
                data: { overviewStats, recentPhotos: recentPhotos.photos },
                timestamp: Date.now()
            });
            
            this.updateOverviewStats(overviewStats);
            this.updateRecentPhotos(recentPhotos.photos);
            
        } catch (error) {
            console.error('Failed to load overview data:', error);
            this.showError('Failed to load overview data: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }
    
    async loadPhotos() {
        if (this.currentApp === 'overview') return;
        
        try {
            this.showLoading();
            
            // Check cache first
            const cacheKey = `${this.currentApp}_${this.filters.days}_${this.filters.search}_${this.filters.camera}`;
            if (this.cache.has(cacheKey)) {
                const cached = this.cache.get(cacheKey);
                if (Date.now() - cached.timestamp < 15000) { // 15 second cache
                    this.photos = cached.data;
                    this.updatePhotosDisplay();
                    this.updateCameraFilter();
                    this.hideLoading();
                    return;
                }
            }
            
            let response;
            
            // Special handling for QPOS events
            if (this.currentApp === 'qpos_detection') {
                let url = `/qpos/events?limit=100&days=${this.filters.days}`;
                
                // Apply search filter
                if (this.filters.search) {
                    // For QPOS, search in camera_id and event_type
                    response = await this.fetchData(url);
                    this.photos = response.events || [];
                    this.photos = this.photos.filter(event => 
                        (event.camera_id && event.camera_id.toLowerCase().includes(this.filters.search.toLowerCase())) ||
                        (event.event_type && event.event_type.toLowerCase().includes(this.filters.search.toLowerCase())) ||
                        (event.status && event.status.toLowerCase().includes(this.filters.search.toLowerCase()))
                    );
                } else {
                    response = await this.fetchData(url);
                    this.photos = response.events || [];
                }
            } else {
                // Regular photo loading for other apps - use smaller limit for better performance
                let url = `/photos/${this.currentApp}?limit=100&days=${this.filters.days}`;
                
                // Apply search filter
                if (this.filters.search) {
                    url = `/search?app=${this.currentApp}&q=${encodeURIComponent(this.filters.search)}&days=${this.filters.days}`;
                }
                
                response = await this.fetchData(url);
                this.photos = response.photos || [];
            }
            
            // Apply camera filter
            if (this.filters.camera) {
                this.photos = this.photos.filter(photo => 
                    photo.camera_id && photo.camera_id.toLowerCase().includes(this.filters.camera.toLowerCase())
                );
            }
            
            // Cache the results
            this.cache.set(cacheKey, {
                data: this.photos,
                timestamp: Date.now()
            });
            
            this.updatePhotosDisplay();
            this.updateCameraFilter();
            
        } catch (error) {
            this.showError('Failed to load photos: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }
    
    updatePhotosDisplay() {
        const startIndex = (this.currentPage - 1) * this.itemsPerPage;
        const endIndex = startIndex + this.itemsPerPage;
        const pagePhotos = this.photos.slice(startIndex, endIndex);
        
        const grid = document.getElementById('photos-grid');
        const appTitle = document.getElementById('app-title');
        const photoCount = document.getElementById('photo-count');
        
        // Update header
        const appNames = {
            'fire_detection': 'Fire Detection',
            'fall_detection': 'Fall Detection',
            'qpos_detection': 'QPOS Display Control',
            'heatmap': 'Heat Map',
            'shoplifting_detection': 'Shoplifting Detection',
            'people_counting': 'People Counting'
        };
        
        appTitle.textContent = appNames[this.currentApp] || this.currentApp;
        photoCount.textContent = `${this.photos.length} photos`;
        
        // Clear grid
        grid.innerHTML = '';
        
        if (pagePhotos.length === 0) {
            grid.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-images"></i>
                    <h3>No photos found</h3>
                    <p>No photos match your current filters. Try adjusting your search criteria.</p>
                </div>
            `;
            return;
        }
        
        // Add photos to grid
        pagePhotos.forEach(photo => {
            const photoCard = this.createPhotoCard(photo);
            grid.appendChild(photoCard);
        });
        
        // Update pagination
        this.updatePagination();
    }
    
    createPhotoCard(photo) {
        const card = document.createElement('div');
        card.className = 'photo-card';
        card.onclick = () => this.openPhotoModal(photo);
        
        // Special handling for QPOS events
        if (this.currentApp === 'qpos_detection') {
            const imageUrl = photo.has_image ? `${this.apiBaseUrl}/api/photo/${photo.id}/image` : '';
            const statusClass = photo.status === 'ON' ? 'status-on' : 'status-off';
            const statusIcon = photo.status === 'ON' ? '🟢' : '🔴';
            
            card.innerHTML = `
                <div class="photo-image">
                    ${photo.has_image ? 
                        `<img src="${imageUrl}" alt="QPOS Event" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                         <i class="fas fa-image" style="display: none;"></i>` :
                        `<i class="fas fa-desktop"></i>`
                    }
                </div>
                <div class="photo-info">
                    <div class="photo-meta">
                        <span class="photo-camera">${photo.camera_id || 'Unknown Camera'}</span>
                        <span class="photo-time">${this.formatDate(photo.created_at)}</span>
                    </div>
                    <h3>
                        <span class="status-badge ${statusClass}">${statusIcon} ${photo.status || photo.event_type}</span>
                    </h3>
                    <p class="photo-caption">${photo.event_type || 'QPOS Event'}</p>
                    ${photo.off_duration ? `<p class="off-duration">Off for ${photo.off_duration.toFixed(1)}s</p>` : ''}
                    <div class="photo-stats">
                        <span class="photo-stat">
                            <i class="fas fa-image"></i>
                            ${photo.has_image ? 'Has image' : 'No image'}
                        </span>
                    </div>
                </div>
            `;
        } else {
            // Regular photo handling
            const imageUrl = photo.has_image ? `${this.apiBaseUrl}/api/photo/${photo.id}/image` : '';
            
            card.innerHTML = `
                <div class="photo-image">
                    ${photo.has_image ? 
                        `<img src="${imageUrl}" alt="Photo" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                         <i class="fas fa-image" style="display: none;"></i>` :
                        `<i class="fas fa-image"></i>`
                    }
                </div>
                <div class="photo-info">
                    <div class="photo-meta">
                        <span class="photo-camera">${photo.camera_id || 'Unknown Camera'}</span>
                        <span class="photo-time">${this.formatDate(photo.sent_at)}</span>
                    </div>
                    <h3>${photo.caption || 'No caption'}</h3>
                    <p class="photo-caption">${photo.detection_type || 'No type specified'}</p>
                    <div class="photo-stats">
                        ${photo.confidence_score ? 
                            `<span class="photo-stat confidence">
                                <i class="fas fa-percentage"></i>
                                ${(photo.confidence_score * 100).toFixed(1)}%
                            </span>` : ''
                        }
                        <span class="photo-stat">
                            <i class="fas fa-image"></i>
                            ${photo.has_image ? 'Has image' : 'No image'}
                        </span>
                    </div>
                </div>
            `;
        }
        
        return card;
    }
    
    updatePagination() {
        const totalPages = Math.ceil(this.photos.length / this.itemsPerPage);
        const pageInfo = document.getElementById('page-info');
        const prevBtn = document.getElementById('prev-page');
        const nextBtn = document.getElementById('next-page');
        
        pageInfo.textContent = `Page ${this.currentPage} of ${totalPages}`;
        prevBtn.disabled = this.currentPage <= 1;
        nextBtn.disabled = this.currentPage >= totalPages;
    }
    
    updateCameraFilter() {
        const cameraFilter = document.getElementById('camera-filter');
        const cameras = [...new Set(this.photos.map(p => p.camera_id).filter(Boolean))];
        
        // Keep current selection if it still exists
        const currentValue = cameraFilter.value;
        
        // Clear and rebuild options
        cameraFilter.innerHTML = '<option value="">All cameras</option>';
        cameras.forEach(camera => {
            const option = document.createElement('option');
            option.value = camera;
            option.textContent = camera;
            cameraFilter.appendChild(option);
        });
        
        // Restore selection if it still exists
        if (cameras.includes(currentValue)) {
            cameraFilter.value = currentValue;
        }
    }
    
    updateOverviewStats(stats) {
        document.getElementById('total-photos').textContent = stats.total_photos || 0;
        document.getElementById('total-apps').textContent = stats.total_apps || 6;
        
        const appStatsContainer = document.getElementById('app-stats');
        appStatsContainer.innerHTML = '';
        
        Object.entries(stats.apps || {}).forEach(([appName, appStats]) => {
            const statItem = document.createElement('div');
            statItem.className = 'app-stat-item';
            statItem.innerHTML = `
                <span class="app-stat-name">${this.getAppDisplayName(appName)}</span>
                <span class="app-stat-value">${appStats.total_photos || 0} photos</span>
            `;
            appStatsContainer.appendChild(statItem);
        });
    }
    
    updateRecentPhotos(photos) {
        const container = document.getElementById('recent-photos');
        container.innerHTML = '';
        
        if (photos.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-clock"></i>
                    <h3>No recent activity</h3>
                    <p>No photos have been sent recently.</p>
                </div>
            `;
            return;
        }
        
        photos.forEach(photo => {
            const item = document.createElement('div');
            item.className = 'recent-photo-item';
            item.onclick = () => this.openPhotoModal(photo);
            
            const imageUrl = photo.has_image ? `${this.apiBaseUrl}/api/photo/${photo.id}/image` : '';
            
            item.innerHTML = `
                <div class="recent-photo-thumb">
                    ${photo.has_image ? 
                        `<img src="${imageUrl}" alt="Photo" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                         <i class="fas fa-image" style="display: none;"></i>` :
                        `<i class="fas fa-image"></i>`
                    }
                </div>
                <div class="recent-photo-info">
                    <h4>${this.getAppDisplayName(photo.app_name)}</h4>
                    <p>${photo.caption || 'No caption'} • ${this.formatDate(photo.sent_at)}</p>
                </div>
            `;
            
            container.appendChild(item);
        });
    }
    
    openPhotoModal(photo) {
        const modal = document.getElementById('photo-modal');
        const modalImage = document.getElementById('modal-image');
        const modalTitle = document.getElementById('modal-title');
        
        // Set modal content
        modalTitle.textContent = photo.caption || 'Photo Details';
        document.getElementById('modal-app').textContent = this.getAppDisplayName(photo.app_name);
        document.getElementById('modal-camera').textContent = photo.camera_id || 'Unknown Camera';
        document.getElementById('modal-caption').textContent = photo.caption || 'No caption';
        document.getElementById('modal-sent').textContent = this.formatDate(photo.sent_at);
        document.getElementById('modal-type').textContent = photo.detection_type || 'No type specified';
        document.getElementById('modal-confidence').textContent = photo.confidence_score ? 
            `${(photo.confidence_score * 100).toFixed(1)}%` : 'N/A';
        
        // Set image
        if (photo.has_image) {
            modalImage.src = `${this.apiBaseUrl}/api/photo/${photo.id}/image`;
            modalImage.style.display = 'block';
        } else {
            modalImage.style.display = 'none';
        }
        
        // Show modal
        modal.classList.add('active');
    }
    
    closeModal() {
        document.getElementById('photo-modal').classList.remove('active');
        document.getElementById('error-modal').classList.remove('active');
    }
    
    closeErrorModal() {
        document.getElementById('error-modal').classList.remove('active');
    }
    
    showError(message) {
        document.getElementById('error-message').textContent = message;
        document.getElementById('error-modal').classList.add('active');
    }
    
    showLoading() {
        document.getElementById('loading').classList.add('active');
    }
    
    hideLoading() {
        document.getElementById('loading').classList.remove('active');
    }
    
    async fetchData(endpoint) {
        const response = await fetch(`${this.apiBaseUrl}${endpoint}`);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return await response.json();
    }
    
    refresh() {
        if (this.currentApp === 'overview') {
            this.loadOverview();
        } else {
            this.loadPhotos();
        }
        this.updateLastUpdate();
    }
    
    updateLastUpdate() {
        document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
    }
    
    formatDate(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diffMs = now - date;
        const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
        
        if (diffDays === 0) {
            return date.toLocaleTimeString();
        } else if (diffDays === 1) {
            return 'Yesterday';
        } else if (diffDays < 7) {
            return `${diffDays} days ago`;
        } else {
            return date.toLocaleDateString();
        }
    }
    
    getAppDisplayName(appName) {
        const names = {
            'fire_detection': 'Fire Detection',
            'fall_detection': 'Fall Detection',
            'qpos_detection': 'QPOS Display Control',
            'heatmap': 'Heat Map',
            'shoplifting_detection': 'Shoplifting Detection',
            'people_counting': 'People Counting'
        };
        return names[appName] || appName;
    }
    
    debounce(func, wait) {
        clearTimeout(this.debounceTimer);
        this.debounceTimer = setTimeout(func, wait);
    }
}

// Global functions for modal
function closeModal() {
    window.viewer.closeModal();
}

function closeErrorModal() {
    window.viewer.closeErrorModal();
}

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    window.viewer = new DatabaseViewer();
    
    // Auto-refresh every 30 seconds
    setInterval(() => {
        window.viewer.refresh();
    }, 30000);
});
