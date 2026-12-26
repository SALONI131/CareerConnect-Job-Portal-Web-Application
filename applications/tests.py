
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from jobs.models import Company, Job
from .models import Application


class ApplicationWorkflowTests(TestCase):

    def setUp(self):

        self.employer = User.objects.create_user(
            username='test_employer',
            email='employer@example.com',
            password='TestPassword123!',
            role='employer'
        )

        self.candidate = User.objects.create_user(
            username='test_candidate',
            email='candidate@example.com',
            password='TestPassword123!',
            role='candidate'
        )

        self.company = Company.objects.create(
            owner=self.employer,
            company_name='Test Company',
            location='Pune',
            website='https://example.com',
            description='Test company'
        )

        self.job = self.create_job(
            self.company,
            'Python Developer'
        )

    def create_job(self, company, title):

        return Job.objects.create(
            company=company,
            title=title,
            description='Python development role',
            skills_required='Python, Django, SQL',
            location='Pune',
            job_type='full_time',
            salary=300000
        )

    def create_application(self, job, status='pending'):

        return Application.objects.create(
            candidate=self.candidate,
            job=job,
            resume='resumes/test_resume.pdf',
            status=status
        )

    def test_candidate_dashboard_statistics(self):

        self.create_application(self.job, 'pending')

        second_job = self.create_job(
            self.company,
            'Django Developer'
        )

        self.create_application(
            second_job,
            'shortlisted'
        )

        self.client.force_login(self.candidate)

        response = self.client.get(
            reverse('candidate_dashboard')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_applications'], 2)
        self.assertEqual(response.context['pending_applications'], 1)
        self.assertEqual(response.context['shortlisted_applications'], 1)
        self.assertEqual(response.context['reviewed_applications'], 0)

    def test_duplicate_job_application_prevented(self):

        self.create_application(self.job)

        self.client.force_login(self.candidate)

        response = self.client.post(
            reverse('apply_job', args=[self.job.id]),
            {'cover_letter': 'Duplicate application'}
        )

        self.assertRedirects(
            response,
            reverse('my_applications')
        )

        self.assertEqual(
            Application.objects.filter(
                candidate=self.candidate,
                job=self.job
            ).count(),
            1
        )

    def test_employer_can_view_own_applicants(self):

        self.create_application(self.job)

        self.client.force_login(self.employer)

        response = self.client.get(
            reverse('employer_applicants')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['total_applicants'],
            1
        )

    def test_employer_can_update_application_status(self):

        application = self.create_application(self.job)

        self.client.force_login(self.employer)

        response = self.client.post(
            reverse(
                'update_application_status',
                args=[application.id]
            ),
            {'status': 'shortlisted'}
        )

        self.assertRedirects(
            response,
            reverse('employer_applicants')
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'shortlisted'
        )

    def test_candidate_cannot_access_employer_applicants(self):

        self.client.force_login(self.candidate)

        response = self.client.get(
            reverse('employer_applicants')
        )

        self.assertRedirects(
            response,
            reverse('home')
        )

    def test_employer_cannot_update_another_company_application(self):

        application = self.create_application(self.job)

        another_employer = User.objects.create_user(
            username='another_employer',
            email='another@example.com',
            password='TestPassword123!',
            role='employer'
        )

        Company.objects.create(
            owner=another_employer,
            company_name='Another Company',
            location='Mumbai'
        )

        self.client.force_login(another_employer)

        response = self.client.post(
            reverse(
                'update_application_status',
                args=[application.id]
            ),
            {'status': 'selected'}
        )

        self.assertEqual(response.status_code, 404)

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'pending'
        )
