from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.contrib.auth import get_user_model
from django.utils.timezone import now, timedelta

from .models import Question, Answer, QuestionLike, Report
from .permissions import IsModerator

User = get_user_model()

class AdminStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsModerator]

    def get(self, request):
        today = now().date()

        data = {
            # USERS
            "users_total": User.objects.count(),
            "moderators_total": User.objects.filter(is_moderator=True).count(),

            # QUESTIONS / ANSWERS
            "questions_total": Question.objects.count(),
            "answers_total": Answer.objects.count(),
            "hidden_questions": Question.objects.filter(is_hidden=True).count(),
            "hidden_answers": Answer.objects.filter(is_hidden=True).count(),

            # REPORTS
            "reports_new": Report.objects.filter(status="new").count(),
            "reports_reviewed": Report.objects.filter(status="reviewed").count(),
            "reports_rejected": Report.objects.filter(status="rejected").count(),

            # LIKES
            "likes_total": QuestionLike.objects.count(),

            # DAILY ACTIVITY
            "new_questions_today": Question.objects.filter(created_at__date=today).count(),
            "new_answers_today": Answer.objects.filter(created_at__date=today).count(),
            "active_users_today": User.objects.filter(
                last_login__date=today
            ).count(),
        }

        return Response(data)
