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
        return self.get_response(request)