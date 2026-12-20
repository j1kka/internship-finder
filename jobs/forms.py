from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("university", "year_of_study", "skills")
        widgets = {"skills": forms.TextInput(attrs={"placeholder": "Python, Django, SQL"})}

    def clean_year_of_study(self):
        year = self.cleaned_data.get("year_of_study")
        if year is not None and not 1 <= year <= 6:
            raise forms.ValidationError("Year of study must be from 1 to 6.")
        return year
