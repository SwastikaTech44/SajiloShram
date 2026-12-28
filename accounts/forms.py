from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from workers.models import WorkerProfile
from .models import User

NID_LENGTH = 10
MAX_PHOTO_MB = 2

class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'phone', 'role', 'nid_number', 'nid_photo')
        labels = {'nid_number': 'NID number', 'nid_photo': 'NID photo'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('email', 'nid_number', 'nid_photo'):
            self.fields[name].required = True

    def save(self, commit=True):
        self.instance.approval_status = User.ApprovalStatus.PENDING
        self.instance.photo_required = True
        self.instance.email_check_required = True
        return super().save(commit)

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean_nid_number(self):
        raw = self.cleaned_data['nid_number']
        digits = raw.replace('-', '').replace(' ', '')
        if not (digits.isascii() and digits.isdigit() and len(digits) == NID_LENGTH):
            raise forms.ValidationError(f'Enter a {NID_LENGTH}-digit NID number.')
        if (User.objects.filter(nid_number=digits).exists()
                or WorkerProfile.objects.filter(nid_number=digits).exists()):
            raise forms.ValidationError('This NID number cannot be used.')
        return digits

    def clean_nid_photo(self):
        photo = self.cleaned_data['nid_photo']
        if photo.size > MAX_PHOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f'The photo must be smaller than {MAX_PHOTO_MB} MB.')
        return photo


class RoleLoginForm(AuthenticationForm):
    role = forms.ChoiceField(
        choices=User.Role.choices,
        widget=forms.RadioSelect,
        label='Login as',
    )

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.role != self.cleaned_data.get('role'):
            raise forms.ValidationError(
                'This account is not registered for the selected role.'
            )
            
class ProfilePhotoForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('profile_photo', 'bio')
        labels = {'bio': 'About you (optional)'}
        widgets = {'profile_photo': forms.FileInput(attrs={'accept': 'image/*'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profile_photo'].required = self.instance.photo_required
        if self.instance.role != User.Role.EMPLOYER:
            del self.fields['bio']

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if photo and photo.size > MAX_PHOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f'The photo must be smaller than {MAX_PHOTO_MB} MB.')
        return photo