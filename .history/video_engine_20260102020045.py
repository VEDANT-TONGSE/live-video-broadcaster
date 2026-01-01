import cv2
import numpy as np
from ultralytics import YOLO
import pyvirtualcam
from pyvirtualcam import PixelFormat

model = YOLO("yolov8n-seg.pt")

def start_virtual_camera(cam_index, mode, blur_strength, fps, bg_image_path, stop_flag):
    cap = cv2.VideoCapture(cam_index)
    bg_img = cv2.imread(bg_image_path) if bg_image_path else None

    ret, frame = cap.read()
    h, w, _ = frame.shape

    with pyvirtualcam.Camera(
    width=w,
    height=h,
    fps=fps,
    fmt=PixelFormat.BGR,
    backend="obs"
) as cam:

        while cap.isOpened():
            if stop_flag():
                break

            ret, frame = cap.read()
            if not ret:
                break

            results = model(frame, classes=[0])
            mask = np.zeros(frame.shape[:2], dtype=np.uint8)

            if results[0].masks:
                for seg in results[0].masks.data:
                    seg = seg.cpu().numpy()
                    seg = cv2.resize(seg, (w, h))
                    mask = np.maximum(mask, (seg > 0.5).astype(np.uint8) * 255)

            person = cv2.bitwise_and(frame, frame, mask=mask)
            background_mask = cv2.bitwise_not(mask)

            if mode == "blur":
                blurred = cv2.GaussianBlur(frame, (blur_strength, blur_strength), 0)
                background = cv2.bitwise_and(blurred, blurred, mask=background_mask)
                output = cv2.add(person, background)

            elif mode == "image" and bg_img is not None:
                bg_img = cv2.resize(bg_img, (w, h))
                background = cv2.bitwise_and(bg_img, bg_img, mask=background_mask)
                output = cv2.add(person, background)

            else:
                output = frame

            cam.send(output)
            cam.sleep_until_next_frame()

    cap.release()