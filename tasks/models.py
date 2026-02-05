import json
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class VideoTask(models.Model):
    """YouTube video tasks for users to watch and earn."""
    
    title = models.CharField(max_length=200)
    youtube_url = models.URLField()
    youtube_id = models.CharField(max_length=20, blank=True)
    min_watch_seconds = models.IntegerField(default=30)
    reward_points = models.DecimalField(max_digits=5, decimal_places=2)
    daily_limit = models.IntegerField(default=1)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'video_tasks'
    
    def __str__(self):
        return f"{self.title} - KES {self.reward_points}"
    
    def save(self, *args, **kwargs):
        # Extract YouTube ID from URL
        if self.youtube_url and not self.youtube_id:
            if 'youtu.be/' in self.youtube_url:
                self.youtube_id = self.youtube_url.split('youtu.be/')[-1].split('?')[0]
            elif 'youtube.com/watch?v=' in self.youtube_url:
                self.youtube_id = self.youtube_url.split('v=')[-1].split('&')[0]
        super().save(*args, **kwargs)
    
    def can_user_claim(self, user):
        """Check if user can claim reward for this video."""
        today = timezone.now().date()
        claims_today = VideoTaskCompletion.objects.filter(
            user=user,
            video=self,
            completed_at__date=today
        ).count()
        return claims_today < self.daily_limit


class VideoTaskCompletion(models.Model):
    """Track video task completions by users."""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='video_completions'
    )
    video = models.ForeignKey(
        VideoTask,
        on_delete=models.CASCADE,
        related_name='completions'
    )
    watch_duration = models.IntegerField(help_text="Seconds watched")
    reward_earned = models.DecimalField(max_digits=5, decimal_places=2)
    completed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'video_task_completions'
        ordering = ['-completed_at']
    
    def __str__(self):
        return f"{self.user.phone_number} - {self.video.title}"


class TriviaBooklet(models.Model):
    """Collection of trivia questions grouped as a booklet (max 15 questions, max 20 KES reward)."""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    total_reward = models.DecimalField(max_digits=5, decimal_places=2, help_text="Max KES 20.00")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'trivia_booklets'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - KES {self.total_reward}"
    
    def save(self, *args, **kwargs):
        """Validate reward doesn't exceed 20 KES."""
        if self.total_reward > 20:
            raise ValueError("Booklet reward cannot exceed KES 20.00")
        super().save(*args, **kwargs)
    
    def get_question_count(self):
        """Get number of questions in this booklet."""
        return BookletQuestion.objects.filter(booklet=self).count()


class BookletQuestion(models.Model):
    """Individual question within a booklet (max 15 per booklet)."""
    
    booklet = models.ForeignKey(
        TriviaBooklet,
        on_delete=models.CASCADE,
        related_name='questions'
    )
    question = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C')])
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'booklet_questions'
        ordering = ['order']
        unique_together = ['booklet', 'question']
    
    def __str__(self):
        return f"{self.booklet.name} - Q{self.order}: {self.question[:50]}"
    
    def save(self, *args, **kwargs):
        """Validate max 15 questions per booklet."""
        if not self.pk:  # Only check on creation
            count = BookletQuestion.objects.filter(booklet=self.booklet).count()
            if count >= 15:
                raise ValueError("Booklet cannot have more than 15 questions")
        super().save(*args, **kwargs)


class UserBooklet(models.Model):
    """Tracks user's progress through a booklet."""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='booklet_progress'
    )
    booklet = models.ForeignKey(
        TriviaBooklet,
        on_delete=models.CASCADE,
        related_name='user_progress'
    )
    date = models.DateField(auto_now_add=True)
    failed = models.IntegerField(default=0, help_text="Failed answers (exit at 4)")
    finished = models.BooleanField(default=False, help_text="Completed all questions")
    exited = models.BooleanField(default=False, help_text="Exited due to 4 failures")
    reward_credited = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_booklets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'date']),
        ]
    
    def __str__(self):
        return f"{self.user.phone_number} - {self.booklet.name} ({'Done' if self.finished else 'Active'})"
    
    def get_answered_count(self):
        """Get number of questions already answered."""
        return UserAnswer.objects.filter(user_booklet=self).count()
    
    def get_next_questions(self):
        """Get next 5 unanswered questions."""
        answered_count = self.get_answered_count()
        return BookletQuestion.objects.filter(
            booklet=self.booklet
        ).order_by('order')[answered_count:answered_count+5]
    
    def is_active(self):
        """Check if booklet is still playable."""
        return not (self.finished or self.exited)


class UserAnswer(models.Model):
    """Individual answer within a booklet attempt."""
    
    user_booklet = models.ForeignKey(
        UserBooklet,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    question = models.ForeignKey(
        BookletQuestion,
        on_delete=models.CASCADE,
        related_name='user_answers'
    )
    answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C')])
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_answers'
        ordering = ['created_at']
        unique_together = ['user_booklet', 'question']
    
    def __str__(self):
        return f"{self.user_booklet.user.phone_number} - Q{self.question.order}: {'✓' if self.is_correct else '✗'}"
