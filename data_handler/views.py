from typing import Counter
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_GET
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string
from weasyprint import HTML
import logging
import csv
import io
import os
from django.conf import settings
from .models import UserData, TestResult
from .forms import AddUserDataForm, UpdateUserDataForm, TestResultForm, SignUpForm, CSVImportForm
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# About page view
@require_GET
def health_check(request):
    """Health check endpoint for monitoring"""
    return JsonResponse({"status": "ok", "service": "khalm_data_system"}, status=200)

def about(request):
    return render(request, 'data_handler/about.html')

# Contact page view
def contact(request):
    return render(request, 'data_handler/contact.html')


# Display the list of users with class filtering
def user_data_list(request):
    # Get all unique classes for the filter dropdown
    all_classes = UserData.objects.values_list('user_class', flat=True).distinct().order_by('user_class')
    
    # Filter users by class if specified
    selected_class = request.GET.get('class')
    users = UserData.objects.all()
    
    if selected_class:
        users = users.filter(user_class=selected_class)
    
    return render(request, "data_handler/user_data_list.html", {
        "users": users,
        "all_classes": all_classes,
        "selected_class": selected_class
    })


# View the details of a specific user
def user_detail(request, user_id):
    user = get_object_or_404(UserData, id=user_id)
    return render(request, "data_handler/user_detail.html", {"user": user})


# Collect user data and test results
def collect_user_data(request):
    if request.method == "POST":
        user_form = AddUserDataForm(request.POST)

        if user_form.is_valid():
            user = user_form.save()

            # Get test results dynamically from POST request
            test_names = request.POST.getlist("test_name[]")
            results = request.POST.getlist("result[]")

            # Save each test result
            for test_name, result in zip(test_names, results):
                if test_name and result:  # Ensure fields are not empty
                    TestResult.objects.create(
                        user=user, test_name=test_name, result=result
                    )

            return redirect("user_data_list")
    else:
        user_form = AddUserDataForm()

    return render(
        request, "data_handler/collect_user_data.html", {"user_form": user_form}
    )


# Add test results for a specific user
def add_test_results(request, user_id):
    user = get_object_or_404(UserData, id=user_id)

    if request.method == "POST":
        form = TestResultForm(request.POST)
        if form.is_valid():
            test_result = form.save(commit=False)
            test_result.user = user
            test_result.save()
            return redirect("choose_transmission", user_id=user.id)
    else:
        form = TestResultForm()

    return render(
        request, "data_handler/add_test_results.html", {"form": form, "user": user}
    )


# Choose transmission method
def choose_transmission(request, user_id):
    return render(
        request, "data_handler/choose_transmission.html", {"user_id": user_id}
    )


# Generate a PDF report for a specific user
def generate_pdf(request, user_id):
    user = get_object_or_404(UserData, id=user_id)
    test_results = TestResult.objects.filter(user=user)
    
    # Get absolute paths to static files
    logo_path = os.path.join(settings.STATIC_ROOT, 'images', 'logos.png')
    letterhead_path = os.path.join(settings.STATIC_ROOT, 'images', 'letterhead.jpg')
    
    # Convert to file:// URLs for WeasyPrint
    logo_url = f'file://{logo_path}'
    letterhead_url = f'file://{letterhead_path}'
    
    # Debug logging
    logger = logging.getLogger(__name__)
    logger.info(f"Logo path: {logo_path}")
    logger.info(f"Letterhead path: {letterhead_path}")
    
    html_content = render_to_string(
        "data_handler/report_template.html",
        {
            "user": user, 
            "test_results": test_results, 
            "letterhead_url": letterhead_url,
            "logo_url": logo_url
        },
    )

    pdf_file = HTML(string=html_content).write_pdf()
    response = HttpResponse(pdf_file, content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="lab_report.pdf"'
    return response

# View all reports in the browser (HTML)
@login_required
def view_all_reports(request):
    users = UserData.objects.all().prefetch_related('test_results')
    return render(request, "data_handler/view_all_reports.html", {"users": users})

# Export all reports as PDF
@login_required
def export_all_reports_pdf(request):
    users = UserData.objects.all()
    logo_url = request.build_absolute_uri("/static/images/logos.png")

    html_content = render_to_string(
        "data_handler/export_all_reports_pdf.html",
        {"users": users},
    )

    pdf_file = HTML(string=html_content).write_pdf()

    response = HttpResponse(pdf_file, content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="exported_reports.pdf"'
    return response

# Export all reports as CSV
@login_required
def export_all_reports_csv(request):
    users = UserData.objects.all()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="test_results.csv"'

    writer = csv.writer(response)
    
    # Write header row
    # Get all test names from the database
    test_names = TestResult.objects.values_list('test_name', flat=True).distinct()
    
    # Create headers dynamically
    user_headers = [
        field.verbose_name.title() if field.verbose_name else field.name.title()
        for field in UserData._meta.fields
    ]
    
    test_headers = []
    for test_name in test_names:
        test_headers.extend([f"{test_name} Test", f"{test_name} Result"])
    
    # Write header row
    writer.writerow(user_headers + test_headers)

    # Write data rows
    for user in users:
        # Get all test results for this user
        test_results = user.test_results.all()
        
        # Prepare test results data
        test_dict = {test.test_name: test.result for test in test_results}
        test_data = []
        
        # Add test results in order of headers
        for test_name in test_names:
            if test_name in test_dict:
                test_data.extend([test_name, test_dict[test_name]])
            else:
                test_data.extend(['', ''])

        # Write user data row
        user_data = [getattr(user, field.name) for field in UserData._meta.fields]
        writer.writerow(user_data + test_data)

    return response

# Generate PDF reports for all users
@login_required
def generate_all_pdfs(request):
    users = UserData.objects.all()
    
    # Get absolute paths to static files
    logo_path = os.path.join(settings.STATIC_ROOT, 'images', 'logos.png')
    letterhead_path = os.path.join(settings.STATIC_ROOT, 'images', 'letterhead.jpg')
    
    # Convert to file:// URLs for WeasyPrint
    logo_url = f'file://{logo_path}'
    letterhead_url = f'file://{letterhead_path}'
    
    # Debug logging
    logger = logging.getLogger(__name__)
    logger.info(f"Logo path: {logo_path}")
    logger.info(f"Letterhead path: {letterhead_path}")

    # Create a list to hold all PDFs
    pdfs = []
    
    # Generate PDF for each user
    for user in users:
        test_results = TestResult.objects.filter(user=user)
        
        html_content = render_to_string(
            "data_handler/report_template.html",
            {
                "user": user, 
                "test_results": test_results, 
                "letterhead_url": letterhead_url,
                "logo_url": logo_url
            },
        )

        pdfs.append(HTML(string=html_content).write_pdf())
    
    # Combine all PDFs into one
    if len(pdfs) > 1:
        from PyPDF2 import PdfMerger
        import io
        
        merger = PdfMerger()
        
        for pdf in pdfs:
            merger.append(io.BytesIO(pdf))
        
        output = io.BytesIO()
        merger.write(output)
        final_pdf = output.getvalue()
        merger.close()
    else:
        final_pdf = pdfs[0] if pdfs else b''

    response = HttpResponse(final_pdf, content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="all_lab_reports.pdf"'
    return response


# Generate PDF reports for a specific class
@login_required
def generate_class_pdf(request):
    print("\n=== DEBUG: generate_class_pdf view called ===")  # Debug
    print(f"Request path: {request.path}")  # Debug
    print(f"Request GET params: {request.GET}")  # Debug
    
    class_name = request.GET.get('class')
    if not class_name:
        print("DEBUG: No class parameter provided")  # Debug
        return HttpResponse("Class parameter is required", status=400)
        
    users = UserData.objects.filter(user_class=class_name)
    if not users.exists():
        print(f"DEBUG: No users found for class: {class_name}")  # Debug
        return HttpResponse(f"No users found in class: {class_name}", status=404)
    
    print(f"DEBUG: Generating PDF for {users.count()} users in class: {class_name}")  # Debug
    
    # Get absolute paths to static files
    logo_path = os.path.join(settings.STATIC_ROOT, 'images', 'logos.png')
    letterhead_path = os.path.join(settings.STATIC_ROOT, 'images', 'letterhead.jpg')
    
    # Convert to file:// URLs for WeasyPrint
    logo_url = f'file://{logo_path}'
    letterhead_url = f'file://{letterhead_path}'
    
    # Debug logging
    logger = logging.getLogger(__name__)
    logger.info(f"Logo path: {logo_path}")
    logger.info(f"Letterhead path: {letterhead_path}")

    # Create a list to hold all PDFs
    pdfs = []
    
    # Generate PDF for each user in the class
    for user in users:
        test_results = TestResult.objects.filter(user=user)
        
        html_content = render_to_string(
            "data_handler/report_template.html",
            {
                "user": user,
                "test_results": test_results,
                "letterhead_url": letterhead_url,
                "logo_url": logo_url
            },
        )
        
        # Generate PDF for this user
        pdfs.append(HTML(string=html_content).write_pdf())
    
    try:
        # Combine all PDFs into one
        if len(pdfs) > 1:
            from PyPDF2 import PdfMerger
            import io
            
            merger = PdfMerger()
            
            for pdf in pdfs:
                merger.append(io.BytesIO(pdf))
            
            output = io.BytesIO()
            merger.write(output)
            final_pdf = output.getvalue()
            merger.close()
        else:
            final_pdf = pdfs[0] if pdfs else b''

        response = HttpResponse(final_pdf, content_type="application/pdf")
        response["Content-Disposition"] = f'inline; filename="{class_name}_lab_reports.pdf"'
        return response
        
    except Exception as e:
        logger.error(f"Error generating class PDF: {str(e)}")
        return HttpResponse(f"Error generating PDF: {str(e)}", status=500)


# Landing page displaying general statistics
@login_required
def landing_page(request):
    total_users = UserData.objects.count()
    total_tests = TestResult.objects.count()
    total_reports = total_tests  # Assuming each test generates a report

    context = {
        "total_users": total_users,
        "total_tests": total_tests,
        "total_reports": total_reports,
    }

    return render(request, "data_handler/landing.html", context)


# Dashboard displaying detailed statistics
@login_required
def dashboard(request):
    # General Statistics
    total_users = UserData.objects.count()
    total_tests = TestResult.objects.count()
    total_reports = total_tests  # Assuming each test generates a report

    # Gender Distribution
    gender_counts = UserData.objects.values_list("sex", flat=True)
    gender_data = dict(Counter(gender_counts))

    # Age Distribution
    age_groups = {
        "Under 18": UserData.objects.filter(age__lt=18).count(),
        "18-30": UserData.objects.filter(age__gte=18, age__lte=30).count(),
        "31-50": UserData.objects.filter(age__gte=31, age__lte=50).count(),
        "Above 50": UserData.objects.filter(age__gt=50).count(),
    }

    # User distribution by class
    user_classes = UserData.objects.values_list("user_class", flat=True)
    class_counts = dict(Counter(user_classes))

    # Most common tests
    test_names = TestResult.objects.values_list("test_name", flat=True)
    test_counts = dict(Counter(test_names))

    # Recent users & test results
    recent_users = UserData.objects.order_by("-id")[:5]
    recent_tests = TestResult.objects.order_by("-id")[:5]

    # Prepare data for Chart.js
    context = {
        "total_users": total_users,
        "total_tests": total_tests,
        "total_reports": total_reports,
        "gender_labels": list(gender_data.keys()),
        "gender_values": list(gender_data.values()),
        "age_labels": list(age_groups.keys()),
        "age_values": list(age_groups.values()),
        "class_labels": list(class_counts.keys()),
        "class_values": list(class_counts.values()),
        "test_labels": list(test_counts.keys()),
        "test_values": list(test_counts.values()),
        "recent_users": recent_users,
        "recent_tests": recent_tests,
    }

    return render(request, "data_handler/dashboard.html", context)


# Delete a user
def delete_user(request, user_id):
    user = get_object_or_404(UserData, id=user_id)
    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect("user_data_list")


# Update user data and test results
def update_user(request, user_id):
    user = get_object_or_404(UserData, id=user_id)
    test_results = TestResult.objects.filter(user=user)  # Fetch user's test results

    if request.method == "POST":
        user_form = UpdateUserDataForm(request.POST, instance=user)

        if user_form.is_valid():
            user = user_form.save()

            # Clear existing test results and add new ones
            TestResult.objects.filter(user=user).delete()
            test_names = request.POST.getlist("test_name[]")
            results = request.POST.getlist("result[]")

            for test_name, result in zip(test_names, results):
                if test_name and result:
                    TestResult.objects.create(
                        user=user, test_name=test_name, result=result
                    )

            return redirect("user_detail", user_id=user.id)

    else:
        user_form = UpdateUserDataForm(instance=user)

    return render(
        request,
        "data_handler/update_user.html",
        {"user_form": user_form, "test_results": test_results, "user": user},
    )


# User Login View
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")  # Redirect to your homepage or dashboard

    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("dashboard")  # Redirect to homepage after login
    else:
        form = AuthenticationForm()

    return render(request, "auth/login.html", {"form": form})


# User Logout View
def logout_view(request):
    logout(request)
    return redirect("login")  # Redirect to login page after logout


# User Signup View
def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")  # Redirect if already logged in

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def import_csv(request):
    if request.method == 'POST':
        form = CSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                csv_file = form.cleaned_data['csv_file']
                # Read the file as text
                csv_text = csv_file.read().decode('utf-8')
                # Create a file-like object for csv.reader
                csv_io = io.StringIO(csv_text)
                # Read the CSV data
                csv_reader = csv.DictReader(csv_io)
                
                success_count = 0
                error_rows = []
                
                for row_num, row in enumerate(csv_reader, 2):  # Start from row 2 (1-based for error reporting)
                    try:
                        # Create or update user data
                        user_data, created = UserData.objects.update_or_create(
                            lab_serial=row['lab_serial'],
                            defaults={
                                'name': row['name'],
                                'age': int(row['age']) if row['age'] else None,
                                'sex': row['sex'],
                                'user_class': row['user_class'],
                            }
                        )
                        success_count += 1
                        
                    except Exception as e:
                        error_rows.append(f"Row {row_num}: {str(e)}")
                
                if error_rows:
                    messages.warning(request, f"Imported {success_count} records successfully. Some rows had errors:" + "\n" + "\n".join(error_rows))
                else:
                    messages.success(request, f"Successfully imported {success_count} records.")
                
                return redirect('user_data_list')
                
            except Exception as e:
                messages.error(request, f"Error processing CSV file: {str(e)}")
    else:
        form = CSVImportForm()
    
    return render(request, 'data_handler/import_csv.html', {'form': form})
