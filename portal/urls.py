from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='portal_home'),
    path('about/', views.about, name='portal_about'),
    path('programs/', views.programs, name='portal_programs'),
    path('resources/', views.resources, name='portal_resources'),
]
