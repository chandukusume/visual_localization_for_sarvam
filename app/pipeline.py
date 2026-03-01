import os
import json
import time
from .video_service import extract_frames_and_audio, rebuild_video
from .ocr_service import extract_text_with_boxes
from .sarvam_service import translate_text, process_audio_translation
from .utils import inpaint_text, overlay_text_at_boxes

def process_video(video_path, target_lang="hi-IN"):
    # Ensure directories exist
    os.makedirs("data/frames", exist_ok=True)
    os.makedirs("data/output", exist_ok=True)
    
    frames_folder = "data/frames"
    output_video = "data/output/final.mp4"
    json_log_path = "data/output/translations_log.json"
    original_audio_path = "data/output/original_audio.wav"
    translated_audio_path = "data/output/translated_audio.wav"

    print("Step 1: Extracting all frames and original audio...")
    fps = extract_frames_and_audio(video_path, frames_folder, original_audio_path)
    
    print("Step 2: Processing Audio Track...")
    if os.path.exists(original_audio_path):
        process_audio_translation(original_audio_path, translated_audio_path)

    translation_log = {}
    current_boxes = []
    current_translation_data = []

    frames = sorted([f for f in os.listdir(frames_folder) if f.endswith(".jpg")])
    print(f"Step 3: Processing {len(frames)} frames at {fps} FPS...")
    
    for i, frame in enumerate(frames):
        frame_path = os.path.join(frames_folder, frame)

        # KEYFRAME LOGIC: Only run heavy OCR/API calls once per second
        if i % int(fps) == 0: 
            extracted_data = extract_text_with_boxes(frame_path)
            current_boxes = []
            current_translation_data = []

            if extracted_data:
                for item in extracted_data:
                    translated_text = translate_text(item["text"], target_lang)
                    if translated_text:
                        current_boxes.append(item["box"])
                        current_translation_data.append({
                            "extracted_english": item["text"],
                            "translated_text": translated_text,
                            "box": item["box"]
                        })
                    time.sleep(0.5) # Anti-rate-limit delay

            translation_log[frame] = current_translation_data

        # Apply inpainting and text to EVERY frame using the cached keyframe data
        if current_boxes:
            inpaint_text(frame_path, current_boxes)
        if current_translation_data:
            overlay_text_at_boxes(frame_path, current_translation_data)
            
    with open(json_log_path, "w", encoding="utf-8") as json_file:
        json.dump(translation_log, json_file, ensure_ascii=False, indent=4)

    print("Step 4: Rebuilding final video with synchronized audio...")
    rebuild_video(frames_folder, translated_audio_path, output_video, fps=fps)
    print(f"Success! Video saved to {output_video}")
    return output_video