import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import IntegrityError
from users.models import Profile, StudentGroup
from planner.models import Subject, ScheduledDay
# from quiz.models import Question, QuizResult, WeeklyTest, WeeklyTestResult # REMOVED

class Command(BaseCommand):
    help = 'Seeds the database with MCA-specific demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # 1. Create Groups
        groups = ['Achievers', 'Scholars', 'Coders', 'Backbenchers']
        group_objs = []
        for name in groups:
            g, created = StudentGroup.objects.get_or_create(name=name)
            group_objs.append(g)

        # 2. Create Students
        users = []
        for i in range(1, 15):
            username = f'mca_student_{i}'
            try:
                user, created = User.objects.get_or_create(username=username, defaults={
                    'email': f'{username}@example.com',
                    'first_name': f'Student {i}'
                })
                if created:
                    user.set_password('password123')
                    user.save()
                    self.stdout.write(f'Created User: {username}')
                
                # Profile Setup
                if not hasattr(user, 'profile'):
                    Profile.objects.create(user=user, group=random.choice(group_objs))
                else:
                    if not user.profile.group:
                        user.profile.group = random.choice(group_objs)
                        user.profile.save()
                
                users.append(user)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error creating user {username}: {e}'))

        # 3. Create MCA Subjects
        subjects_data = [
            'Python Programming', 'Data Structures & Algorithms', 'Database Management Systems', 
            'Operating Systems', 'Computer Networks', 'Java Programming', 'Software Engineering',
            'Web Technologies', 'Artificial Intelligence', 'Cloud Computing'
        ]
        subject_objs = []
        for name in subjects_data:
            s, created = Subject.objects.get_or_create(name=name)
            subject_objs.append(s)

        # 4. Create Questions (REMOVED)
        # ...
        
        # 5. Create Quiz Results (REMOVED)
        # ...

        # 6. Create Weekly Tests (REMOVED)
        # ...

        self.stdout.write(self.style.SUCCESS('Successfully seeded MCA data! (Quiz data skipped)'))

