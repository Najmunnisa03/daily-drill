from django.db import models
from django.contrib.auth.models import User

class TestDocument(models.Model):
    """
    Stores the generated test PDF and its source JSON data.
    Replacing the old Question/WeeklyTest model.
    """
    topic = models.CharField(max_length=255)
    test_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # The generated PDF file (The "Question Paper")
    pdf_file = models.FileField(upload_to='test_pdfs/')
    
    # The source JSON for the test (So we can render the UI dynamically)
    # Allows re-generating the PDF or showing interactive UI
    quiz_data = models.JSONField() 
    
    # Metadata
    time_limit_minutes = models.IntegerField(default=30)
    difficulty_distribution = models.JSONField(default=dict) # e.g. {"easy": 5, "medium": 3, "hard": 2}
    total_questions = models.IntegerField(default=10)
    
    admin_instructions = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.topic} - {self.created_at.strftime('%Y-%m-%d')}"

class StudentTestAttempt(models.Model):
    """
    Tracks a student's attempt at a TestDocument.
    """
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_attempts')
    test = models.ForeignKey(TestDocument, on_delete=models.CASCADE, related_name='attempts')
    
    score = models.IntegerField(default=0)
    total_marks = models.IntegerField(default=0)
    
    # The student's answers in JSON format
    student_answers = models.JSONField(default=dict)
    
    # AI Generated Feedback based on performance
    ai_feedback = models.TextField(blank=True, null=True)
    
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.test.topic} - {self.score}"
