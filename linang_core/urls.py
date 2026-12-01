from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Built-in Django Admin
    path('admin/', admin.site.urls),

    # User Authentication
    path('accounts/login/', auth_views.LoginView.as_view(template_name='portal/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='portal_home'), name='logout'),

    # Public Portal
    path('', include('portal.urls')),

    # Program Monitoring & Control Center
    path('control-center/', include('monitoring.urls')),

    # Dedicated CMS (Superusers only)
    path('cms/', include('cms.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
