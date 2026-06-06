import cv2
import mediapipe as mp
import numpy as np
from moviepy.video.io.VideoFileClip import VideoFileClip

# --- NEW MEDIAPIPE API LOOKUP FOR PYTHON 3.12+ ---
# Instead of mp.solutions.face_detection, we pull directly from the modern backend
from mediapipe.tasks.python import vision
from mediapipe.tasks import python

def smart_reframe_to_vertical(input_video_path, output_video_path, start_time, end_time):
    # Keep your existing subclip code here...
    print(f"[*] Extracting subclip from {start_time}s to {end_time}s...")
    with VideoFileClip(input_video_path) as full_video:
        clip = full_video.subclip(start_time, end_time)
        temp_trimmed_path = "uploads/temp_trimmed.mp4"
        clip.write_videofile(temp_trimmed_path, codec="libx264", audio_codec="aac")

    # Open trimmed video with OpenCV
    cap = cv2.VideoCapture(temp_trimmed_path)
    orig_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    orig_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    target_height = orig_height
    target_width = int(target_height * (9 / 16))
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (target_width, target_height))
    current_center_x = orig_width // 2

    # Fast fallback Face Cascade alternative for seamless frames inside OpenCV 
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break
            
        # Efficient grayscale frame conversion for tracking focus points
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        if len(faces) > 0:
            # Grab the coordinates of the first detected face (x, y, width, height)
            (x, y, w, h) = faces[0]
            face_center_x = x + (w // 2)
            # Smooth framing movement
            current_center_x = int(0.8 * current_center_x + 0.2 * face_center_x)
        
        # Keep crop window localized within boundaries
        left_bound = current_center_x - (target_width // 2)
        right_bound = current_center_x + (target_width // 2)
        
        if left_bound < 0:
            left_bound = 0
            right_bound = target_width
        elif right_bound > orig_width:
            right_bound = orig_width
            left_bound = orig_width - target_width
            
        cropped_frame = frame[0:target_height, left_bound:right_bound]
        out.write(cropped_frame)
        
    cap.release()
    out.release()
    print(f"[+] Professional vertical reframe saved to {output_video_path}")