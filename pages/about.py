import streamlit as st

st.set_page_config(layout="wide")
st.title("Automated OMR Evaluation & Scoring System")

st.markdown(
    """
    This web application automates the evaluation and scoring of OMR (Optical Mark Recognition) sheets.
    
    **How to use:**
    1.  **Upload an OMR Sheet:** On the main page, upload a scanned image of an OMR sheet (JPEG or PNG format).
    2.  **Select Answer Key Set:** Choose the correct answer key set (e.g., 'Set A' or 'Set B') from the sidebar.
    3.  **Enter Student Details (Optional):** You can manually enter the student's name or roll number.
    4.  **Evaluate OMR:** Click the 'Evaluate OMR' button to process the uploaded sheet.
    5.  **View Results:** The application will display:
        *   The original OMR sheet.
        *   The preprocessed image (grayscale, blurred, thresholded).
        *   The OMR sheet with detected filled bubbles highlighted.
        *   A table showing question-wise results (correct/incorrect/unanswered).
        *   The final score out of 100.
        *   The OMR sheet with visual indicators of correct/incorrect answers.
    6.  **Export Results:** Download the evaluation results as a CSV file using the 'Export Results as CSV' button.
    
    **Key Features:**
    *   Image preprocessing (grayscale, thresholding, noise removal).
    *   Filled bubble detection using contour analysis.
    *   Answer key loading from an Excel file (supports multiple sets).
    *   Automated scoring and result generation.
    *   Visual feedback on the OMR sheet.
    *   CSV export of results.
    
    **Future Enhancements:**
    *   Improved OMR sheet alignment.
    *   More robust bubble-to-question mapping using templates or advanced image processing.
    *   Integration with CNN models for enhanced detection accuracy.
    
    For any issues or feedback, please contact the developer.
    """
)
