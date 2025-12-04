from rest_framework import serializers
from .models import Question, Answer, QuestionLike, Report, Notification

class AnswerSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Answer
        fields = ['id', 'author', 'body', 'created_at', 'updated_at', 'question']


class QuestionSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    answers = AnswerSerializer(many=True, read_only=True)
    likes_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Question
        fields = [
            'id',
            'author',
            'title',
            'body',
            'created_at',
            'updated_at',
            'answers',
            'likes_count',
        ]


class QuestionLikeSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = QuestionLike
        fields = ['id', 'user', 'question', 'created_at']


class ModerateQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['is_hidden']


class ModerateAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['is_hidden']


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['id', 'reporter', 'report_type', 'question', 'answer', 'reason', 'status', 'created_at']
        read_only_fields = ['reporter', 'status', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'text', 'is_read', 'created_at']
