from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from jobs.models import Job

from .forms import RegisterForm

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def dashboard(request):
    pending_requests = 0
    if request.user.role == 'worker':
        pending_requests = Job.objects.filter(
            worker=request.user,
            status=Job.Status.REQUESTED,
        ).count()
    return render(request, 'accounts/dashboard.html', {'pending_requests': pending_requests})