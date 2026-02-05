from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from accounts.decorators import activation_required
from .models import VideoTask, VideoTaskCompletion, TriviaBooklet, BookletQuestion, UserBooklet, UserAnswer
from wallet.models import Wallet


@login_required
@activation_required
def video_tasks_view(request):
    """Display available video tasks."""
    videos = VideoTask.objects.filter(active=True)
    
    # Check which videos user can still claim today
    for video in videos:
        video.can_claim = video.can_user_claim(request.user)
    
    context = {
        'videos': videos,
        'daily_limit': settings.DAILY_VIDEO_LIMIT
    }
    return render(request, 'tasks/videos.html', context)


@login_required
@activation_required
def claim_video_reward(request, video_id):
    """Claim reward for watching a video."""
    video = get_object_or_404(VideoTask, id=video_id, active=True)
    
    if request.method == 'POST':
        watch_duration = int(request.POST.get('watch_duration', 0))
        
        # Validate watch duration
        if watch_duration < video.min_watch_seconds:
            messages.error(request, f'You must watch at least {video.min_watch_seconds} seconds.')
            return redirect('tasks:videos')
        
        # Check daily limit
        if not video.can_user_claim(request.user):
            messages.error(request, 'You have reached the daily limit for this video.')
            return redirect('tasks:videos')
        
        # Create completion record
        completion = VideoTaskCompletion.objects.create(
            user=request.user,
            video=video,
            watch_duration=watch_duration,
            reward_earned=video.reward_points
        )
        
        # Add reward to wallet
        wallet = Wallet.objects.get(user=request.user)
        wallet.add_funds(
            video.reward_points,
            'VIDEO',
            reference_id=str(completion.id)
        )
        
        messages.success(request, f'Congratulations! You earned KES {video.reward_points}!')
        return redirect('tasks:videos')
    
    return redirect('tasks:videos')


@login_required
@activation_required
def trivia_lobby(request):
    """Show available trivia tasks for user to choose from."""
    from django.utils import timezone
    today = timezone.now().date()
    
    # Check daily limit
    used_today = UserBooklet.objects.filter(user=request.user, date=today).count()
    
    if used_today >= 2:
        return render(request, 'tasks/trivia_limit.html', {
            'booklets_used': used_today
        })
    
    # Get all active booklets
    booklets = TriviaBooklet.objects.filter(active=True)
    
    # Get booklets already used today
    used_booklet_ids = UserBooklet.objects.filter(
        user=request.user,
        date=today
    ).values_list('booklet_id', flat=True)
    
    context = {
        'booklets': booklets,
        'remaining': 2 - used_today,
        'used_booklet_ids': list(used_booklet_ids)
    }
    return render(request, 'tasks/trivia_lobby.html', context)


@login_required
@activation_required
def start_booklet(request, booklet_id):
    """Start a specific booklet."""
    from django.utils import timezone
    today = timezone.now().date()
    
    # Check daily limit
    used_today = UserBooklet.objects.filter(user=request.user, date=today).count()
    if used_today >= 2:
        messages.error(request, '⏰ Daily limit reached! Come back tomorrow.')
        return redirect('tasks:trivia_lobby')
    
    # Get booklet
    booklet = get_object_or_404(TriviaBooklet, id=booklet_id, active=True)
    
    # Check if already used today
    if UserBooklet.objects.filter(user=request.user, booklet=booklet, date=today).exists():
        messages.error(request, '❌ You already completed this task today!')
        return redirect('tasks:trivia_lobby')
    
    # Create UserBooklet
    user_booklet = UserBooklet.objects.create(user=request.user, booklet=booklet)
    messages.success(request, f'🎯 Started: {booklet.name}')
    
    return redirect('tasks:trivia_view')


@login_required
@activation_required
def trivia_view(request):
    """Display active task questions and track progress."""
    from django.utils import timezone
    today = timezone.now().date()
    
    # Check if user has active booklet
    active_booklet = UserBooklet.objects.filter(
        user=request.user,
        date=today,
        finished=False,
        exited=False
    ).first()
    
    # If no active booklet, redirect to lobby
    if not active_booklet:
        return redirect('tasks:trivia_lobby')
    
    # Get next 5 questions
    questions = active_booklet.get_next_questions()
    answered_count = active_booklet.get_answered_count()
    total_questions = active_booklet.booklet.questions.count()
    
    context = {
        'booklet': active_booklet,
        'questions': questions,
        'answered_count': answered_count,
        'total_questions': total_questions,
        'reward': active_booklet.booklet.total_reward,
        'can_exit': answered_count >= total_questions,
    }
    return render(request, 'tasks/trivia.html', context)


@login_required
@activation_required
def answer_trivia(request, question_id):
    """Submit answer to booklet question."""
    today = timezone.now().date()
    
    # Get active booklet
    user_booklet = UserBooklet.objects.filter(
        user=request.user,
        date=today,
        finished=False,
        exited=False
    ).first()
    
    if not user_booklet:
        messages.error(request, 'No active trivia task.')
        return redirect('tasks:trivia')
    
    # Get question
    question = get_object_or_404(BookletQuestion, id=question_id, booklet=user_booklet.booklet)
    
    # Check if already answered
    if UserAnswer.objects.filter(user_booklet=user_booklet, question=question).exists():
        messages.warning(request, 'You already answered this question.')
        return redirect('tasks:trivia')
    
    if request.method == 'POST':
        answer = request.POST.get('answer', '').upper()
        
        if answer not in ['A', 'B', 'C']:
            messages.error(request, 'Invalid answer.')
            return redirect('tasks:trivia')
        
        is_correct = answer == question.correct_answer
        
        # Record answer
        UserAnswer.objects.create(
            user_booklet=user_booklet,
            question=question,
            answer=answer,
            is_correct=is_correct
        )
        
        # Update booklet fail count
        if not is_correct:
            user_booklet.failed += 1
            
            # Exit if 4 failures
            if user_booklet.failed >= 4:
                user_booklet.exited = True
                user_booklet.save()
                messages.error(request, '❌ You reached 4 wrong answers. Task ended - no reward.')
                return redirect('tasks:trivia_lobby')
        
        user_booklet.save()
        
        # Check if finished (answered all questions)
        answered = user_booklet.get_answered_count()
        total = user_booklet.booklet.questions.count()
        
        if answered >= total and not user_booklet.exited:
            # Credit reward
            user_booklet.finished = True
            user_booklet.reward_credited = True
            user_booklet.save()
            
            # Add funds
            wallet = Wallet.objects.get(user=request.user)
            wallet.add_funds(
                user_booklet.booklet.total_reward,
                'TRIVIA_BOOKLET',
                reference_id=str(user_booklet.id)
            )
            
            messages.success(
                request,
                f'🎉 Task completed! You earned KES {user_booklet.booklet.total_reward}'
            )
        else:
            if is_correct:
                messages.success(request, '✅ Correct!')
            else:
                messages.warning(request, f'❌ Wrong! ({user_booklet.failed}/4 strikes)')
        
        return redirect('tasks:trivia_view')
    
    return redirect('tasks:trivia_view')


def assign_booklet(user):
    """Assign next available booklet to user (max 2 per day)."""
    today = timezone.now().date()
    
    # Get booklets already taken today
    taken_booklet_ids = UserBooklet.objects.filter(
        user=user,
        date=today
    ).values_list('booklet_id', flat=True)
    
    # Get random active booklet not taken today
    booklet = TriviaBooklet.objects.filter(
        active=True
    ).exclude(
        id__in=taken_booklet_ids
    ).order_by('?').first()
    
    if not booklet:
        return None
    
    return UserBooklet.objects.create(user=user, booklet=booklet)
