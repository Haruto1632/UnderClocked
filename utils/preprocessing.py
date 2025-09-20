import cv2
import numpy as np

def preprocess_for_bubbles(image):
    """
    Takes a pre-cropped OMR sheet image and prepares it for bubble detection.
    This is the only preprocessing needed in the manual crop workflow.
    """
    # Convert the image to grayscale, which is required for thresholding.
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Apply Otsu's thresholding. This is a smart, automatic thresholding method
    # that works well for separating dark markings from a light background.
    # The THRESH_BINARY_INV flag inverts the colors, so the dark bubbles and text
    # become white spots on a black background, which is what the contour
    # detection algorithm expects.
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    
    return thresh