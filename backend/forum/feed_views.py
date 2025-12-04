from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Count, Q
from django.core.paginator import Paginator

from .models import Question
from .serializers import QuestionSerializer


class HomeFeedView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        user = request.user
        filter_type = request.query_params.get("filter")
        search = request.query_params.get("search")
        page = int(request.query_params.get("page", 1))

        # --- БАЗОВЫЙ queryset ---
        queryset = Question.objects.annotate(
            likes_count_db=Count('likes')
        )

        # --- МОДЕРАЦИЯ ---
        if user.is_authenticated and getattr(user, "is_moderator", False):
            pass
        elif user.is_authenticated:
            queryset = queryset.filter(Q(is_hidden=False) | Q(author=user))
        else:
            queryset = queryset.filter(is_hidden=False)

        # --- ПОИСК ---
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(body__icontains=search)
            )

        # --- ФИЛЬТРЫ ---
        if filter_type == 'popular':
            queryset = queryset.order_by('-likes_count_db', '-created_at')

        elif filter_type == 'new':
            queryset = queryset.order_by('-created_at')

        elif filter_type == 'unanswered':
            queryset = queryset.filter(answers__isnull=True).order_by('-created_at')

        elif filter_type == 'my' and user.is_authenticated:
            queryset = queryset.filter(author=user).order_by('-created_at')

        else:
            queryset = queryset.order_by('-created_at')

        # --- ПАГИНАЦИЯ ---
        paginator = Paginator(queryset, 10)
        page_obj = paginator.get_page(page)

        serializer = QuestionSerializer(page_obj.object_list, many=True)

        return Response({
            "count": paginator.count,
            "total_pages": paginator.num_pages,
            "current_page": page,
            "results": serializer.data
        })
