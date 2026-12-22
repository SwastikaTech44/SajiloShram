from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'phone', 'role')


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