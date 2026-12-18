from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from audit_logs.utils import log_audit_event
from .models import User
from .permissions import IsAdministrator, IsViewerOrAbove
from .serializers import (
    KubeOpsTokenObtainPairSerializer,
    UserCreateSerializer,
    UserSerializer,
)


class KubeOpsLoginView(TokenObtainPairView):
    permission_classes = (AllowAny,)
    serializer_class = KubeOpsTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            username = request.data.get('username', '')
            user = User.objects.filter(username=username).first()
            log_audit_event(
                user=user,
                action='AUTH_LOGIN',
                resource_type='accounts.User',
                resource_id=str(user.id) if user else '',
                status='SUCCESS',
                details={'username': username},
                request=request,
            )
        return response


class CurrentUserView(APIView):
    permission_classes = (IsViewerOrAbove,)

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all().order_by('-created_at')
    permission_classes = (IsAdministrator,)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return UserCreateSerializer
        return UserSerializer

    def perform_create(self, serializer):
        created_user = serializer.save()
        log_audit_event(
            user=self.request.user,
            action='USER_CREATED',
            resource_type='accounts.User',
            resource_id=str(created_user.id),
            status='SUCCESS',
            details={'created_username': created_user.username, 'role': created_user.role},
            request=self.request,
        )
