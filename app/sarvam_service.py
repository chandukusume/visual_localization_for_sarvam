import os
import time
import base64
import requests
from sarvamai import SarvamAI
from dotenv import load_dotenv

load_dotenv()

client = SarvamAI(api_subscription_key=os.getenv("SARVAM_API_KEY"))

def translate_text(text, target_lang="hi-IN", max_retries=3):
    if not text.strip():
        return ""

    system_prompt = """You are a specialized technical translator for short-form tech videos.
    Your task is to translate the English input into mixed-script Hindi.
    Rules:
    1. Translate the core conversational parts and grammar into Hindi (Devanagari script).
    2. STRICTLY preserve proper nouns, software names, UI elements, and technical terms in English script exactly as they are. DO NOT write them in Devanagari.
    3. Use casual, everyday Hindi grammar for the connecting words.
    4. Output ONLY the translated string. Do not add quotes, explanations, or conversational filler."""

    for attempt in range(max_retries):
        try:
            # REMOVED: model="sarvam-1"
            response = client.chat.completions(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Translate this: '{text}'"}
                ],
                temperature=0.1 
            )
            
            hinglish_text = response.choices[0].message.content.strip()
            print(f"SARVAM CODEMIX: '{text}' -> '{hinglish_text}'")
            return hinglish_text
            
        except Exception as e:
            print(f"API Error (Attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** (attempt + 1))
            else:
                return text

def process_audio_translation(input_audio_path, output_audio_path):
    """Pipeline to convert English audio to Hindi TTS using Sarvam stack"""
    print("Converting Audio via Sarvam...")
    
    # MVP Hardcoded transcript (Later replace with Sarvam Saaras STT extraction)
    transcript = "Welcome to the video. We are learning how to build apps."
    
    # 1. Translate the spoken text
    translated_transcript = translate_text(transcript)
    
    # 2. Generate New Audio (Bulbul TTS)
    tts_url = "https://api.sarvam.ai/text-to-speech"
    headers = {
        "api-subscription-key": os.getenv("SARVAM_API_KEY"),
        "Content-Type": "application/json"
    }
    payload = {
        "inputs": [translated_transcript],
        "target_language_code": "hi-IN",
        "speaker": "anushka", # Sarvam's Hindi female voice
        "pitch": 0,
        "pace": 1.0,
        "loudness": 1.5,
        "speech_sample_rate": 8000,
        "enable_preprocessing": True,
        "model": "bulbul:v1"
    }
    
    response = requests.post(tts_url, json=payload, headers=headers)
    
    if response.status_code == 200:
        audio_base64 = response.json()['audios'][0]
        with open(output_audio_path, "wb") as fh:
            fh.write(base64.b64decode(audio_base64))
        print("Audio translation complete.")
    else:
        print(f"TTS Error: {response.text}")