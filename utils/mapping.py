import cv2
import pytesseract
from collections import defaultdict

# --- CRITICAL ---
# This line MUST be present to tell Python where to find the Tesseract program.
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def detect_set_version(image):
    """
    Performs OCR on the TOP portion of the image to detect the set version.
    """
    # Get the height (h) and width (w) of the image
    h, w, _ = image.shape
    
    # --- CORRECTED ---
    # Define a Region of Interest (ROI) for the TOP 15% of the image.
    roi = image[0:int(h * 0.15), 0:w]

    try:
        # Use OCR to extract all text from this top region
        text = pytesseract.image_to_string(roi).lower()
        
        # Check if the extracted text contains our keywords
        if "set a" in text or "set-a" in text:
            return "Set A"
        elif "set b" in text or "set-b" in text:
            return "Set B"
    except Exception as e:
        print(f"OCR failed during set detection: {e}")

    # If neither is found, return None
    return None

def find_question_numbers_with_ocr(image):
    """
    Performs OCR on the main body of the image to find all question numbers (1-100).
    """
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    ocr_data = pytesseract.image_to_data(gray_image, output_type=pytesseract.Output.DICT, config='--psm 6')
    detected_numbers = []
    n_boxes = len(ocr_data['level'])
    for i in range(n_boxes):
        text = ocr_data['text'][i]
        confidence = int(ocr_data['conf'][i])
        if confidence > 60 and text.isdigit():
            q_no = int(text)
            if 1 <= q_no <= 100:
                x, y, w, h = ocr_data['left'][i], ocr_data['top'][i], ocr_data['width'][i], ocr_data['height'][i]
                detected_numbers.append((q_no, (x, y, w, h)))
    detected_numbers = sorted(detected_numbers, key=lambda item: (item[1][1], item[1][0]))
    return detected_numbers

def associate_bubbles_with_questions(all_potential_bubbles, detected_numbers):
    """
    Associates each group of 4 answer bubbles with its corresponding question number.
    """
    question_groups = defaultdict(list)
    for q_no, (num_x, num_y, num_w, num_h) in detected_numbers:
        num_center_y = num_y + num_h / 2
        for bubble_contour in all_potential_bubbles:
            (bx, by, bw, bh) = cv2.boundingRect(bubble_contour)
            bubble_center_y = by + bh / 2
            if bx > num_x and abs(bubble_center_y - num_center_y) < (num_h):
                question_groups[q_no].append(bubble_contour)
    for q_no in question_groups:
        question_groups[q_no] = sorted(question_groups[q_no], key=lambda c: cv2.boundingRect(c)[0])[:4]
    return question_groups