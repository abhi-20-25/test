from ultralytics import YOLO
import cv2 as cv
import numpy as np
import requests
import os

# --- Telegram config ---
TELEGRAM_BOT_TOKEN = '7843300957:AAGVv866cPiDPVD0Wrk_wwEEHDSD64Pgaqs'
TELEGRAM_CHAT_ID = '-4835836048'
TELEGRAM_PHOTO_URL = f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto'

def send_telegram_heatmap(image_path, caption=None):
    with open(image_path, 'rb') as photo:
        data = {'chat_id': TELEGRAM_CHAT_ID, 'caption': caption or 'Transparent People Heatmap'}
        files = {'photo': photo}
        try:
            resp = requests.post(TELEGRAM_PHOTO_URL, data=data, files=files)
            resp.raise_for_status()
            print('✅ Heatmap sent to Telegram.')
        except Exception as e:
            print(f'❌ Telegram send error: {e}')

def track_createHeatmap():
    path = "heat.mp4"
    vs = cv.VideoCapture(path)
    model = YOLO("yolov8n.pt")

    ret, frame = vs.read()
    if not ret:
        print("Couldn't read video.")
        return

    # Resize for speed (optional)
    max_dim = 640
    height, width = frame.shape[:2]
    scale = max_dim / max(height, width)
    new_w, new_h = int(width * scale), int(height * scale)

    heatmap_accum = np.zeros((new_h, new_w), dtype=np.float32)
    writer = None
    last_frame = None
    vs.set(cv.CAP_PROP_POS_FRAMES, 0)
    frame_count = 0

    CIRCLE_RADIUS = 14
    BLUR_SIGMA = 51

    while True:
        grabbed, frame = vs.read()
        if not grabbed or frame is None:
            break

        frame = cv.resize(frame, (new_w, new_h))
        last_frame = frame.copy()
        frame_count += 1
        if frame_count % 2 != 0:
            continue

        # Detect people
        results = model(frame, verbose=False)
        boxes = results[0].boxes.xyxy.cpu().numpy() if results[0].boxes.xyxy is not None else []

        for box in boxes:
            x1, y1, x2, y2 = map(int, box[:4])
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            cv.circle(heatmap_accum, (cx, cy), CIRCLE_RADIUS, 1, -1)

        if frame_count % 10 == 0:
            blurred = cv.GaussianBlur(heatmap_accum, (0, 0), sigmaX=BLUR_SIGMA, sigmaY=BLUR_SIGMA)
            norm = blurred / (blurred.max() if blurred.max() > 0 else 1)
            norm = (norm * 255).astype(np.uint8)
            heatmap_color = cv.applyColorMap(norm, cv.COLORMAP_JET)

            # Create a transparent alpha mask based on heat
            # Exponent makes low heat even more transparent, high heat less transparent
            alpha = (norm / 255.0) ** 2.2  # Try 2.0–3.0 for softer/fainter look
            alpha = np.clip(alpha * 0.7, 0, 0.7)  # Max opacity 70%

            # Prepare for 3 channels
            alpha3 = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)
            overlay = (last_frame * (1 - alpha3) + heatmap_color * alpha3).astype(np.uint8)

            if writer is None:
                fourcc = cv.VideoWriter_fourcc(*"mp4v")
                writer = cv.VideoWriter("people_heatmap.mp4", fourcc, 24, (new_w, new_h), True)
            writer.write(overlay)
            cv.imshow('Transparent Heatmap', overlay)
            if cv.waitKey(1) & 0xFF == 27:
                break

    vs.release()
    if writer: writer.release()
    cv.destroyAllWindows()

    # Final output
    if last_frame is not None and heatmap_accum.max() > 0:
        blurred = cv.GaussianBlur(heatmap_accum, (0, 0), sigmaX=BLUR_SIGMA, sigmaY=BLUR_SIGMA)
        norm = blurred / (blurred.max() if blurred.max() > 0 else 1)
        norm = (norm * 255).astype(np.uint8)
        heatmap_color = cv.applyColorMap(norm, cv.COLORMAP_JET)
        alpha = (norm / 255.0) ** 1.8
        alpha = np.clip(alpha * 0.7, 0, 0.7)
        alpha3 = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)
        overlay = (last_frame * (1 - alpha3) + heatmap_color * alpha3).astype(np.uint8)
        heatmap_file = "final_heatmap.jpg"
        cv.imwrite(heatmap_file, overlay)
        print("Saved final_heatmap.jpg")
        send_telegram_heatmap(heatmap_file, caption="Transparent people heatmap")
        os.remove(heatmap_file)

if __name__ == "__main__":
    track_createHeatmap()
