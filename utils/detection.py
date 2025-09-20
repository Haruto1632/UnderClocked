import cv2
import numpy as np

def get_potential_bubble_contours(thresh_image, min_bubble_area, max_bubble_area):
    contours, _ = cv2.findContours(thresh_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    potential_bubble_contours = []
    for contour in contours:
        # Filter contours based on area, aspect ratio, and circularity to find bubbles
        area = cv2.contourArea(contour)
        (x, y, w, h) = cv2.boundingRect(contour)
        aspect_ratio = w / float(h)

        # Adjust these thresholds based on your OMR sheet design
        # Assuming bubbles are roughly circular and have a certain size
        if min_bubble_area < area < max_bubble_area and 0.8 < aspect_ratio < 1.2:
            potential_bubble_contours.append(contour)
    
    # Sort contours by their y-coordinate and then x-coordinate
    potential_bubble_contours = sorted(potential_bubble_contours, key=lambda c: (cv2.boundingRect(c)[1], cv2.boundingRect(c)[0]))
                
    return potential_bubble_contours

def detect_bubbles(thresh_image, min_bubble_area, max_bubble_area, bubble_fill_threshold):
    # This function now identifies filled bubbles based on pixel density
    # It now uses get_potential_bubble_contours to get all candidate bubbles
    potential_bubble_contours = get_potential_bubble_contours(thresh_image, min_bubble_area, max_bubble_area)

    filled_bubbles = []
    for contour in potential_bubble_contours:
        # Get the bounding circle for the contour
        (x, y), radius = cv2.minEnclosingCircle(contour)
        center = (int(x), int(y))
        radius = int(radius)

        # Create a circular mask for the bubble
        mask = np.zeros(thresh_image.shape, dtype="uint8")
        cv2.circle(mask, center, radius, 255, -1) # Draw a filled white circle

        # Perform a bitwise AND to get only the masked region of the thresholded image
        bubble_region = cv2.bitwise_and(thresh_image, thresh_image, mask=mask)
        
        # Count white pixels (marked area) inside the bubble region
        white_pixels = cv2.countNonZero(bubble_region)
        total_mask_area = cv2.countNonZero(mask) # Total pixels in the circular mask
        
        if total_mask_area > 0:
            fill_ratio = white_pixels / total_mask_area
            if fill_ratio > bubble_fill_threshold:  # Use tunable threshold
                filled_bubbles.append(contour)
                
    return filled_bubbles, potential_bubble_contours
