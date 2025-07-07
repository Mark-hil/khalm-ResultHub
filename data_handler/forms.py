from django import forms
from .models import UserData, TestResult
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


# Form to collect user data
class UserDataForm(forms.ModelForm):
    class Meta:
        model = UserData
        fields = ["name", "age", "sex", "user_class", "lab_serial"]


# Form to collect test results
class TestResultForm(forms.ModelForm):
    class Meta:
        model = TestResult
        fields = ["test_name", "result"]


# Form for user signup
class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
