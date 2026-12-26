
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, FileResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.db.models import Q

from accounts.models import CandidateProfile
from jobs.models import Job, Company
from .models import Application


# Get the company belonging to the logged-in employer

def get_employer_company(user):

    if not user.is_authenticated:
        return None

    if user.role != 'employer':
        return None

    company = Company.objects.filter(
        owner_id=user.pk
    ).first()

    return company


# Apply for a Job

@login_required
def apply_job(request, job_id):

    job = get_object_or_404(Job, id=job_id)

    if request.method == 'POST':

        if Application.objects.filter(
            candidate=request.user,
            job=job
        ).exists():

            messages.warning(
                request,
                "You have already applied for this job."
            )

            return redirect('my_applications')

        resume = request.FILES.get('resume')

        cover_letter = request.POST.get(
            'cover_letter', ''
        ).strip()

        if not resume:

            messages.error(
                request,
                "Please upload your resume."
            )

            return redirect(
                'apply_job',
                job_id=job.id
            )

        try:
            with transaction.atomic():

                Application.objects.create(
                    candidate=request.user,
                    job=job,
                    resume=resume,
                    cover_letter=cover_letter
                )

            messages.success(
                request,
                "Your application has been submitted successfully."
            )

        except IntegrityError:

            messages.warning(
                request,
                "You have already applied for this job."
            )

        return redirect('my_applications')

    return render(
        request,
        'applications/apply_job.html',
        {'job': job}
    )


# View My Applications

@login_required
def my_applications(request):

    applications = Application.objects.filter(
        candidate=request.user
    ).select_related(
        'job',
        'job__company'
    ).order_by('-applied_at')

    return render(
        request,
        'applications/my_applications.html',
        {'applications': applications}
    )


# Candidate Dashboard

@login_required
def candidate_dashboard(request):

    applications = Application.objects.filter(
        candidate=request.user
    ).select_related(
        'job',
        'job__company'
    ).order_by('-applied_at')

    context = {
        'applications': applications,

        'total_applications': applications.count(),

        'pending_applications': applications.filter(
            status='pending'
        ).count(),

        'reviewed_applications': applications.filter(
            status='reviewed'
        ).count(),

        'shortlisted_applications': applications.filter(
            status='shortlisted'
        ).count(),

        'rejected_applications': applications.filter(
            status='rejected'
        ).count(),

        'selected_applications': applications.filter(
            status='selected'
        ).count(),
    }

    return render(
        request,
        'applications/candidate_dashboard.html',
        context
    )


# Employer Manage Applicants

@login_required
def employer_applicants(request):

    company = get_employer_company(request.user)

    if company is None:

        messages.error(
            request,
            "Company profile not found. Please check your employer account."
        )

        return redirect('home')

    applications = Application.objects.filter(
        job__company_id=company.id
    ).select_related(
        'candidate',
        'job',
        'job__company'
    ).order_by('-applied_at')

    total_applicants = applications.count()

    search_query = request.GET.get(
        'search', ''
    ).strip()

    selected_status = request.GET.get(
        'status', ''
    ).strip()

    if search_query:

        applications = applications.filter(
            Q(candidate__username__icontains=search_query) |
            Q(candidate__email__icontains=search_query)
        )

    valid_statuses = [
        'pending',
        'reviewed',
        'shortlisted',
        'rejected',
        'selected'
    ]

    if selected_status in valid_statuses:

        applications = applications.filter(
            status=selected_status
        )

    context = {
        'applications': applications,
        'total_applicants': total_applicants,
        'filtered_applicants': applications.count(),
        'search_query': search_query,
        'selected_status': selected_status,
    }

    return render(
        request,
        'applications/employer_applicants.html',
        context
    )


# Update Application Status

@login_required
def update_application_status(request, application_id):

    if request.method != 'POST':

        return redirect('employer_applicants')

    company = get_employer_company(request.user)

    if company is None:

        messages.error(
            request,
            "Company profile not found."
        )

        return redirect('home')

    application = get_object_or_404(
        Application,
        id=application_id,
        job__company_id=company.id
    )

    new_status = request.POST.get(
        'status', ''
    ).lower()

    valid_statuses = [
        'pending',
        'reviewed',
        'shortlisted',
        'rejected',
        'selected'
    ]

    if new_status in valid_statuses:

        application.status = new_status

        application.save(
            update_fields=['status']
        )

        messages.success(
            request,
            "Application status updated successfully."
        )

    else:

        messages.error(
            request,
            "Invalid application status."
        )

    return redirect('employer_applicants')


# View Applicant Profile

@login_required
def applicant_profile(request, application_id):

    company = get_employer_company(request.user)

    if company is None:

        messages.error(
            request,
            "Company profile not found."
        )

        return redirect('home')

    application = get_object_or_404(
        Application.objects.select_related(
            'candidate',
            'job',
            'job__company'
        ),
        id=application_id,
        job__company_id=company.id
    )

    candidate_profile, created = CandidateProfile.objects.get_or_create(
        user=application.candidate
    )

    context = {
        'application': application,
        'candidate_profile': candidate_profile
    }

    return render(
        request,
        'applications/applicant_profile.html',
        context
    )


# Download Applicant Resume

@login_required
def download_resume(request, application_id):

    company = get_employer_company(request.user)

    if company is None:

        messages.error(
            request,
            "Company profile not found."
        )

        return redirect('home')

    application = get_object_or_404(
        Application,
        id=application_id,
        job__company_id=company.id
    )

    if not application.resume:

        return HttpResponse(
            "Resume not uploaded."
        )

    filename = application.resume.name.split('/')[-1]

    return FileResponse(
        application.resume.open('rb'),
        as_attachment=True,
        filename=filename
    )
