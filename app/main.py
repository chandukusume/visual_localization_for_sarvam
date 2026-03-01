from fastapi import FastAPI
from app.pipeline import process_video

app = FastAPI()

@app.get("/")
def home():
    return {"message": "ReelSync_AI Translation MVP Running"}

@app.post("/translate-video/")
def translate_video():
    video_path = "data/input/sample.mp4"
    output = process_video(video_path, target_lang="hi-IN")
    return {"output_video": output}