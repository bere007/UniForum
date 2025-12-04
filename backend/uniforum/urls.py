from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from users.views import RegisterView, LoginView, ProfileView, ProfileUpdateView

urlpatterns = [
    path('admin/', admin.site.urls),

    # 🔹 Auth endpoints
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/login/', LoginView.as_view(), name='login'),  # ✅ твой LoginView
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/profile/', ProfileView.as_view(), name='profile'),
    path('api/auth/profile/update/', ProfileUpdateView.as_view(), name='profile_update'),

    # 🔹 Forum
    path('api/forum/', include('forum.urls')),
]
