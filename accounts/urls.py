
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_candidate, name='register'),

    path('register/employer/', views.register_employer, name='register_employer'),

    path('login/', views.user_login, name='login'),

    path('logout/', views.user_logout, name='logout'),

    path('employer-dashboard/', views.employer_dashboard, name='employer_dashboard'),

    path('candidate-profile/', views.candidate_profile, name='candidate_profile'),
]
