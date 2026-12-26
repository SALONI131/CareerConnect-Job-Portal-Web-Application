
from django.urls import path
from . import views

urlpatterns = [
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),

    path('my-applications/', views.my_applications, name='my_applications'),

    path('dashboard/', views.candidate_dashboard, name='candidate_dashboard'),

    path('employer/applicants/', views.employer_applicants, name='employer_applicants'),

    path(
        'employer/applicant/<int:application_id>/',
        views.applicant_profile,
        name='applicant_profile'
    ),

    path(
        'employer/update-status/<int:application_id>/',
        views.update_application_status,
        name='update_application_status'
    ),

    path(
        'employer/download-resume/<int:application_id>/',
        views.download_resume,
        name='download_resume'
    ),
]
