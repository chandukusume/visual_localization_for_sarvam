import cv2
import os
# UPDATED: MoviePy v2 syntax
from moviepy import VideoFileClip, ImageSequenceClip, AudioFileClip 

def extract_frames_and_audio(video_path, output_folder, audio_output_path):
    os.makedirs(output_folder, exist_ok=True)
    
    # 1. Extract Audio using MoviePy
    clip = VideoFileClip(video_path)
    original_fps = clip.fps
    if clip.audio:
        # v2 syntax: logger is removed or handled differently, basic write is safe
        clip.audio.write_audiofile(audio_output_path) 
    
    # 2. Extract ALL Frames using OpenCV (Keeps duration exact)
    cap = cv2.VideoCapture(video_path)
    saved = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        # Format with leading zeros so sorting works correctly (frame_0001.jpg)
        frame_path = os.path.join(output_folder, f"frame_{saved:04d}.jpg")
        cv2.imwrite(frame_path, frame)
        saved += 1

    cap.release()
    return original_fps

def rebuild_video(frames_folder, audio_path, output_path, fps):
    images = sorted([
        os.path.join(frames_folder, img)
        for img in os.listdir(frames_folder)
        if img.endswith(".jpg")
    ])

    # Rebuild video track
    clip = ImageSequenceClip(images, fps=fps)
    
    # Attach the processed/translated audio track
    if os.path.exists(audio_path):
        new_audio = AudioFileClip(audio_path)
        # v2 syntax: .with_audio() instead of .set_audio()
        clip = clip.with_audio(new_audio) 

    # Export final video
    clip.write_videofile(output_path, codec="libx264", audio_codec="aac")