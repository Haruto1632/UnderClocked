import cv2
import numpy as np

def draw_filled_bubbles(image, filled_bubble_contours, color=(0, 255, 0), thickness=2):
    output_image = image.copy()
    for contour in filled_bubble_contours:
        cv2.drawContours(output_image, [contour], -1, color, thickness)
    return output_image

def draw_results(image, question_results, question_groups, answer_key, num_questions=100, choices_per_question=4):
    output_image = image.copy()
    choices_letters = ['a', 'b', 'c', 'd']

    for q_no in range(1, num_questions + 1):
        if q_no not in question_groups or len(question_groups[q_no]) < choices_per_question:
            # If question bubbles are not fully grouped, skip visualization for this question
            continue
        
        question_bubbles = question_groups[q_no]
        correct_answer_letter = answer_key.get(q_no)
        result_status = question_results.get(q_no)

        for i, bubble_contour in enumerate(question_bubbles):
            (x, y, w, h) = cv2.boundingRect(bubble_contour)
            center_x = x + w // 2
            center_y = y + h // 2
            radius = int(max(w, h) / 2)
            current_choice_letter = choices_letters[i]

            if result_status == "Correct":
                if current_choice_letter == correct_answer_letter:
                    # Draw green empty circle around the correct answer
                    cv2.circle(output_image, (center_x, center_y), radius, (0, 255, 0), 2) 
            elif "Incorrect" in result_status:
                # Draw red empty circle around the correct answer
                if current_choice_letter == correct_answer_letter:
                    cv2.circle(output_image, (center_x, center_y), radius, (0, 0, 255), 2) 
                # Draw red filled circle on the student's selected (incorrect) answer
                elif current_choice_letter == result_status.split('Selected: ')[1].split(', ')[0].lower(): # Extract selected choice
                    cv2.circle(output_image, (center_x, center_y), radius, (0, 0, 255), -1) 
            # For "Unanswered", no specific drawing on bubbles, absence of mark indicates it.

    return output_image
