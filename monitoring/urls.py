from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('runs/', views.program_runs_list, name='monitoring_runs_list'),
    path('runs/new/', views.program_run_create, name='monitoring_run_create'),
    path('runs/<int:run_id>/edit/', views.program_run_edit, name='monitoring_run_edit'),
    path('runs/<int:run_id>/delete/', views.program_run_delete, name='monitoring_run_delete'),
    path('participants/', views.participants_list, name='monitoring_participants_list'),
    path('participants/new/', views.participant_create, name='monitoring_participant_create'),
    path('participants/<int:participant_id>/edit/', views.participant_edit, name='monitoring_participant_edit'),
    path('participants/<int:participant_id>/delete/', views.participant_delete, name='monitoring_participant_delete'),

    # Hub 3: Assessment, Ratings & Impact Analytics
    path('analytics/', views.analytics_hub, name='monitoring_analytics_hub'),
    path('feedback/new/', views.feedback_create, name='monitoring_feedback_create'),
    path('feedback/<int:fb_id>/edit/', views.feedback_edit, name='monitoring_feedback_edit'),
    path('feedback/<int:fb_id>/delete/', views.feedback_delete, name='monitoring_feedback_delete'),

    # Hub 4: Finance, Budget & Logistics Workspace
    path('finance/', views.finance_hub, name='monitoring_finance_hub'),
    path('finance/expense/new/', views.expense_create, name='monitoring_expense_create'),
    path('finance/expense/<int:exp_id>/edit/', views.expense_edit, name='monitoring_expense_edit'),
    path('finance/expense/<int:exp_id>/delete/', views.expense_delete, name='monitoring_expense_delete'),

    # Logistics CRUD
    path('finance/logistics/new/', views.logistics_create, name='monitoring_logistics_create'),
    path('finance/logistics/<int:item_id>/edit/', views.logistics_edit, name='monitoring_logistics_edit'),
    path('finance/logistics/<int:item_id>/delete/', views.logistics_delete, name='monitoring_logistics_delete'),
]



