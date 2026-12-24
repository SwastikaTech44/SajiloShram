from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render, redirect

from jobs.models import Job

from .forms import RegisterForm, ProfilePhotoForm

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def dashboard(request):
    if request.user.role == 'worker':
        jobs = Job.objects.filter(worker=request.user)
    else:
        jobs = Job.objects.filter(employer=request.user)

    stats = jobs.aggregate(
        requested=Count('id', filter=Q(status=Job.Status.REQUESTED)),
        accepted=Count('id', filter=Q(status=Job.Status.ACCEPTED)),
        funded=Count('id', filter=Q(status=Job.Status.FUNDED)),
        work_done=Count('id', filter=Q(status=Job.Status.WORK_DONE)),
        completed=Count('id', filter=Q(status=Job.Status.COMPLETED)),
    )
    stats['active'] = stats['accepted'] + stats['funded'] + stats['work_done']
    return render(request, 'accounts/dashboard.html', {'stats': stats})

@login_required
def waiting(request):
    if request.user.approval_status == 'approved':
        return redirect('dashboard')
    return render(request, 'accounts/waiting.html')

@login_required
def upload_photo(request):
    form = ProfilePhotoForm(request.POST or None, request.FILES or None, instance=request.user)
    if form.is_valid():
        user = form.save()
        profile = getattr(user, 'worker_profile', None)
        if profile:
            profile.profile_photo = user.profile_photo
            profile.save(update_fields=['profile_photo'])
        return redirect('dashboard')
    return render(request, 'accounts/upload_photo.html', {'form': form})
