from django.utils import timezone
from quiz.models import TestDocument, StudentTestAttempt
from datetime import timedelta

def check_and_update_streak(student_profile):
    """
    Calculates and updates the student's streak based on test completion.
    A streak is maintained if the student completes AT LEAST ONE test on 
    every day that has tests scheduled.
    """
    today = timezone.now().date()
    
    # 1. Get all unique dates that HAVE tests scheduled (excluding today)
    # in reverse order to check for the most recent missed day
    test_dates = TestDocument.objects.filter(test_date__lt=today).values_list('test_date', flat=True).distinct().order_by('-test_date')
    
    # 2. Check if the MOST RECENT test day before today was missed
    # If yesterday was a test day and student did nothing, streak = 0
    if test_dates.exists():
        last_test_day = test_dates[0]
        has_attempt = StudentTestAttempt.objects.filter(
            student=student_profile.user, 
            test__test_date=last_test_day
        ).exists()
        
        if not has_attempt:
            # Student missed the last scheduled test window
            if student_profile.streak_count > 0:
                student_profile.streak_count = 0
                student_profile.save()
            return

    # 3. Calculate current consecutive streak
    streak = 0
    
    # Check today first (don't break if not done, but count if it is)
    today_has_tests = TestDocument.objects.filter(test_date=today).exists()
    today_done = StudentTestAttempt.objects.filter(
        student=student_profile.user, 
        test__test_date=today
    ).exists()
    
    # Build a combined list: today (if it has tests) + past test days
    checking_dates = list(test_dates)
    if today_has_tests:
        checking_dates.insert(0, today)
        
    for d in checking_dates:
        # If we are checking today and they haven't done any tests yet, 
        # just skip it for the streak count (but don't break the loop)
        if d == today and not today_done:
            continue
            
        # Check if ANY test was done on this scheduled date
        if StudentTestAttempt.objects.filter(student=student_profile.user, test__test_date=d).exists():
            streak += 1
        else:
            # Found a missed test day in the historical chain
            break
            
    # Update only if different to avoid redundant saves
    if student_profile.streak_count != streak:
        student_profile.streak_count = streak
        student_profile.save()
