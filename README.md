# khalm-ResultHub

# 📝 Django User Management & Report System

A **modern Django web application** for managing users, generating PDF reports, and sending them via **email**. This project integrates **Bootstrap for UI**, **ReportLab for PDF generation**, and **Django’s Email system** for automated reporting.

---

## 🚀 Features  
👉 **User Management** – Add, edit, delete users with profile details.  
👉 **PDF Report Generation** – Generate professional user reports in **PDF format**.  
👉 **Email Reports** – Automatically **email user reports** as attachments.  
👉 **Test Results Management** – View and analyze user test results.  
👉 **Bootstrap-Styled UI** – Responsive, modern, and user-friendly.  

---

## 📦 Installation  

### 1️⃣ Clone the Repository  
```bash
git clone https://github.com/Mark-hil/khalm-ResultHub.git
cd django-user-reports
```

### 2️⃣ Create a Virtual Environment  
```bash
python -m venv venv
source venv/bin/activate  # On Windows, use: venv\Scripts\activate
```

### 3️⃣ Install Dependencies  
```bash
pip install -r requirements.txt
```

### 4️⃣ Configure Email Settings  
Update `settings.py` with your **SMTP** or **AWS SES** settings.

#### ✅ **For Gmail (SMTP)**  
```python
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = "your_email@gmail.com"
EMAIL_HOST_PASSWORD = "your_app_password"  # Use App Password!
```

#### ✅ **For AWS SES**  
```python
EMAIL_BACKEND = "django_ses.SESBackend"
AWS_ACCESS_KEY_ID = "your-aws-access-key"
AWS_SECRET_ACCESS_KEY = "your-aws-secret-key"
AWS_SES_REGION_NAME = "us-east-1"
```

### 5️⃣ Apply Migrations  
```bash
python manage.py migrate
```

### 6️⃣ Create a Superuser (Admin Access)  
```bash
python manage.py createsuperuser
```

### 7️⃣ Start the Development Server  
```bash
python manage.py runserver
```
📌 **Visit:** `http://127.0.0.1:8000/`  

---

## 🏰️ Project Structure  
```
📚 django-user-reports
│── 📚 user_app
│   ├── 📃 models.py         # User & TestResult models
│   ├── 📃 views.py          # User profile & email views
│   ├── 📃 utils.py          # PDF generation & email functions
│   ├── 📃 templates/
│   │   └── 📃 user_details.html # User profile UI
│── 📃 settings.py           # Django email configurations
│── 📃 urls.py               # App URLs
│── 📃 README.md             # Documentation
│── 📃 requirements.txt      # Python dependencies
```

---

## 📌 Usage  

### 🎯 **1. Manage Users**  
- **View user details**: `/user/<id>/`  
- **Edit user**: `/user/<id>/edit/`  
- **Delete user**: `/user/<id>/delete/`  

### 🎯 **2. Generate & Send User Reports**  
- Click the **"Send Report"** button on the user profile page.  
- The user will receive a **PDF report** via email.  

---

## 🛠️ Tech Stack  
- **Django** – Backend Framework  
- **Bootstrap** – Frontend Styling  
- **ReportLab** – PDF Generation  
- **Django Email** – Email Sending  
- **PostgreSQL** – Database (or SQLite for local development)  

---

## 🔄 Deployment  

### ✅ **Deploy on Render**  
1. Push your code to **GitHub**.  
2. Create a **new Django service** on Render.  
3. Set environment variables for `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, etc.  
4. Add **PostgreSQL** database and run migrations.  

### ✅ **Deploy on AWS EC2**  
1. Set up an **EC2 instance** with Ubuntu.  
2. Install **Python, PostgreSQL, Nginx, and Gunicorn**.  
3. Configure **Django with Gunicorn & Nginx**.  
4. Set up **AWS SES** for email sending.  

---

## 💚 License  
This project is open-source under the **MIT License**.  

---

## 💪 Contributing  
Pull requests are welcome! Feel free to **improve the UI**, **optimize the PDF layout**, or **enhance email functionality**.  

---

## 📩 Contact  
**Author:** Mark-hill
📞 Email: markhill6072@gmail,com 
  

---

### ⭐ **Like this project? Give it a star!** ⭐  

