# 🌐 DIY Latest Database Frontend

A modern, responsive web application for viewing and managing screenshots sent to Telegram from all DIY Latest computer vision applications.

## 🎯 Features

### 📊 **Overview Dashboard**
- Real-time statistics for all applications
- Recent activity feed with thumbnails
- Total photo counts and app summaries

### 🔥 **6 Application Tabs**
- **Fire Detection** - View fire detection alerts and screenshots
- **Fall Detection** - Browse person fall detection events
- **QPOS Display Control** - Monitor QPOS display control events
- **Heat Map** - View generated heatmap images
- **Shoplifting Detection** - Review shoplifting detection alerts
- **People Counting** - Check people counting data

### 🔍 **Advanced Search & Filtering**
- Search by caption, detection type, or app name
- Filter by time range (24 hours to all time)
- Filter by camera ID
- Real-time search with debouncing

### 📸 **Photo Management**
- Grid view of all photos with thumbnails
- Click to view full-size images in modal
- Photo details including timestamp, camera, confidence scores
- Pagination for large datasets

### 📱 **Responsive Design**
- Works on desktop, tablet, and mobile devices
- Modern glassmorphism UI design
- Smooth animations and transitions
- Auto-refresh every 30 seconds

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Database system set up and running
- Modern web browser

### Installation

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the frontend:**
   ```bash
   python start_frontend.py
   ```

4. **Open your browser:**
   - Frontend: http://localhost:3000
   - API: http://localhost:5000

## 📁 File Structure

```
frontend/
├── app.py                 # Flask backend API
├── index.html             # Main HTML file
├── styles.css             # CSS styles
├── script.js              # JavaScript functionality
├── requirements.txt       # Python dependencies
├── start_frontend.py      # Startup script
└── README.md              # This file
```

## 🔧 API Endpoints

### Health Check
- `GET /api/health` - Check API status

### Applications
- `GET /api/apps` - Get list of all applications

### Photos
- `GET /api/photos/{app_name}` - Get photos for specific app
- `GET /api/photo/{id}/image` - Get actual image data
- `GET /api/recent` - Get recent photos from all apps

### Statistics
- `GET /api/stats/{app_name}` - Get stats for specific app
- `GET /api/stats/overview` - Get overview statistics

### Search
- `GET /api/search` - Search photos by various criteria

## 🎨 UI Components

### Header
- Application title and description
- Real-time statistics cards
- Last update timestamp

### Navigation Tabs
- 7 tabs (Overview + 6 applications)
- Icons and labels for each app
- Active state indicators

### Filters
- Search input with real-time filtering
- Time range dropdown
- Camera filter dropdown
- Refresh button

### Content Areas
- **Overview Tab**: Statistics and recent activity
- **App Tabs**: Photo grid with pagination
- **Empty States**: Helpful messages when no data

### Modals
- **Photo Modal**: Full-size image viewer with details
- **Error Modal**: Error message display

## 🔄 Data Flow

1. **Frontend loads** → Fetches overview data
2. **Tab switching** → Loads app-specific photos
3. **Search/filtering** → Updates photo list
4. **Photo click** → Opens modal with full details
5. **Auto-refresh** → Updates data every 30 seconds

## 🎯 Usage Examples

### Viewing Fire Detection Photos
1. Click the "Fire Detection" tab
2. Browse photos in the grid view
3. Click any photo to view full details
4. Use filters to narrow down results

### Searching for Specific Events
1. Use the search box to find specific content
2. Filter by time range (e.g., "Last 7 days")
3. Filter by camera if needed
4. Results update in real-time

### Checking Recent Activity
1. Stay on the "Overview" tab
2. View recent photos in the activity feed
3. Check statistics for each application
4. Click on recent items to view details

## 🛠️ Customization

### Adding New Applications
1. Update `app.py` - Add new app to the apps list
2. Update `script.js` - Add app name mapping
3. Update `index.html` - Add new tab button
4. Update `styles.css` - Add any custom styling

### Modifying the UI
- Edit `styles.css` for visual changes
- Modify `index.html` for structure changes
- Update `script.js` for functionality changes

### API Customization
- Modify `app.py` to add new endpoints
- Update database queries as needed
- Add new data processing logic

## 🔒 Security Considerations

- **CORS enabled** for local development
- **Input validation** on search queries
- **Error handling** for all API calls
- **Rate limiting** (can be added if needed)

## 🐛 Troubleshooting

### Common Issues

**Frontend not loading:**
```bash
# Check if servers are running
curl http://localhost:3000
curl http://localhost:5000/api/health
```

**No photos displayed:**
- Check if database has data
- Verify API endpoints are working
- Check browser console for errors

**Images not loading:**
- Verify photo data exists in database
- Check image endpoint responses
- Ensure proper MIME types

**CORS errors:**
- Ensure Flask-CORS is installed
- Check CORS configuration in app.py

### Debug Mode
```bash
# Run Flask in debug mode
export FLASK_ENV=development
python app.py
```

## 📊 Performance

### Optimization Features
- **Lazy loading** of images
- **Debounced search** (500ms delay)
- **Pagination** for large datasets
- **Caching** of API responses
- **Compressed images** from database

### Browser Support
- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## 🔄 Updates

### Auto-refresh
- Data refreshes every 30 seconds
- Manual refresh button available
- Loading indicators during updates

### Real-time Features
- Search updates as you type
- Filters apply immediately
- Modal interactions are instant

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check browser console for errors
4. Verify database connectivity

## 🚀 Deployment

### Production Setup
1. Use a production WSGI server (Gunicorn)
2. Set up proper CORS for your domain
3. Configure environment variables
4. Set up SSL certificates
5. Use a reverse proxy (Nginx)

### Environment Variables
```bash
export FLASK_ENV=production
export DATABASE_URL=your_database_url
export CORS_ORIGINS=your_frontend_domain
```

---

**Note**: This frontend is designed to work with the DIY Latest database system. Make sure the database is properly set up and contains data before using the frontend.
