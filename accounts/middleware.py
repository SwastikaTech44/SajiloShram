from django.shortcuts import redirect
from django.urls import reverse


class ApprovalRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if (user.is_authenticated
                and not user.is_staff
                and user.approval_status != 'approved'):
            allowed = [reverse('waiting'), reverse('login'), reverse('logout')]
            if request.path not in allowed:
                return redirect('waiting')
                
        if (user.is_authenticated
                and user.approval_status == 'approved'
                and user.photo_required
                and not user.profile_photo):
            if request.path not in [reverse('upload_photo'), reverse('logout')]:
                return redirect('upload_photo')

        return self.get_response(request)