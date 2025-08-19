#!/usr/bin/env python3
"""
Flask Backend API for DIY Latest Database Frontend
Serves images and data from the common database with WebSocket support
"""

import os
import sys
import json
import base64
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, send_file, render_template_string, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import io

# Add parent directory to path for database import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common_database import get_db_instance

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)  # Enable CORS for frontend
socketio = SocketIO(app, cors_allowed_origins="*")  # Enable WebSocket

# Initialize database
db = None

def get_db():
    """Get database instance"""
    global db
    if db is None:
        db = get_db_instance()
    return db

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': 'connected' if get_db() else 'disconnected'
    })

@app.route('/api/apps', methods=['GET'])
def get_apps():
    """Get list of all applications"""
    apps = [
        {
            'id': 'fire_detection',
            'name': 'Fire Detection',
            'icon': '🔥',
            'description': 'Fire detection alerts and screenshots'
        },
        {
            'id': 'fall_detection',
            'name': 'Fall Detection',
            'icon': '🚨',
            'description': 'Person fall detection alerts'
        },
        {
            'id': 'qpos_detection',
            'name': 'QPOS Display Control',
            'icon': '💳',
            'description': 'QPOS display control events'
        },
        {
            'id': 'heatmap',
            'name': 'Heat Map',
            'icon': '🗺️',
            'description': 'People heatmap generation'
        },
        {
            'id': 'shoplifting_detection',
            'name': 'Shoplifting Detection',
            'icon': '🛒',
            'description': 'Shoplifting detection alerts'
        },
        {
            'id': 'people_counting',
            'name': 'People Counting',
            'icon': '👥',
            'description': 'People counting data'
        }
    ]
    return jsonify(apps)

@app.route('/api/photos/<app_name>', methods=['GET'])
def get_photos_by_app(app_name):
    """Get photos for a specific application"""
    try:
        # Get query parameters
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        days = request.args.get('days', 30, type=int)
        
        # Get photos from database with proper pagination
        photos = get_db().get_telegram_photos(app_name, limit, offset, days)
        
        # Convert photos to frontend format
        result = []
        for photo in photos:
            photo_data = {
                'id': photo['id'],
                'app_name': photo['app_name'],
                'camera_id': photo['camera_id'],
                'caption': photo['caption'],
                'sent_at': photo['sent_at'].isoformat() if hasattr(photo['sent_at'], 'isoformat') else str(photo['sent_at']),
                'detection_type': photo['detection_type'],
                'confidence_score': float(photo['confidence_score']) if photo['confidence_score'] else None,
                'telegram_message_id': photo['telegram_message_id'],
                'chat_id': photo['chat_id'],
                'has_image': photo['photo_data'] is not None,
                'image_size': len(photo['photo_data']) if photo['photo_data'] else 0
            }
            
            # Remove binary data to prevent JSON serialization issues
            if 'photo_data' in photo:
                del photo['photo_data']
            
            # Parse metadata if available
            if photo.get('metadata'):
                try:
                    if isinstance(photo['metadata'], str):
                        photo_data['metadata'] = json.loads(photo['metadata'])
                    else:
                        photo_data['metadata'] = photo['metadata']
                except:
                    photo_data['metadata'] = {}
            else:
                photo_data['metadata'] = {}
            
            result.append(photo_data)
        
        return jsonify({
            'photos': result,
            'total': len(result),
            'app_name': app_name,
            'limit': limit,
            'offset': offset
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'app_name': app_name
        }), 500

@app.route('/api/photo/<int:photo_id>/image', methods=['GET'])
def get_photo_image(photo_id):
    """Get the actual image data for a photo"""
    try:
        # Get specific photo from database
        cursor = get_db().connection.cursor()
        
        if get_db().db_type == "postgresql":
            cursor.execute("""
                SELECT photo_data FROM telegram_photos 
                WHERE id = %s AND photo_data IS NOT NULL
            """, (photo_id,))
        else:
            cursor.execute("""
                SELECT photo_data FROM telegram_photos 
                WHERE id = ? AND photo_data IS NOT NULL
            """, (photo_id,))
        
        result = cursor.fetchone()
        
        if not result or not result[0]:
            return jsonify({'error': 'Photo not found or no image data'}), 404
        
        # Return image data
        return send_file(
            io.BytesIO(result[0]),
            mimetype='image/jpeg',
            as_attachment=False,
            download_name=f'photo_{photo_id}.jpg'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/<app_name>', methods=['GET'])
def get_app_stats(app_name):
    """Get statistics for a specific application"""
    try:
        days = request.args.get('days', 7, type=int)
        stats = get_db().get_app_statistics(app_name, days)
        
        # Get recent photos count
        photos = get_db().get_telegram_photos(app_name, 1000)
        recent_photos = [p for p in photos if p['sent_at'] > datetime.now() - timedelta(days=days)]
        
        stats.update({
            'recent_photos_count': len(recent_photos),
            'analysis_period_days': days
        })
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/overview', methods=['GET'])
def get_overview_stats():
    """Get overview statistics for all applications"""
    try:
        apps = ['fire_detection', 'fall_detection', 'qpos_detection', 
                'heatmap', 'shoplifting_detection', 'people_counting']
        
        # Get overview stats in a single optimized query
        overview = get_db().get_overview_statistics(apps, 30)
        
        return jsonify(overview)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recent', methods=['GET'])
def get_recent_photos():
    """Get recent photos across all applications"""
    try:
        limit = request.args.get('limit', 10, type=int)
        days = request.args.get('days', 7, type=int)
        
        # Get recent photos from all apps
        all_photos = []
        apps = ['fire_detection', 'fall_detection', 'qpos_detection', 
                'heatmap', 'shoplifting_detection', 'people_counting']
        
        for app in apps:
            photos = get_db().get_telegram_photos(app, limit, 0, days)
            # Remove binary data before JSON serialization
            for photo in photos:
                if 'photo_data' in photo:
                    photo['has_image'] = photo['photo_data'] is not None
                    del photo['photo_data']  # Remove binary data
            all_photos.extend(photos)
        
        # Sort by sent_at and take the most recent
        all_photos.sort(key=lambda x: x['sent_at'], reverse=True)
        recent_photos = all_photos[:limit]
        
        return jsonify({
            'photos': recent_photos,
            'total': len(recent_photos)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/qpos/events', methods=['GET'])
def get_qpos_events():
    """Get QPOS events for the frontend"""
    try:
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        days = request.args.get('days', 30, type=int)
        
        # Get QPOS events from database
        cursor = get_db().connection.cursor()
        
        if get_db().db_type == "postgresql":
            cursor.execute("""
                SELECT qe.*, tp.caption, tp.telegram_message_id, tp.sent_at, tp.photo_data
                FROM qpos_events qe
                LEFT JOIN telegram_photos tp ON qe.photo_id = tp.id
                WHERE qe.event_time >= NOW() - INTERVAL '%s days'
                ORDER BY qe.event_time DESC
                LIMIT %s OFFSET %s
            """, (days, limit, offset))
        else:
            cursor.execute("""
                SELECT qe.*, tp.caption, tp.telegram_message_id, tp.sent_at, tp.photo_data
                FROM qpos_events qe
                LEFT JOIN telegram_photos tp ON qe.photo_id = tp.id
                WHERE qe.event_time >= datetime('now', '-{} days')
                ORDER BY qe.event_time DESC
                LIMIT ? OFFSET ?
            """.format(days), (limit, offset))
        
        columns = [desc[0] for desc in cursor.description]
        events = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        # Convert to frontend format
        result = []
        for event in events:
            event_data = {
                'id': event['id'],
                'camera_id': event['camera_id'],
                'event_type': event['event_type'],
                'event_time': event['event_time'].isoformat() if hasattr(event['event_time'], 'isoformat') else str(event['event_time']),
                'status': 'ON' if event['event_type'] == 'display_on' else 'OFF',
                'has_image': event['photo_data'] is not None,
                'photo_id': event['photo_id'],
                'caption': event['caption'],
                'telegram_message_id': event['telegram_message_id']
            }
            
            # Parse metadata for off duration
            if event.get('metadata'):
                try:
                    if isinstance(event['metadata'], str):
                        metadata = json.loads(event['metadata'])
                    else:
                        metadata = event['metadata']
                    
                    if event['event_type'] == 'display_on' and 'off_duration' in metadata:
                        event_data['off_duration'] = metadata['off_duration']
                except:
                    pass
            
            result.append(event_data)
        
        return jsonify({
            'events': result,
            'total': len(result),
            'limit': limit,
            'offset': offset
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_photos():
    """Search photos across all applications"""
    try:
        query = request.args.get('q', '')
        app_name = request.args.get('app', '')
        camera_id = request.args.get('camera', '')
        days = request.args.get('days', 30, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        # Search photos
        photos = get_db().search_telegram_photos(query, app_name, camera_id, days, limit)
        
        return jsonify({
            'photos': photos,
            'total': len(photos),
            'query': query,
            'app_name': app_name,
            'camera_id': camera_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    """Serve the main HTML page"""
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "Frontend HTML file not found. Please check if index.html exists.", 404

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, etc.)"""
    try:
        return send_from_directory('.', filename)
    except FileNotFoundError:
        return f"File {filename} not found", 404

# WebSocket events for real-time updates
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f"Client connected: {request.sid}")
    emit('status', {'message': 'Connected to DIY Latest Database'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"Client disconnected: {request.sid}")

@socketio.on('subscribe')
def handle_subscribe(data):
    """Handle subscription to app updates"""
    app_name = data.get('app_name', 'all')
    print(f"Client {request.sid} subscribed to {app_name}")
    emit('subscribed', {'app_name': app_name})

@socketio.on('request_update')
def handle_request_update(data):
    """Handle update request from client"""
    app_name = data.get('app_name', 'overview')
    
    try:
        if app_name == 'overview':
            # Send overview stats
            apps = ['fire_detection', 'fall_detection', 'qpos_detection', 
                    'heatmap', 'shoplifting_detection', 'people_counting']
            overview = get_db().get_overview_statistics(apps, 7)
            emit('overview_update', overview)
        else:
            # Send app-specific photos
            photos = get_db().get_telegram_photos(app_name, 20, 0, 1)  # Last 24 hours
            emit('photos_update', {
                'app_name': app_name,
                'photos': photos[:20]  # Limit to 20 most recent
            })
    except Exception as e:
        emit('error', {'message': str(e)})

def broadcast_new_detection(app_name, detection_data):
    """Broadcast new detection to all connected clients"""
    socketio.emit('new_detection', {
        'app_name': app_name,
        'detection': detection_data,
        'timestamp': datetime.now().isoformat()
    })

def broadcast_new_photo(app_name, photo_data):
    """Broadcast new photo to all connected clients"""
    socketio.emit('new_photo', {
        'app_name': app_name,
        'photo': photo_data
    })

def broadcast_stats_update():
    """Broadcast stats update to all connected clients"""
    try:
        apps = ['fire_detection', 'fall_detection', 'qpos_detection', 
                'heatmap', 'shoplifting_detection', 'people_counting']
        overview = get_db().get_overview_statistics(apps, 7)
        socketio.emit('stats_update', overview)
    except Exception as e:
        print(f"Error broadcasting stats update: {e}")

# API endpoint for notifications (called by unified notification service)
@app.route('/api/notify', methods=['POST'])
def receive_notification():
    """Receive notification from unified notification service"""
    try:
        data = request.json
        app_name = data.get('app_name')
        detection_type = data.get('detection_type')
        
        # Broadcast to all connected clients
        broadcast_new_detection(app_name, data)
        
        # Also update stats
        broadcast_stats_update()
        
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting DIY Latest Database Frontend API...")
    print("📊 WebSocket support enabled for real-time updates")
    print("🌐 Frontend available at: http://localhost:5000")
    print("🔌 WebSocket endpoint: ws://localhost:5000")
    
    # Run with WebSocket support
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
