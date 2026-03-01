import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def inpaint_text(image_path, boxes):
    """Erases text using OpenCV inpainting."""
    img = cv2.imread(image_path)
    mask = np.zeros(img.shape[:2], dtype=np.uint8)
    
    for (x, y, w, h) in boxes:
        cv2.rectangle(mask, (x, y), (x + w, y + h), 255, -1)
        
    # UPDATED: Stronger dilation (3 iterations, 7x7 kernel) to cover anti-aliased text edges
    kernel = np.ones((7, 7), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=3)
    
    # UPDATED: Using INPAINT_TELEA and a larger radius for smoother background blending
    inpainted_img = cv2.inpaint(img, mask, inpaintRadius=10, flags=cv2.INPAINT_TELEA)
    cv2.imwrite(image_path, inpainted_img)

def overlay_text_at_boxes(image_path, translation_data, font_path="data/NotoSansDevanagari-Regular.ttf"):
    """Draws translated text exactly where the English text used to be."""
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype(font_path, 35) 
    except IOError:
        print("WARNING: Hindi font not found! Using default.")
        font = ImageFont.load_default()
        
    for item in translation_data:
        x, y, w, h = item['box']
        text = item['translated_text']
        
        draw.text((x, y), text, font=font, fill="black")
        
    img.save(image_path)