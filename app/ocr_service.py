import easyocr

# Initialize reader once (downloads models on first run)
reader = easyocr.Reader(['en'])

def extract_text_with_boxes(image_path):
    # readtext returns [(bounding_box, text, confidence), ...]
    results = reader.readtext(image_path)
    extracted_data = []
    
    for (bbox, text, prob) in results:
        if prob > 0.4: # Filter out weak confidence
            # EasyOCR bbox format: [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
            x_min = int(min([pt[0] for pt in bbox]))
            y_min = int(min([pt[1] for pt in bbox]))
            x_max = int(max([pt[0] for pt in bbox]))
            y_max = int(max([pt[1] for pt in bbox]))
            
            w = x_max - x_min
            h = y_max - y_min
            
            extracted_data.append({
                "text": text,
                "box": (x_min, y_min, w, h)
            })
            
    return extracted_data