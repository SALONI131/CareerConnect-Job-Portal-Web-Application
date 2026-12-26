
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from .forms import (
    CandidateRegistrationForm,
    EmployerRegistrationForm,
    CandidateProfileForm
)

from .models import CandidateProfile
from jobs.models import Company, Job
from applications.models import Application


def register_candidate(request):

    if request.method == 'POST':

        form = CandidateRegistrationForm(request.POST)

        if form.is_valid():

            user = form.save()

            CandidateProfile.objects.get_or_create(
                user=user
            )

            messages.success(
                request,
                'Registration successful. Please log in and complete your profile.'
            )

            return redirect('login')

    else:
        form = CandidateRegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


def register_employer(request):

    if request.method == 'POST':

        form = EmployerRegistrationForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)
            user.role = 'employer'
            user.save()

            Company.objects.create(
                owner=user,
                company_name=form.cleaned_data['company_name'],
                location=form.cleaned_data['location'],
                website=form.cleaned_data['website'],
                description=form.cleaned_data['description']
            )

            messages.success(
                request,
                'Employer registration successful.'
            )

            return redirect('login')

    else:
        form = EmployerRegistrationForm()

    return render(
        request,
        'accounts/employer_register.html',
        {'form': form}
    )


def user_login(request):

    error = None

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        else:
            error = 'Invalid username or password'

    return render(
        request,
        'accounts/login.html',
        {'error': error}
    )


def user_logout(request):

    if request.method == 'POST':
        logout(request)

    return redirect('home')


@login_required
def employer_dashboard(request):

    if request.user.role != 'employer':
        return redirect('home')

    try:
        company = request.user.company

    except Company.DoesNotExist:
        messages.error(
            request,
            'Company profile not found.'
        )
        return redirect('home')

    jobs = Job.objects.filter(
        company=company
    ).order_by('-created_at')

    applications = Application.objects.filter(
        job__company=company
    ).select_related(
        'candidate',
        'job'
    ).order_by('-applied_at')

    context = {
        'company': company,
        'jobs': jobs,
        'applications': applications,
        'total_jobs': jobs.count(),
        'active_jobs': jobs.filter(is_active=True).count(),
        'inactive_jobs': jobs.filter(is_active=False).count(),
        'total_applications': applications.count(),
        'pending_applications': applications.filter(
            status='pending'
        ).count(),
        'shortlisted_applications': applications.filter(
            status='shortlisted'
        ).count(),
    }

    return render(
        request,
        'accounts/employer_dashboard.html',
        context
    )


@login_required
def candidate_profile(request):

    if request.user.role != 'candidate':
        return redirect('home')

    profile, created = CandidateProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = CandidateProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Profile updated successfully.'
            )

            return redirect('candidate_profile')

    else:

        form = CandidateProfileForm(
            instance=profile
        )

    return render(
        request,
        'accounts/candidate_profile.html',
        {
            'form': form,
            'profile': profile
        }
    )
