import random
import json
from datetime import timedelta
from io import BytesIO
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from users.models import Profile, StudentGroup
from planner.models import Subject, ScheduledDay
from quiz.models import TestDocument, StudentTestAttempt
from core.utils.pdf_generator import generate_test_pdf
from core.utils.ai_helper import generate_feedback

class Command(BaseCommand):
    help = 'Seeds the database with realistic Indian student data and historical test results'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting demo data seeding...')

        # 1. Clear existing demo data (Optional: only if you want a fresh start)
        # User.objects.filter(is_staff=False).delete()
        # StudentGroup.objects.all().delete()

        # 2. Setup Password
        DEMO_PASSWORD = "Pass123!@#"

        # 3. Create Groups
        group_names = ['Alpha Squad', 'Tech Titans', 'Code Crusaders', 'Neural Knights']
        groups = []
        for name in group_names:
            group, created = StudentGroup.objects.get_or_create(name=name)
            groups.append(group)
            self.stdout.write(f"Group: {name}")

        # 4. Student Names (Indian)
        student_data = [
            # Group 1
            ('Rahul', 'Sharma', 'alpha_squad'), ('Anjali', 'Gupta', 'alpha_squad'), 
            ('Anis', 'Khan', 'alpha_squad'), ('Shifa', 'Siddiqui', 'alpha_squad'),
            # Group 2
            ('Amit', 'Patel', 'tech_titans'), ('Priya', 'Verma', 'tech_titans'), 
            ('Zaid', 'Ahmed', 'tech_titans'), ('Sana', 'Iqbal', 'tech_titans'),
            # Group 3
            ('Vikram', 'Singh', 'code_crusaders'), ('Neha', 'Reddy', 'code_crusaders'), 
            ('Farhan', 'Syed', 'code_crusaders'), ('Meher', 'Fatima', 'code_crusaders'),
            # Group 4
            ('Suresh', 'Rao', 'neural_knights'), ('Kavita', 'Nair', 'neural_knights'), 
            ('Imran', 'Hashmi', 'neural_knights'), ('Zara', 'Sheikh', 'neural_knights'),
        ]

        seeded_users = []
        for first, last, g_slug in student_data:
            username = f"{first.lower()}_{last.lower()}"
            user, created = User.objects.get_or_create(
                username=username, 
                defaults={'first_name': first, 'last_name': last, 'email': f"{username}@example.com"}
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            
            # Find group
            group_obj = next((g for g in groups if g.name.lower().replace(' ', '_') == g_slug), groups[0])
            
            # Profile Setup
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.group = group_obj
            profile.streak_count = random.randint(3, 12)
            profile.save()
            seeded_users.append(user)
            self.stdout.write(f"Student: {first} {last} (Group: {group_obj.name})")

        # 5. Create Subjects
        subjects_list = ['Python Programming', 'Database Systems', 'Java Development', 'Operating Systems', 'Aptitude & Logic']
        subject_objs = []
        for name in subjects_list:
            sub, _ = Subject.objects.get_or_create(name=name)
            subject_objs.append(sub)

        # 6. Generate 5 TestDocuments with PDFs
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            self.stdout.write(self.style.ERROR("Error: No admin user found to attribute tests to."))
            return

        topics = [
            ('Python Fundamentals', subjects_list[0]),
            ('SQL Queries & Joins', subjects_list[1]),
            ('Java OOPs Concepts', subjects_list[2]),
            ('OS Process Management', subjects_list[3]),
            ('Mathematical Aptitude', subjects_list[4]),
        ]

        test_docs = []
        for i, (topic, sub_name) in enumerate(topics):
            # Sample Questions
            quiz_data = [
                {
                    'question': f"Basic question {j+1} on {topic}?",
                    'options': {'A': 'Correct Answer', 'B': 'Wrong 1', 'C': 'Wrong 2', 'D': 'Wrong 3'},
                    'answer': 'A',
                    'difficulty': random.choice(['easy', 'medium', 'hard'])
                } for j in range(5)
            ]
            
            test_date = timezone.now().date() - timedelta(days=(5 - i))
            
            # Create Test
            test_doc = TestDocument.objects.create(
                topic=topic,
                test_date=test_date,
                created_by=admin_user,
                quiz_data=quiz_data,
                total_questions=5,
                time_limit_minutes=20,
                admin_instructions="Please attempt all questions."
            )
            
            # Generate and Save PDF
            pdf_buffer = generate_test_pdf(topic, quiz_data, "Please attempt all questions.")
            test_doc.pdf_file.save(f"demo_test_{test_doc.id}.pdf", ContentFile(pdf_buffer.getvalue()))
            test_doc.save()
            
            # Ensure day is scheduled
            ScheduledDay.objects.get_or_create(date=test_date, defaults={'subject': Subject.objects.get(name=sub_name), 'is_test': True})
            
            test_docs.append(test_doc)
            self.stdout.write(f"Generated Test: {topic}")

        # 7. Populate 3+ attempts per student
        for student in seeded_users:
            # Randomly pick 3-4 tests
            chosen_tests = random.sample(test_docs, random.randint(3, 4))
            for test in chosen_tests:
                score = random.randint(3, 5) # Score between 3 and 5 out of 5
                
                # Mock student answers
                student_answers = {str(j+1): ('A' if j < score else 'B') for j in range(5)}
                
                # Generate Feedback
                feedback = generate_feedback(test.topic, score, 5, student_answers, test.quiz_data)
                
                StudentTestAttempt.objects.create(
                    student=student,
                    test=test,
                    score=score,
                    total_marks=5,
                    student_answers=student_answers,
                    ai_feedback=feedback,
                    completed_at=timezone.now() - timedelta(days=random.randint(0, 4))
                )
            self.stdout.write(f"Simulated attempts for {student.username}")

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded demo data! Password for all students: {DEMO_PASSWORD}"))
