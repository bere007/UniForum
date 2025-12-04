from rest_framework import serializers
from django.contrib.auth import get_user_model
from forum.models import Question, Answer, Report

User = get_user_model()

class AdminUserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    questions_count = serializers.SerializerMethodField()
    answers_count = serializers.SerializerMethodField()
    reports_sent = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "role",
            "questions_count",
            "answers_count",
            "reports_sent",
        ]

    def get_role(self, obj):
        return "moderator" if obj.is_moderator else "user"

    def get_questions_count(self, obj):
        return obj.questions.count()

    def get_answers_count(self, obj):
        return obj.answers.count()

    def get_reports_sent(self, obj):
        return obj.reports.count()
