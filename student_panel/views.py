from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from django.utils import timezone
from django.http import JsonResponse, FileResponse
from datetime import date, timedelta
import os

from users.models import Profile, StudentGroup
from planner.models import ScheduledDay, Subject
from quiz.models import TestDocument, StudentTestAttempt
from .streaks import check_and_update_streak 
from core.utils.ai_helper import get_ai_response, generate_feedback

@login_required
def ask_ai(request):
    if request.method == 'POST':
        prompt = request.POST.get('prompt')
        if not prompt:
            return JsonResponse({'error': 'No prompt provided'}, status=400)
        
        response = get_ai_response(prompt)
        return JsonResponse({'response': response})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def student_dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')

    try:
        student_profile = request.user.profile
        # Update streak on every dashboard visit
        # Now handles multiple tests: completing ANY maintains the streak
        check_and_update_streak(student_profile)
    except Exception as e:
        student_profile, _ = Profile.objects.get_or_create(user=request.user)

    # Context initialization
    today_date = timezone.now().date()
    
    # Get ALL tests for today (supports multiple)
    today_tests = TestDocument.objects.filter(test_date=today_date)
    
    # Identify which tests are completed today
    completed_test_ids = StudentTestAttempt.objects.filter(
        student=request.user, 
        test__test_date=today_date
    ).values_list('test_id', flat=True)
    
    try:
        scheduled_day = ScheduledDay.objects.get(date=today_date)
        today_topic = scheduled_day.subject
    except ScheduledDay.DoesNotExist:
        today_topic = None

    latest_attempt = StudentTestAttempt.objects.filter(student=request.user).order_by('-completed_at').first()
    
    # Leaderboard calculation
    all_groups_leaderboard = StudentGroup.objects.annotate(
        avg_score=Avg('profiles__user__test_attempts__score')
    ).order_by('-avg_score')[:5]

    group_rank = None
    group_test_attempts = []
    group_avg_score = 0
    member_stats = []

    try:
        if student_profile.group:
            for i, group in enumerate(all_groups_leaderboard, 1):
                if group.id == student_profile.group.id:
                    group_rank = i
                    break
            
            group_test_attempts = StudentTestAttempt.objects.filter(
                student__profile__group=student_profile.group
            ).order_by('-completed_at')[:10]
            
            all_group_attempts = StudentTestAttempt.objects.filter(student__profile__group=student_profile.group)
            group_avg_score = all_group_attempts.aggregate(Avg('score'))['score__avg'] or 0
    
            members = Profile.objects.filter(group=student_profile.group).select_related('user')
            for member in members:
                avg = StudentTestAttempt.objects.filter(student=member.user).aggregate(Avg('score'))['score__avg'] or 0
                last_att = StudentTestAttempt.objects.filter(student=member.user).order_by('-completed_at').first()
                member_stats.append({
                    'student': member.user,
                    'avg_score': round(float(avg), 1),
                    'last_score': f"{last_att.score}/{last_att.total_marks}" if last_att else "N/A",
                    'last_topic': last_att.test.topic if last_att else ""
                })
    except Exception as e:
        print(f"Stats calculation error: {e}")

    context = {
        'profile': student_profile,
        'today_tests': today_tests,
        'completed_test_ids': completed_test_ids,
        'today_topic': today_topic,
        'group_rank': group_rank,
        'latest_attempt': latest_attempt,
        'group_test_attempts': group_test_attempts,
        'all_groups_leaderboard': all_groups_leaderboard,
        'group_avg_score': round(float(group_avg_score), 1),
        'member_stats': member_stats,
    }
    return render(request, 'student_dashboard.html', context)

@login_required
def take_quiz(request):
    """
    Redirects to today's scheduled AI Test.
    """
    today_date = timezone.now().date()
    today_test = TestDocument.objects.filter(test_date=today_date).first()
    
    if today_test:
        return redirect('take_weekly_test', test_id=today_test.id)
    
    messages.warning(request, "No test is scheduled for today. Please check the Weekly Timetable.")
    return redirect('student_dashboard')

@login_required
def test_result(request, attempt_id):
    """
    Displays detailed feedback and score for a specific test attempt.
    """
    try:
        attempt = StudentTestAttempt.objects.get(id=attempt_id, student=request.user)
    except StudentTestAttempt.DoesNotExist:
        messages.error(request, "Attempt not found.")
        return redirect('student_dashboard')
        
    context = {
        'attempt': attempt,
        'test': attempt.test,
    }
    return render(request, 'test_result.html', context)



@login_required
def weekly_test_hub(request):
    """
    Displays available AI-generated tests and student results.
    """
    today = timezone.now().date()
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    # Get tests for THIS WEEK ONLY
    all_tests_objs = TestDocument.objects.filter(
        test_date__range=[start_of_week, end_of_week]
    ).order_by('test_date')
    
    my_attempts = StudentTestAttempt.objects.filter(student=request.user)
    my_results_dict = {attempt.test_id: attempt for attempt in my_attempts}

    all_tests = []
    for test in all_tests_objs:
        attempt = my_results_dict.get(test.id)
        test.my_attempt = attempt
        
        # Determine Status
        if attempt:
            test.status = "COMPLETED"
        elif test.test_date == today:
            test.status = "TODAY"
        elif test.test_date > today:
            test.status = "COMING_SOON"
        else:
            # Missed test from earlier this week
            test.status = "MISSED"
            
        # USER UI RULE: Only show if it's today, future, or if they finished it.
        # If it was yesterday and they didn't do it, it DISAPPEARS.
        if test.status != "MISSED":
            all_tests.append(test)

    context = {
        'all_tests': all_tests,
    }
    return render(request, 'weekly_test_hub.html', context)

@login_required
def take_weekly_test(request, test_id):
    """
    Handles taking and submitting an AI-generated test.
    """
    try:
        test = TestDocument.objects.get(id=test_id)
        
        # 1. Block Re-attempts
        if StudentTestAttempt.objects.filter(student=request.user, test=test).exists():
            messages.error(request, "You have already completed this test. Re-attempts are not allowed.")
            return redirect('weekly_test_hub')
            
        # 2. Block Date Mismatch (Only allow taking on the scheduled date)
        if test.test_date != timezone.now().date():
            messages.error(request, f"This test is scheduled for {test.test_date}. You can only take it on that day. (Current: {timezone.now().date()})")
            return redirect('weekly_test_hub')

    except TestDocument.DoesNotExist:
        messages.error(request, "Test not found.")
        return redirect('weekly_test_hub')

    # Check if already attempted
    if StudentTestAttempt.objects.filter(student=request.user, test=test).exists():
        messages.info(request, "You have already completed this test.")
        return redirect('weekly_test_hub')

    if request.method == 'POST':
        student_answers = {}
        score = 0
        total_marks = test.total_questions

        # Grading logic
        for i, q_item in enumerate(test.quiz_data, 1):
            q_key = f"question_{i}"
            student_choice = request.POST.get(q_key)
            student_answers[str(i)] = student_choice

            if student_choice == q_item.get('answer'):
                score += 1

        # Generate AI Feedback
        try:
            feedback = generate_feedback(
                topic=test.topic,
                score=score,
                total=total_marks,
                student_answers=student_answers,
                questions=test.quiz_data
            )
        except Exception as e:
            print(f"Feedback Generation Error: {e}")
            feedback = f"You scored {score}/{total_marks}. Keep practicing!"

        # Save Attempt
        attempt = StudentTestAttempt.objects.create(
            student=request.user,
            test=test,
            score=score,
            total_marks=total_marks,
            student_answers=student_answers,
            ai_feedback=feedback
        )

        messages.success(request, f"Test submitted! You scored {score}/{total_marks}. Check your detailed feedback below.")
        return redirect('test_result', attempt_id=attempt.id)

    context = {
        'test': test,
    }
    return render(request, 'quiz.html', context)


from django.http import FileResponse
import os

@login_required
def view_test_pdf(request, test_id):
    """
    Serves the test PDF file to be viewed in the browser.
    Ensures the file exists on disk to prevent crash.
    """
    try:
        test = TestDocument.objects.get(id=test_id)
        if not test.pdf_file:
            messages.error(request, "PDF path missing in database.")
            return redirect('weekly_test_hub')
        
        # Physical existence check
        if not os.path.exists(test.pdf_file.path):
            messages.error(request, f"Generated PDF file was not found on the server. Please contact admin to re-generate it.")
            return redirect('weekly_test_hub')
            
        return FileResponse(test.pdf_file.open('rb'), content_type='application/pdf')
    except TestDocument.DoesNotExist:
        messages.error(request, "Test not found.")
        return redirect('weekly_test_hub')
    except Exception as e:
        messages.error(request, f"Error accessing PDF: {e}")
        return redirect('weekly_test_hub')

@login_required
def weekly_timetable(request):
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    
    week_schedule = ScheduledDay.objects.filter(date__range=[week_start, week_end]).order_by('date')
    
    return render(request, 'weekly_timetable.html', {'week_schedule': week_schedule})

@login_required
def performance_dashboard(request):
    import json
    from django.db.models import Avg
    
    attempts = StudentTestAttempt.objects.filter(student=request.user).order_by('completed_at')
    
    # 1. Consistency Chart (Last 10)
    last_10 = attempts[max(0, attempts.count()-10):]
    quiz_dates = [a.completed_at.strftime('%m-%d') for a in last_10]
    quiz_scores = [round((a.score / a.total_marks * 100), 1) if a.total_marks > 0 else 0 for a in last_10]
    
    # 2. Topic Breakdown
    topic_data = attempts.values('test__topic').annotate(avg_score=Avg('score'), total=Avg('total_marks'))
    topic_labels = [d['test__topic'] for d in topic_data]
    topic_scores = [round((d['avg_score'] / d['total'] * 100), 1) if d['total'] > 0 else 0 for d in topic_data]
    
    # 3. Weekly Tests (Unified with attempts now)
    weekly_labels = [a.test.topic for a in last_10]
    weekly_scores = [a.score for a in last_10]

    context = {
        'quiz_dates': json.dumps(quiz_dates),
        'quiz_scores': json.dumps(quiz_scores),
        'topic_labels': json.dumps(topic_labels),
        'topic_scores': json.dumps(topic_scores),
        'weekly_labels': json.dumps(weekly_labels),
        'weekly_scores': json.dumps(weekly_scores),
    }
    return render(request, 'performance.html', context)


@login_required
def student_test_archive(request):
    """
    Displays all past tests taken by the student with scores, ranks, and PDF links.
    """
    profile = request.user.profile
    my_attempts = StudentTestAttempt.objects.filter(student=request.user).select_related('test').order_by('-completed_at')
    
    archive_data = []
    for attempt in my_attempts:
        test = attempt.test
        rank = "N/A"
        
        # Calculate rank within group for THIS SPECIFIC TEST
        if profile.group:
            group_attempts = StudentTestAttempt.objects.filter(
                test=test,
                student__profile__group=profile.group
            ).order_by('-score', 'completed_at')
            
            # Find my position in the sorted list
            for i, group_attempt in enumerate(group_attempts, 1):
                if group_attempt.student_id == request.user.id:
                    rank = i
                    break
        
        archive_data.append({
            'attempt': attempt,
            'test': test,
            'my_rank': rank
        })

    context = {
        'archive_data': archive_data,
        'profile': profile,
    }
    return render(request, 'student_test_archive.html', context)
