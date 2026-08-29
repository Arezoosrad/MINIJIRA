from django.contrib import admin
from django.urls import include, path

from debug_toolbar.toolbar import debug_toolbar_urls

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('apps.article.urls')),

    path('api/projects/', include('apps.projects.urls')),
    path('api/organizations/', include('apps.organizations.urls')),
    path('api/labels/', include('apps.labels.urls')),
    path('api/issue-types/', include('apps.issue_types.urls')),
    path('api/sprints/', include('apps.sprints.urls')),
    path('api/boards/', include('apps.boards.urls')),
    path('api/workflows/', include('apps.workflows.urls')),
    path('api/', include('apps.attachments.urls')),
    path('api/', include('apps.notifications.urls')),
    path('api/', include('apps.activity_logs.urls')),

    path('accounts/', include('apps.users.urls')),

    path(
        'api/token/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair',
    ),
    path(
        'api/token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh',
    ),

    path(
        'api/schema/',
        SpectacularAPIView.as_view(),
        name='schema',
    ),
    path(
        'api/schema/swagger-ui/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui',
    ),
    path(
        'api/schema/redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc',
    ),
]


urlpatterns += debug_toolbar_urls()
