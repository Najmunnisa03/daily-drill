from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from io import BytesIO
import textwrap

def generate_test_pdf(test_title, questions_data, instructions=None):
    """
    Generates a PDF for the given test data.
    :param test_title: Title of the test
    :param questions_data: List of dicts [{'question': '...', 'options': {'A':...}, 'id': ...}]
    :param instructions: Optional string of instructions
    :return: BytesIO buffer containing the PDF
    """
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # 1. Header
    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(width / 2, height - 50, "Daily Drill - Test Paper")
    
    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(width / 2, height - 80, test_title)
    
    y_position = height - 120
    
    # 2. Instructions 
    if instructions:
        p.setFont("Helvetica-Oblique", 10)
        lines = textwrap.wrap(instructions, width=90)
        for line in lines:
            p.drawString(50, y_position, line)
            y_position -= 15
        y_position -= 15
        
    p.line(50, y_position, width - 50, y_position)
    y_position -= 30
    
    # 3. Questions
    p.setFont("Helvetica", 11)
    
    for idx, q in enumerate(questions_data, 1):
        # Check space
        if y_position < 100:
            p.showPage()
            y_position = height - 50
            p.setFont("Helvetica", 11)
            
        # Draw Question Text
        question_text = f"Q{idx}. {q.get('question', '')}"
        
        # Wrap question text
        wrapped_q = textwrap.wrap(question_text, width=80)
        for line in wrapped_q:
            p.drawString(50, y_position, line)
            y_position -= 15
            
        y_position -= 5
        
        # Draw Options
        options = q.get('options', {})
        opt_a = f"A) {options.get('A', '')}"
        opt_b = f"B) {options.get('B', '')}"
        opt_c = f"C) {options.get('C', '')}"
        opt_d = f"D) {options.get('D', '')}"
        
        # Option Row 1
        p.drawString(70, y_position, opt_a)
        p.drawString(300, y_position, opt_b)
        y_position -= 15
        
        # Option Row 2
        p.drawString(70, y_position, opt_c)
        p.drawString(300, y_position, opt_d)
        y_position -= 40
        
    # 4. Answer Key (New Page)
    p.showPage()
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width / 2, height - 50, "Answer Key & Solutions")
    p.line(50, height - 70, width - 50, height - 70)
    
    y_position = height - 100
    p.setFont("Helvetica-Bold", 11)
    
    for idx, q in enumerate(questions_data, 1):
        if y_position < 100:
            p.showPage()
            y_position = height - 50
        
        correct_ans = q.get('answer', '')
        options = q.get('options', {})
        correct_text = options.get(correct_ans, '')
        
        p.setFont("Helvetica-Bold", 11)
        p.drawString(50, y_position, f"Question {idx}:")
        p.setFont("Helvetica", 11)
        p.drawString(130, y_position, f"Answer: {correct_ans}) {correct_text}")
        
        y_position -= 25

    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer
