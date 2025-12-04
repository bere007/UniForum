from django.db import models
from django.conf import settings

class Question(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='questions')
    title = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_hidden = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    @property
    def likes_count(self):
        return self.likes.count()


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='answers')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_hidden = models.BooleanField(default=False) 

    def __str__(self):
        return f"Answer to: {self.question.title}"


class QuestionLike(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='question_likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # один пользователь может лайкнуть вопрос только один раз
        unique_together = ('question', 'user')

    def __str__(self):
        return f"{self.user} ♥ {self.question}"


class Report(models.Model):
    REPORT_TYPES = (
        ('question', 'Question'),
        ('answer', 'Answer'),
    )

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='reports'
    )

    report_type = models.CharField(max_length=10, choices=REPORT_TYPES)
    question = models.ForeignKey(
        Question, related_name='reports', on_delete=models.CASCADE, null=True, blank=True
    )
    answer = models.ForeignKey(
        Answer, related_name='reports', on_delete=models.CASCADE, null=True, blank=True
    )

    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    STATUS = (
        ('new', 'New'),
        ('reviewed', 'Reviewed'),
        ('rejected', 'Rejected'),
    )
    status = models.CharField(max_length=10, choices=STATUS, default='new')

    def __str__(self):
        return f"Report by {self.reporter} ({self.report_type})"


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    text = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}"
