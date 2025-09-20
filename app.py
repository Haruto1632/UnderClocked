import streamlit as st
import cv2
import numpy as np
from PIL import Image
import pandas as pd

# Import all your utility functions
from utils.preprocessing import preprocess_for_bubbles
from utils.detection import get_potential_bubble_contours, detect_bubbles
from utils.mapping import find_question_numbers_with_ocr, associate_bubbles_with_questions, detect_set_version
# --- THIS IS THE CORRECTED IMPORT ---
from utils.scoring import load_and_parse_answer_key, score_omr_sheet 
from utils.visualization import draw_results

# --- Session State Initialization ---
if 'stage' not in st.session_state:
    st.session_state.stage = "detect"
if 'detection_results' not in st.session_state:
    st.session_state.detection_results = None

def main():
    st.set_page_config(layout="wide")
    st.title("Automated OMR Evaluation & Scoring System")

    # --- Sidebar ---
    st.sidebar.header("Instructions")
    st.sidebar.warning(
        "**IMPORTANT:** Please manually crop your image to show **only the OMR sheet** before uploading."
    )
    student_name = st.sidebar.text_input("Student Name / Roll No.", "Unknown Student")
    with st.sidebar.expander("Bubble Detection Tuning"):
        min_bubble_area = st.slider("Minimum Bubble Area", 10, 500, 100)
        max_bubble_area = st.slider("Maximum Bubble Area", 500, 3000, 2000)
        fill_thresh = st.slider("Bubble Fill Threshold", 0.1, 0.9, 0.45, 0.05)

    # --- Main App ---
    uploaded_file = st.file_uploader("Upload Your PRE-CROPPED OMR Sheet", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        pil_image = Image.open(uploaded_file)
        omr_sheet_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        
        # --- STAGE 1: BUBBLE DETECTION ---
        if st.session_state.stage == "detect":
            st.image(omr_sheet_image, channels="BGR", caption="Uploaded OMR Sheet", use_container_width=True)
            
            if st.button("Detect Bubbles"):
                with st.spinner("Finding all markings..."):
                    thresh = preprocess_for_bubbles(omr_sheet_image)
                    all_bubbles = get_potential_bubble_contours(thresh, min_bubble_area, max_bubble_area)
                    filled_bubbles, _ = detect_bubbles(thresh, min_bubble_area, max_bubble_area, fill_thresh)

                    st.session_state.detection_results = {
                        "image": omr_sheet_image,
                        "all_bubbles": [c.tolist() for c in all_bubbles],
                        "filled_bubbles": [c.tolist() for c in filled_bubbles]
                    }
                    st.rerun() 

            if st.session_state.detection_results:
                st.subheader("Preview of Detected Bubbles")
                preview_image = st.session_state.detection_results["image"].copy()
                filled_contours = [np.array(c) for c in st.session_state.detection_results["filled_bubbles"]]
                cv2.drawContours(preview_image, filled_contours, -1, (0, 0, 255), 3)
                st.image(preview_image, channels="BGR", caption="Red circles show bubbles to be scored.", use_container_width=True)
                
                if st.button("Looks Good! Proceed to Scoring"):
                    st.session_state.stage = "score"
                    st.rerun()
        
        # --- STAGE 2: SCORING ---
        elif st.session_state.stage == "score":
            st.subheader("Scoring the Detected Markings...")
            
            results = st.session_state.detection_results
            image_to_score = results["image"]
            all_bubbles = [np.array(c) for c in results["all_bubbles"]]
            filled_bubbles = [np.array(c) for c in results["filled_bubbles"]]

            detected_set = detect_set_version(image_to_score)
            final_set_selection = None

            if detected_set:
                st.success(f"**Auto-Detected Answer Key:** {detected_set}")
                final_set_selection = detected_set
            else:
                st.warning("Could not automatically detect Set Version.")
                final_set_selection = st.radio("Select Answer Key Manually", ["Set A", "Set B"], key="manual_set_select", horizontal=True)

            if final_set_selection:
                answer_key_path = 'config/Key (Set A and B).xlsx'
                answer_key = load_and_parse_answer_key(answer_key_path, sheet_name=final_set_selection)
                
                if not answer_key:
                    st.error(f"Failed to load answer key for {final_set_selection} from {answer_key_path}. Check 'config' folder and file."); st.stop()

                numbers = find_question_numbers_with_ocr(image_to_score)
                q_groups = associate_bubbles_with_questions(all_bubbles, numbers)
                # --- THIS IS THE CORRECTED FUNCTION CALL ---
                answers, score, score_results, subject_scores = score_omr_sheet(filled_bubbles, q_groups, answer_key)

                st.subheader("Evaluation Results")
                st.success(f"**Final Score:** {score:.2f} / 100")
                
                cols = st.columns(len(subject_scores))
                for i, (subject, s) in enumerate(subject_scores.items()):
                    cols[i].metric(label=subject, value=f"{s}/20")

                with st.expander("Show Detailed Results"):
                    results_df = pd.DataFrame({
                        "Question No.": list(score_results.keys()),
                        "Student Answer": [answers.get(q, 'N/A') for q in score_results.keys()],
                        "Correct Answer": [answer_key.get(q, 'N/A') for q in score_results.keys()],
                        "Result": [res for res in score_results.values()]
                    })
                    st.dataframe(results_df)
            
            if st.button("Evaluate Another Sheet"):
                st.session_state.stage = "detect"
                st.session_state.detection_results = None
                st.rerun()

if __name__ == "__main__":
    main()

