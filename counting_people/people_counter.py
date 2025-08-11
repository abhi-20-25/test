import cv2
import numpy as np
from ultralytics import YOLO
import time
from datetime import datetime
import threading
import os

YOLO_MODEL_PATH = '25-july-2025.pt'

class PeopleCounter:
    def __init__(self, camera_id, source_url, line_x=505, source_type='rtsp'):
        self.camera_id = camera_id
        self.source_url = source_url
        self.source_type = source_type  # 'rtsp' or 'video'
        self.line_x = line_x
        self.model = None
        self.cap = None
        self.hist = {}  # Track previous center positions
        self.in_count = 0
        self.out_count = 0
        self.last_report_time = time.time()
        self.report_interval = 3600  # 1 hour in seconds
        self.running = False
        self.lock = threading.Lock()
        self.load_model()
    
    def load_model(self):
        try:
            self.model = YOLO(YOLO_MODEL_PATH)
            print(f"Model loaded for {self.camera_id}")
        except Exception as e:
            print(f"Error loading model for {self.camera_id}: {e}")
            raise
    
    def connect_camera(self):
        try:
            if self.source_type == 'video':
                if not os.path.exists(self.source_url):
                    raise Exception(f"Video file not found: {self.source_url}")
            self.cap = cv2.VideoCapture(self.source_url)
            if not self.cap.isOpened():
                raise Exception(f"Could not open {'video file' if self.source_type == 'video' else 'video stream'}")
            print(f"Connected to {self.camera_id} ({self.source_type})")
            return True
        except Exception as e:
            print(f"Error connecting to {self.camera_id}: {e}")
            return False
    
    def reconnect_camera(self):
        if self.cap:
            self.cap.release()
        time.sleep(5)
        return self.connect_camera()
    
    def process_frame(self, frame):
        if self.model is None:
            return
        results = self.model.track(frame, persist=True, classes=[0], verbose=False)
        if results[0].boxes.id is not None:
            ids = results[0].boxes.id.cpu().numpy().astype(int)
            boxes = results[0].boxes.xyxy.cpu().numpy().astype(int)
            for box, track_id in zip(boxes, ids):
                x1, y1, x2, y2 = box
                cx = (x1 + x2) // 2
                if track_id in self.hist:
                    prev_cx, _ = self.hist[track_id]
                    if prev_cx < self.line_x <= cx:
                        with self.lock:
                            self.in_count += 1
                        print(f"{self.camera_id}: Person IN. Count: [IN: {self.in_count}, OUT: {self.out_count}]")
                    elif prev_cx > self.line_x and cx <= self.line_x:
                        with self.lock:
                            self.out_count += 1
                        print(f"{self.camera_id}: Person OUT. Count: [IN: {self.in_count}, OUT: {self.out_count}]")
                self.hist[track_id] = (cx, y2)
    
    def get_counts(self):
        with self.lock:
            return self.in_count, self.out_count
    
    def reset_counts(self):
        with self.lock:
            self.in_count = 0
            self.out_count = 0
            self.hist.clear()
    
    def should_report(self):
        current_time = time.time()
        if current_time - self.last_report_time >= self.report_interval:
            self.last_report_time = current_time
            return True
        return False
    
    def run(self, db_manager, telegram_reporter):
        self.running = True
        print(f"Starting people counter for {self.camera_id}")
        if not self.connect_camera():
            print(f"Failed to connect to {self.camera_id}")
            return
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    if self.source_type == 'video':
                        print(f"Video ended for {self.camera_id}. Looping...")
                        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        continue
                    else:
                        print(f"Stream ended for {self.camera_id}. Reconnecting...")
                        if not self.reconnect_camera():
                            break
                        continue
                self.process_frame(frame)
                if self.should_report():
                    in_count, out_count = self.get_counts()
                    db_manager.store_hourly_counts(self.camera_id, in_count, out_count)
                    telegram_reporter.send_hourly_report(self.camera_id, in_count, out_count)
                    self.reset_counts()
                time.sleep(0.01)
        except KeyboardInterrupt:
            print(f"Interrupted for {self.camera_id}")
        except Exception as e:
            print(f"Error in processing loop for {self.camera_id}: {e}")
        finally:
            self.stop()
    
    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
        print(f"Stopped people counter for {self.camera_id}") 