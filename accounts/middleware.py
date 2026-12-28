from workers.models import WorkerProfile
from django.shortcuts import redirect
from django.urls import reverse


class ApprovalRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        target = None
        if user.is_authenticated and not user.is_staff:
            if user.email_check_required:
                target = 'verify_email'
            elif user.approval_status != 'approved':
                target = 'waiting'
            elif user.photo_required and not user.profile_photo:
                target = 'upload_photo'
            elif (user.role == 'worker' and user.photo_required and not WorkerProfile.objects.filter(
                        user=user, min_wage__isnull=False, max_wage__isnull=False
                    ).exists()):
                target = 'edit_profile'
        if target and request.path not in [reverse(target), reverse('login'), reverse('logout')]:
            return redirect(target)
        return self.get_response(request)
