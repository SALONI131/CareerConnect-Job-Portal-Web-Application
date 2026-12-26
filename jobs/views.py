
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q

from .models import Job, Company
from .forms import JobForm, CompanyForm


def home(request):

    jobs = Job.objects.filter(
        is_active=True
    ).select_related('company')

    search_query = request.GET.get('search', '').strip()
    location = request.GET.get('location', '').strip()
    job_type = request.GET.get('job_type', '').strip()
    company_name = request.GET.get('company', '').strip()

    if search_query:
        jobs = jobs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(skills_required__icontains=search_query)
        )

    if location:
        jobs = jobs.filter(
            location__icontains=location
        )

    if job_type:
        jobs = jobs.filter(
            job_type=job_type
        )

    if company_name:
        jobs = jobs.filter(
            company__company_name__icontains=company_name
        )

    jobs = jobs.order_by('-created_at')

    context = {
        'jobs': jobs,
        'search_query': search_query,
        'location': location,
        'selected_job_type': job_type,
        'company_name': company_name,
    }

    return render(
        request,
        'home.html',
        context
    )


def job_detail(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id,
        is_active=True
    )

    return render(
        request,
        'job_detail.html',
        {'job': job}
    )


@login_required
def company_profile(request):

    if request.user.role != 'employer':
        messages.error(
            request,
            'Access denied. Only employers can manage company profiles.'
        )
        return redirect('home')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if request.method == 'POST':

        form = CompanyForm(
            request.POST,
            instance=company
        )

        if form.is_valid():

            company = form.save(commit=False)
            company.owner = request.user
            company.save()

            messages.success(
                request,
                'Company profile saved successfully!'
            )

            return redirect('company_profile')

        else:
            messages.error(
                request,
                'Please correct the errors in the form.'
            )

    else:
        form = CompanyForm(
            instance=company
        )

    context = {
        'form': form,
        'company': company
    }

    return render(
        request,
        'company_profile.html',
        context
    )


@login_required
def employer_dashboard(request):

    if request.user.role != 'employer':
        messages.error(
            request,
            'Access denied.'
        )
        return redirect('home')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if not company:
        messages.error(
            request,
            'Company profile not found.'
        )
        return redirect('company_profile')

    jobs = Job.objects.filter(
        company=company
    ).order_by('-created_at')

    total_jobs = jobs.count()

    total_applications = sum(
        job.applications.count() for job in jobs
    )

    context = {
        'company': company,
        'jobs': jobs,
        'total_jobs': total_jobs,
        'total_applications': total_applications
    }

    return render(
        request,
        'employer_dashboard.html',
        context
    )


@login_required
def post_job(request):

    if request.user.role != 'employer':
        messages.error(
            request,
            'Only employers can post jobs.'
        )
        return redirect('home')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if not company:
        messages.error(
            request,
            'Please create your company profile first.'
        )
        return redirect('company_profile')

    if request.method == 'POST':

        form = JobForm(request.POST)

        if form.is_valid():

            job = form.save(commit=False)
            job.company = company
            job.save()

            messages.success(
                request,
                'Job posted successfully!'
            )

            return redirect('employer_dashboard')

    else:
        form = JobForm()

    return render(
        request,
        'post_job.html',
        {'form': form}
    )


@login_required
def edit_job(request, job_id):

    if request.user.role != 'employer':
        messages.error(
            request,
            'Access denied.'
        )
        return redirect('home')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if not company:
        messages.error(
            request,
            'Company profile not found.'
        )
        return redirect('company_profile')

    job = get_object_or_404(
        Job,
        id=job_id,
        company=company
    )

    if request.method == 'POST':

        form = JobForm(
            request.POST,
            instance=job
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Job updated successfully!'
            )

            return redirect('employer_dashboard')

    else:
        form = JobForm(
            instance=job
        )

    return render(
        request,
        'edit_job.html',
        {
            'form': form,
            'job': job
        }
    )


@login_required
@require_POST
def delete_job(request, job_id):

    if request.user.role != 'employer':
        messages.error(
            request,
            'Access denied.'
        )
        return redirect('home')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if not company:
        messages.error(
            request,
            'Company profile not found.'
        )
        return redirect('company_profile')

    job = get_object_or_404(
        Job,
        id=job_id,
        company=company
    )

    job.delete()

    messages.success(
        request,
        'Job deleted successfully!'
    )

    return redirect('employer_dashboard')
