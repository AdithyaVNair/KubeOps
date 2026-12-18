from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import CurrentUserView, KubeOpsLoginView, UserListCreateView

urlpatterns = [
    path('login/', KubeOpsLoginView.as_view(), name='accounts-login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='accounts-token-refresh'),
    path('me/', CurrentUserView.as_view(), name='accounts-me'),
    path('users/', UserListCreateView.as_view(), name='accounts-users'),
]
