import cv2
import pandas as pd
import re

def load_and_parse_answer_key(file_path, sheet_name):
    """
    Loads and parses the answer key from a specific sheet within an Excel file (.xlsx).
    This is the definitive function for loading your answer key.
    """
    try:
        # Use pandas.read_excel, which requires the 'openpyxl' library,
        # to read a specific sheet from the .xlsx file.
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=0)
        answer_key = {}
        
        # Iterate over every column in the loaded sheet
        for col in df.columns:
            # Iterate over every item in the column, dropping any empty cells
            for item in df[col].dropna():
                item_str = str(item).strip()
                # Use a regular expression to find patterns like "1 - a" or "81. b"
                match = re.match(r'^\s*(\d+)\s*[-.]\s*([a-zA-Z])\s*$', item_str)
                if match:
                    q_no = int(match.group(1))
                    answer = match.group(2).lower()
                    answer_key[q_no] = answer
    except FileNotFoundError:
        # This will be triggered if 'config/Key (Set A and B).xlsx' does not exist.
        print(f"ERROR: Answer key file not found at {file_path}")
        return None
    except Exception as e:
        # This will catch other errors, like if the sheet_name doesn't exist in the file.
        print(f"Error parsing answer key {file_path} (Sheet: {sheet_name}): {e}")
        return None
        
    return answer_key

def score_omr_sheet(filled_bubble_contours, question_groups, answer_key):
    """
    Scores the OMR sheet by determining the student's answers and comparing them to the key.
    This version correctly handles cases where a student marks multiple answers for a single question.
    """
    student_answers = {}
    question_results = {}
    subject_scores = {"Python": 0, "EDA": 0, "SQL": 0, "POWER BI": 0, "Statistics": 0}
    
    # Create a simple list of the bounding boxes of filled bubbles for efficient lookup.
    filled_boxes = [cv2.boundingRect(c) for c in filled_bubble_contours]

    # Iterate through each question number and its associated group of 4 bubble contours
    for q_no, bubbles_for_q in question_groups.items():
        marked_choices = []
        
        # For each of the 4 bubbles (A,B,C,D) for this question...
        for i, bubble_contour in enumerate(bubbles_for_q):
            (bx, by, bw, bh) = cv2.boundingRect(bubble_contour)
            bubble_center_x = bx + bw // 2
            bubble_center_y = by + bh // 2

            # ...check if its center falls inside any of the detected "filled" bubble boxes.
            for (fx, fy, fw, fh) in filled_boxes:
                if (fx < bubble_center_x < fx + fw) and (fy < bubble_center_y < fy + fh):
                    # If it's a match, record the choice ('a', 'b', 'c', or 'd')
                    marked_choices.append(['a', 'b', 'c', 'd'][i])
                    break # Move to the next bubble for this question
        
        # Determine the student's final answer for this question
        final_answer = None
        if len(marked_choices) == 1:
            # Exactly one bubble was marked. This is the student's answer.
            final_answer = marked_choices[0]
        elif len(marked_choices) > 1:
            # More than one bubble was marked. This is an invalid answer.
            final_answer = "Multiple"
        
        student_answers[q_no] = final_answer
        
        # Compare the student's answer to the correct answer from the key
        correct_answer = answer_key.get(q_no)
        if final_answer is not None and final_answer == correct_answer:
            question_results[q_no] = "Correct"
            # Assign the point to the correct subject based on the question number
            if 1 <= q_no <= 20: subject_scores["Python"] += 1
            elif 21 <= q_no <= 40: subject_scores["EDA"] += 1
            elif 41 <= q_no <= 60: subject_scores["SQL"] += 1
            elif 61 <= q_no <= 80: subject_scores["POWER BI"] += 1
            elif 81 <= q_no <= 100: subject_scores["Statistics"] += 1
        else:
            question_results[q_no] = "Incorrect"

    # Calculate the total score
    total_score = sum(subject_scores.values())
    
    return student_answers, total_score, question_results, subject_scores

