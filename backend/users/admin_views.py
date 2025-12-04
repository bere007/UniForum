from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from forum.permissions import IsModerator
from django.contrib.auth import get_user_model
from .admin_serializers import AdminUserSerializer

User = get_user_model()

class AdminUserListView(ListAPIView):
    queryset = User.objects.all().order_by('-id')
    serializer_class = AdminUserSerializer
    permission_classes = [IsAuthenticated, IsModerator]
