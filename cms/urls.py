from django.urls import path
from . import views

urlpatterns = [
    path('', views.cms_dashboard, name='cms_dashboard'),
    path('settings/', views.site_settings_edit, name='cms_settings_edit'),
    
    # Editorial Articles
    path('articles/', views.articles_list, name='cms_articles_list'),
    path('articles/new/', views.article_create, name='cms_article_create'),
    path('articles/<int:article_id>/edit/', views.article_edit, name='cms_article_edit'),

    # Modular Page Components
    path('components/', views.components_list, name='cms_components_list'),
    path('components/new/', views.component_create, name='cms_component_create'),
    path('components/<int:comp_id>/edit/', views.component_edit, name='cms_component_edit'),

    # Training Schedule Visual Cards & Modal Captions
    path('schedule-cards/', views.schedule_cards_list, name='cms_schedule_cards_list'),
    path('schedule-cards/<int:run_id>/edit/', views.schedule_card_edit, name='cms_schedule_card_edit'),
]
