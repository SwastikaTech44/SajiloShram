from django import forms
from django.core.files.uploadedfile import UploadedFile
from .models import WorkerProfile

NID_LENGTH = 10
MAX_PHOTO_MB = 2

class WorkerProfileForm(forms.ModelForm):
    class Meta:
        model = WorkerProfile
        fields = ('profile_photo', 'is_available', 'skills', 'min_wage', 'max_wage', 'municipality', 'ward_no')
        labels = {
            'is_available': 'Available for work',
            'min_wage': 'Lowest amount you accept for a job (Rs.)',
            'max_wage': 'Highest amount you charge for a job (Rs.)',
        }
        widgets = {
            'skills': forms.CheckboxSelectMultiple(),
            'profile_photo': forms.FileInput(attrs={'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['min_wage'].required = True
        self.fields['max_wage'].required = True

    def clean(self):
        data = super().clean()
        low, high = data.get('min_wage'), data.get('max_wage')
        if low and high and low > high:
            raise forms.ValidationError('The lowest amount cannot be more than the highest.')
        return data

    def clean_profile_photo(self):
        photo = self.cleaned_data.get('profile_photo')
        if photo and hasattr(photo, 'size') and photo.size > MAX_PHOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f"The photo must be smaller than {MAX_PHOTO_MB} MB.")
        return photo


class NIDSubmissionForm(forms.ModelForm):
    class Meta:
        model = WorkerProfile
        fields = ["nid_number", "nid_photo"]
        labels = {
            "nid_number": "NID number",
            "nid_photo": "NID photo",
        }
        widgets = {
            "nid_photo": forms.FileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["nid_number"].required = True
        self.fields["nid_photo"].required = True

    def clean_nid_number(self):
        raw = self.cleaned_data["nid_number"]
        digits = raw.replace("-", "").replace(" ", "")
        if not (digits.isascii() and digits.isdigit() and len(digits) == NID_LENGTH):
            raise forms.ValidationError(f"Enter a {NID_LENGTH}-digit NID number.")

        taken = (
            WorkerProfile.objects.filter(nid_number=digits)
            .exclude(pk=self.instance.pk)
            .exists()
        )
        if taken:
            raise forms.ValidationError("This NID number cannot be used. Please contact support.")
        return digits

    def clean_nid_photo(self):
        photo = self.cleaned_data["nid_photo"]
        if photo and photo.size > MAX_PHOTO_MB * 1024 * 1024:
            raise forms.ValidationError(f"The photo must be smaller than {MAX_PHOTO_MB} MB.")
        return photo