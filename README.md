
# Student Funding Navigator

### A Scholarship & Financial Aid Decision Support System

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-32%2F32%20Passed-success)

## Overview

Student Funding Navigator is a web-based decision support system designed to help prospective and enrolled international Master's students in Germany discover scholarship opportunities, assess eligibility requirements, and manage their applications.

The system combines a curated scholarship dataset with an explainable rule-based eligibility engine, application tracking, and source monitoring.

Developed as an individual End-to-End Software Engineering Project at GISMA University of Applied Sciences.

## Key Features

- **Student Profile Management:** Create an account and manage academic and personal eligibility information.
- **Scholarship Discovery:** Search and filter available scholarship opportunities.
- **Eligibility Assessment:** Evaluate student profiles against recorded scholarship requirements with individual explanations.
- **Saved Scholarships:** Bookmark relevant funding opportunities.
- **Application Tracking:** Manage and update application statuses.
- **Document Checklist:** Track required documents and preparation progress.
- **Deadline Tracking:** Monitor recorded application deadlines.
- **Source Monitoring:** Detect changes in official scholarship source pages.
- **Administration:** Manage scholarship records and review detected source changes.

## Technology Stack

| Component | Technology |
| --- | --- |
| Programming Language | Python 3.14.3 |
| Backend | Django 6.1.4 |
| Frontend | HTML, CSS, JavaScript, Django Templates |
| Database | PostgreSQL |
| Database Driver | Psycopg |
| Data Collection | Requests, Beautiful Soup |
| Dataset Format | JSON |
| Testing | Django Test Framework, unittest.mock |
| Version Control | Git, GitHub |

## System Architecture

The application follows a modular architecture based on Django's Model-View-Template (MVT) pattern.

- **Presentation Layer:** Django templates, HTML, CSS and JavaScript.
- **Application Layer:** Authentication, profile management, application tracking and eligibility evaluation.
- **Data Layer:** PostgreSQL database managed through the Django ORM.
- **Monitoring Layer:** Source retrieval, content comparison and administrative review.

The eligibility engine is separated from the presentation layer to improve maintainability and testability.

## Repository Structure

```text
Student-Funding-Navigator/
├── backend/
│   ├── config/
│   ├── scholarships/
│   │   ├── management/commands/
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── models.py
│   │   ├── services.py
│   │   └── tests.py
│   ├── students/
│   │   ├── migrations/
│   │   ├── templates/students/
│   │   ├── forms.py
│   │   ├── models.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   └── tests.py
│   ├── .env.example
│   ├── manage.py
│   └── requirements.txt
├── research/
│   ├── Research scripts
│   └── scholarships.json
├── .gitignore
└── README.md
```

## Scholarship Dataset

The initial dataset contains five scholarship opportunities collected from official funding providers.

| Provider | Target Degree |
| --- | --- |
| DAAD | Master's |
| Heinrich Böll Foundation | Master's |
| Friedrich Ebert Foundation | Master's |
| Friedrich Naumann Foundation | Master's |
| Rosa Luxemburg Foundation | Master's |

Each scholarship record contains funding information, eligibility requirements, application periods, document requirements, official source URLs and verification information.

The curated dataset is available in [`research/scholarships.json`](research/scholarships.json).

The research directory also contains experimental scripts used during source accessibility testing, data extraction and monitoring research. These scripts are not required to run the main application and may require additional dependencies or locally downloaded source files.

## Rule-Based Eligibility Assessment

The eligibility engine compares student profile information with structured scholarship requirements.

The system produces three preliminary assessment outcomes:

| Outcome | Description |
| --- | --- |
| Potentially Eligible | The evaluated requirements appear to be satisfied. |
| Needs Review | Information is missing, additional conditions apply, or further verification is required. |
| Not Eligible | One or more recorded eligibility requirements are not satisfied. |

The assessment includes individual explanations to help students understand the results.

The system does not use machine learning or predictive eligibility scoring.

## Installation and Setup

### 1. Prerequisites

- Python 3.14
- PostgreSQL
- Git

### 2. Clone the Repository

```powershell
git clone https://github.com/ilayda26/Student-Funding-Navigator.git
cd Student-Funding-Navigator/backend
```

### 3. Create a Virtual Environment

```powershell
py -3.14 -m venv venv
```

Install the required dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Configure the Database

Create a PostgreSQL database named:

```text
student_funding_navigator
```

Create a local environment configuration file:

```powershell
Copy-Item .env.example .env
```

Generate a Django secret key:

```powershell
.\venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Configure the `.env` file with your generated secret key and PostgreSQL credentials.

```dotenv
DJANGO_SECRET_KEY=your-secret-key
DB_NAME=student_funding_navigator
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

Never commit the actual `.env` file to version control.

### 5. Apply Database Migrations

```powershell
.\venv\Scripts\python.exe manage.py migrate
```

### 6. Import the Scholarship Dataset

```powershell
.\venv\Scripts\python.exe manage.py import_scholarships
```

### 7. Create an Administrator Account

```powershell
.\venv\Scripts\python.exe manage.py createsuperuser
```

### 8. Run the Application

```powershell
.\venv\Scripts\python.exe manage.py runserver
```

| Page | URL |
| --- | --- |
| Student Login | http://127.0.0.1:8000/accounts/login/ |
| Student Registration | http://127.0.0.1:8000/accounts/register/ |
| Student Dashboard | http://127.0.0.1:8000/accounts/dashboard/ |
| Administration | http://127.0.0.1:8000/admin/ |

## Source Monitoring

The source monitoring mechanism retrieves official scholarship pages and compares their extracted content with previously accepted snapshots.

```powershell
.\venv\Scripts\python.exe manage.py monitor_sources
```

The monitoring workflow consists of:

1. Retrieving official source content.
2. Comparing current and previous snapshots.
3. Detecting content changes.
4. Flagging changes for administrative review.
5. Accepting reviewed content as the new monitoring baseline.

Monitoring is initiated manually. Detected changes do not automatically modify scholarship eligibility requirements.

## Testing and Evaluation

The application was evaluated through automated unit tests, integration tests and manual functional testing.

### Run Automated Tests

```powershell
.\venv\Scripts\python.exe manage.py test scholarships students
```

The PostgreSQL user must have permission to create a temporary test database.

### Test Results

| Test Category | Total | Passed |
| --- | ---: | ---: |
| Eligibility Unit Tests | 10 | 10 |
| Source Monitoring Tests | 2 | 2 |
| Student Integration Tests | 20 | 20 |
| **Total** | **32** | **32** |

Latest recorded development test results:

```text
Ran 32 tests in 5.626s

OK
```

All implemented automated tests passed in the local development environment.

## Limitations

- The initial dataset is limited to five scholarship opportunities.
- Scholarship information is partially verified and may change.
- Individual eligibility exceptions require manual assessment.
- Source monitoring requires administrative review.
- The platform does not submit applications to scholarship providers.
- Application statuses and document completion are maintained by students.
- Eligibility results are preliminary guidance, not official funding decisions.

## Future Improvements

- Expansion of the scholarship dataset.
- Scheduled source monitoring.
- Personalised deadline notifications.
- Additional eligibility criteria.
- Multilingual support.
- User experience evaluation with international students.

## Official Data Sources

- [DAAD](https://www.daad.de/)
- [Heinrich Böll Foundation](https://www.boell.de/)
- [Friedrich Ebert Foundation](https://www.fes.de/)
- [Friedrich Naumann Foundation](https://www.freiheit.org/)
- [Rosa Luxemburg Foundation](https://www.rosalux.de/)

## Author

**Ilayda Ray**

Software Engineering Student  
GISMA University of Applied Sciences

End-to-End Software Engineering Project

---

*Developed for academic purposes.*
