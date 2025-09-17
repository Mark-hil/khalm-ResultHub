import csv
import io
from django import forms
from .models import UserData, TestResult
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


# Base form for user data
class BaseUserDataForm(forms.ModelForm):
    class Meta:
        model = UserData
        fields = ["name", "age", "sex", "user_class", "lab_serial", "report_date", "collection_date"]
        widgets = {
            'report_date': forms.DateInput(attrs={'type': 'date'}),
            'collection_date': forms.DateInput(attrs={'type': 'date'}),
        }

# Form to add new user
class AddUserDataForm(BaseUserDataForm):
    class Meta(BaseUserDataForm.Meta):
        fields = ["name", "age", "sex", "user_class", "lab_serial", "collection_date"]
        widgets = {
            'collection_date': forms.DateInput(attrs={'type': 'date'}),
        }

# Form to update existing user
class UpdateUserDataForm(BaseUserDataForm):
    class Meta(BaseUserDataForm.Meta):
        fields = ["name", "age", "sex", "user_class", "lab_serial", "report_date", "collection_date"]
        widgets = {
            'report_date': forms.DateInput(attrs={'type': 'date', 'required': 'required'}),
            'collection_date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['report_date'].required = True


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
        fields = ("username", "email", "password1", "password2")
        help_texts = {
            'username': None,
        }


class CSVImportForm(forms.Form):
    csv_file = forms.FileField(label='CSV File', help_text='Upload a CSV file with user data')
    
    def clean_csv_file(self):
        csv_file = self.cleaned_data['csv_file']
        if not csv_file.name.endswith('.csv'):
            raise ValidationError('File is not a CSV file')
        
        # Read and validate the CSV file
        try:
            # Read the file as text
            csv_text = csv_file.read().decode('utf-8')
            # Create a file-like object for csv.reader
            csv_io = io.StringIO(csv_text)
            # Read the CSV data
            csv_reader = csv.DictReader(csv_io)
            
            # Check required fields
            required_fields = ['name', 'age', 'sex', 'user_class', 'lab_serial']
            if not all(field in csv_reader.fieldnames for field in required_fields):
                raise ValidationError(f'CSV must contain these columns: {", ".join(required_fields)}')
                
            # Reset file pointer for later processing
            csv_file.seek(0)
            return csv_file
            
        except Exception as e:
            raise ValidationError(f'Error reading CSV file: {str(e)}')
