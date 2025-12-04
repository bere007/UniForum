from rest_framework import viewsets, permissions, status, generics, serializers, filters 
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from .models import Question, Answer, QuestionLike, Report, Notification
from .serializers import (QuestionSerializer, AnswerSerializer, QuestionLikeSerializer,
                        ModerateQuestionSerializer, ModerateAnswerSerializer,
                        ReportSerializer, NotificationSerializer )
from django.db import IntegrityError
from .permissions import IsAuthorOrAdmin
from django.db import models
from .utils import notify
from django.db.models import Count, Q

class QuestionPagination(PageNumberPagination):
    page_size = 10  # 10 вопросов на странице
    page_size_query_param = 'page_size'
    max_page_size = 50

class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrAdmin]

    pagination_class = QuestionPagination

    filter_backends = [filters.SearchFilter]  # ⛔ ordering удалили!
    search_fields = ['title', 'body']

    def get_queryset(self):
        user = self.request.user

        # базовый
        queryset = Question.objects.annotate(
            likes_count_db=Count('likes')
        )

        # --- права ---
        if user.is_authenticated and user.is_moderator:
            pass
        elif user.is_authenticated:
            queryset = queryset.filter(
                Q(is_hidden=False) | Q(author=user)
            )
        else:
            queryset = queryset.filter(is_hidden=False)

        # --- фильтры ---
        filter_type = self.request.query_params.get('filter')

        if filter_type == 'popular':
            queryset = queryset.order_by('-likes_count_db', '-created_at')

        elif filter_type == 'new':
            queryset = queryset.order_by('-created_at')

        elif filter_type == 'unanswered':
            queryset = queryset.filter(answers__isnull=True)

        else:
            queryset = queryset.order_by('-created_at')  # default

        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)



class AnswerViewSet(viewsets.ModelViewSet):
    queryset = Answer.objects.all()
    serializer_class = AnswerSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrAdmin]

    def get_queryset(self):
        user = self.request.user

        # Модератор видит всё
        if user.is_authenticated and user.is_moderator:
            return Answer.objects.all().order_by('-created_at')

        # Автор видит свои скрытые ответы
        if user.is_authenticated:
            return Answer.objects.filter(
                models.Q(is_hidden=False) | models.Q(author=user)
            ).order_by('-created_at')

        # Гости → только публичные
        return Answer.objects.filter(is_hidden=False).order_by('-created_at')

    def perform_create(self, serializer):
        answer = serializer.save(author=self.request.user)
        question = answer.question

        # Уведомление автору вопроса
        if question.author != self.request.user:
            notify(
                question.author,
                f"Ваш вопрос '{question.title}' получил новый ответ."
            )


class QuestionLikeViewSet(viewsets.ModelViewSet):
    queryset = QuestionLike.objects.all().order_by('-created_at')
    serializer_class = QuestionLikeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        question_id = request.data.get("question")

        if not question_id:
            return Response({"detail": "question is required"}, status=status.HTTP_400_BAD_REQUEST)

        # получаем вопрос
        try:
            question = Question.objects.get(id=question_id)
        except Question.DoesNotExist:
            return Response({"detail": "question not found"}, status=404)

        # пытаемся создать лайк
        try:
            like = QuestionLike.objects.create(
                question_id=question_id,
                user=request.user
            )

            # уведомление автору вопроса
            if question.author != request.user:
                notify(
                    question.author,
                    f"Ваш вопрос '{question.title}' получил новый лайк ❤️"
                )

        except IntegrityError:
            # если уже лайкал — ничего не делаем
            return Response({"detail": "already liked"}, status=status.HTTP_200_OK)

        serializer = self.get_serializer(like)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class IsModerator(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_moderator

    
class ModerateQuestionView(generics.UpdateAPIView):
    queryset = Question.objects.all()
    serializer_class = ModerateQuestionSerializer
    permission_classes = [permissions.IsAuthenticated, IsModerator]

class ModerateAnswerView(generics.UpdateAPIView):
    queryset = Answer.objects.all()
    serializer_class = ModerateAnswerSerializer
    permission_classes = [permissions.IsAuthenticated, IsModerator]

class DeleteQuestionView(generics.DestroyAPIView):
    queryset = Question.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsModerator]

class DeleteAnswerView(generics.DestroyAPIView):
    queryset = Answer.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsModerator]


class CreateReportView(generics.CreateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    REPORT_THRESHOLD = 3

    def perform_create(self, serializer):
        report_type = self.request.data.get("report_type")
        question_id = self.request.data.get("question")
        answer_id = self.request.data.get("answer")

        # --- Блокировка двойного репорта ---
        if Report.objects.filter(
            reporter=self.request.user,
            report_type=report_type,
            question_id=question_id,
            answer_id=answer_id
        ).exists():
            raise serializers.ValidationError("Вы уже отправили жалобу на этот материал.")

        # --- Создаём жалобу ---
        report = serializer.save(reporter=self.request.user)

        # --- Уведомляем автора вопроса/ответа ---
        if report_type == "question" and report.question:
            if report.question.author != self.request.user:
                notify(
                    report.question.author,
                    f"На ваш вопрос '{report.question.title}' поступила жалоба."
                )

        if report_type == "answer" and report.answer:
            if report.answer.author != self.request.user:
                notify(
                    report.answer.author,
                    "На ваш ответ поступила жалоба."
                )

        # --- Считаем количество жалоб ---
        if report_type == "question":
            count = Report.objects.filter(report_type="question", question_id=question_id).count()

            if count >= self.REPORT_THRESHOLD:
                question = report.question
                question.is_hidden = True
                question.save()

                # Все жалобы → reviewed
                Report.objects.filter(question_id=question_id).update(status="reviewed")

                # уведомление автору вопроса
                notify(
                    question.author,
                    f"Ваш вопрос '{question.title}' был скрыт системой после нескольких жалоб."
                )

        elif report_type == "answer":
            count = Report.objects.filter(report_type="answer", answer_id=answer_id).count()

            if count >= self.REPORT_THRESHOLD:
                answer = report.answer

                if not hasattr(answer, "is_hidden"):
                    raise Exception("Добавь поле is_hidden в модель Answer!")

                answer.is_hidden = True
                answer.save()

                # Все жалобы → reviewed
                Report.objects.filter(answer_id=answer_id).update(status="reviewed")

                # уведомление автору ответа
                notify(
                    answer.author,
                    "Ваш ответ был автоматически скрыт системой после нескольких жалоб."
                )




class ListReportsView(generics.ListAPIView):
    queryset = Report.objects.all().order_by('-created_at')
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated, IsModerator]

class UpdateReportStatusView(generics.UpdateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated, IsModerator]

class ReportApproveView(generics.UpdateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated, IsModerator]

    def post(self, request, *args, **kwargs):
        report = self.get_object()

        if report.status != "new":
            return Response({"detail": "Жалоба уже обработана."}, status=400)

        # --- Скрываем вопрос ---
        if report.report_type == "question" and report.question:
            question = report.question
            question.is_hidden = True
            question.save()

            # Уведомляем автора вопроса
            notify(
                question.author,
                f"Ваш вопрос '{question.title}' был скрыт модератором после жалобы."
            )

        # --- Скрываем ответ ---
        if report.report_type == "answer" and report.answer:
            answer = report.answer

            if not hasattr(answer, "is_hidden"):
                return Response({"detail": "Модели Answer не хватает поля is_hidden!"}, status=500)

            answer.is_hidden = True
            answer.save()

            # Уведомляем автора ответа
            notify(
                answer.author,
                "Ваш ответ был скрыт модератором после жалобы."
            )

        # --- Меняем статус жалобы ---
        report.status = "reviewed"
        report.save()

        # Уведомляем автора жалобы
        notify(
            report.reporter,
            "Ваша жалоба была одобрена модератором."
        )

        return Response({"detail": "Жалоба одобрена. Контент скрыт."})

class ReportRejectView(generics.UpdateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated, IsModerator]

    def post(self, request, *args, **kwargs):
        report = self.get_object()

        if report.status != "new":
            return Response({"detail": "Жалоба уже обработана."}, status=400)

        report.status = "rejected"
        report.save()

        # уведомляем автора жалобы
        notify(
            report.reporter,
            "Ваша жалоба была отклонена модератором."
        )

        return Response({"detail": "Жалоба отклонена."})



REPORT_THRESHOLD = 3


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')


