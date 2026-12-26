
from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('job/<int:job_id>/', views.job_detail, name='job_detail'),

    path('employer/dashboard/', views.employer_dashboard, name='employer_dashboard'),

    path('employer/company-profile/', views.company_profile, name='company_profile'),

    path('post-job/', views.post_job, name='post_job'),

    path('edit-job/<int:job_id>/', views.edit_job, name='edit_job'),

    path('delete-job/<int:job_id>/', views.delete_job, name='delete_job'),

    path('applications/', include('applications.urls')),
]
