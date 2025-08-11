-- Initialize database for TheftApp
-- This script creates the necessary tables for storing theft events and statistics

-- Create suspicious_events table
CREATE TABLE IF NOT EXISTS suspicious_events (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(50) NOT NULL,
    confidence_score DECIMAL(5,4) NOT NULL,
    recording_path TEXT,
    screenshot_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create daily_counts table
CREATE TABLE IF NOT EXISTS daily_counts (
    id SERIAL PRIMARY KEY,
    date DATE NOT NULL,
    camera_id VARCHAR(50) NOT NULL,
    suspicious_count INTEGER DEFAULT 0,
    total_detections INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(date, camera_id)
);

-- Create telegram_alerts table
CREATE TABLE IF NOT EXISTS telegram_alerts (
    id SERIAL PRIMARY KEY,
    event_id INTEGER REFERENCES suspicious_events(id),
    message_sent TEXT,
    success BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_suspicious_events_camera_id ON suspicious_events(camera_id);
CREATE INDEX IF NOT EXISTS idx_suspicious_events_created_at ON suspicious_events(created_at);
CREATE INDEX IF NOT EXISTS idx_daily_counts_date ON daily_counts(date);
CREATE INDEX IF NOT EXISTS idx_daily_counts_camera_id ON daily_counts(camera_id);

-- Insert initial data if needed
INSERT INTO daily_counts (date, camera_id, suspicious_count, total_detections) 
VALUES (CURRENT_DATE, 'main_camera', 0, 0)
ON CONFLICT (date, camera_id) DO NOTHING; 