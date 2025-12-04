from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    QuestionViewSet, AnswerViewSet, QuestionLikeViewSet,
    ModerateQuestionView, DeleteQuestionView,
    ModerateAnswerView, DeleteAnswerView,
    CreateReportView, ListReportsView,
    ReportApproveView, ReportRejectView,
    NotificationListView,
)
from .admin_views import AdminStatsView
from users.admin_views import AdminUserListView
from .feed_views import HomeFeedView

router = DefaultRouter()
router.register(r'questions', QuestionViewSet, basename='questions')
router.register(r'answers', AnswerViewSet, basename='answers')
router.register(r'likes', QuestionLikeViewSet, basename='likes')

urlpatterns = router.urls + [
    # QUESTION MODERATION
    path('questions/<int:pk>/moderate/', ModerateQuestionView.as_view(), name='moderate_question'),
    path('questions/<int:pk>/delete/', DeleteQuestionView.as_view(), name='delete_question'),

    # ANSWER MODERATION
    path('answers/<int:pk>/moderate/', ModerateAnswerView.as_view(), name='moderate_answer'),
    path('answers/<int:pk>/delete/', DeleteAnswerView.as_view(), name='delete_answer'),

    # REPORTS
    path('reports/', ListReportsView.as_view(), name='list_reports'),
    path('reports/create/', CreateReportView.as_view(), name='create_report'),

    # REPORT ACTIONS
    path('reports/<int:pk>/approve/', ReportApproveView.as_view(), name='report_approve'),
    path('reports/<int:pk>/reject/', ReportRejectView.as_view(), name='report_reject'),

    path('notifications/', NotificationListView.as_view(), name='notifications'),        
    path('admin/stats/', AdminStatsView.as_view(), name='admin_stats'),
    path('admin/users/', AdminUserListView.as_view(), name='admin_users'),
    path('feed/', HomeFeedView.as_view(), name='home_feed'),
]
