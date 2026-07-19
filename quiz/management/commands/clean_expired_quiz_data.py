from django.core.management.base import BaseCommand
from django.utils import timezone
from quiz.models import WeeklyTest

class Command(BaseCommand):
    help = 'Cleans up JSON question data from expired tests while keeping PDF and results.'

    def handle(self, *args, **options):
        today = timezone.now().date()
        expired_tests = WeeklyTest.objects.filter(end_date__lt=today).exclude(questions_data={})
        
        count = 0
        for test in expired_tests:
            # Clear the JSON data
            test.questions_data = {}
            test.save()
            count += 1
            
        self.stdout.write(self.style.SUCCESS(f'Successfully cleaned up data for {count} expired tests.'))
