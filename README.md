Student Funding Navigator
A Scholarship & Financial Aid Decision Support System

Student Funding Navigator is an academic software engineering project designed to help prospective and enrolled international Master's students in Germany discover scholarship opportunities, understand recorded eligibility requirements and organise their applications.

The system uses an explainable rule-based approach rather than machine learning. Its results are preliminary guidance, not official scholarship eligibility decisions.
Features
- Student registration, login and profile management.
- Scholarship search and filtering by degree level and preliminary eligibility status.
- Rule-based eligibility assessment with individual explanations, missing information and criteria requiring manual review.
- Scholarship details, funding information, official source links and recorded application periods.
- Personal saved scholarships, application status tracking and document checklists.
- Deadline tracking for saved scholarships.
- Administrator-managed scholarship records and source-change review.
- Source monitoring that compares extracted page text with a previously accepted snapshot.
- Automated unit and integration tests.
The application does not submit scholarship applications, upload supporting documents to providers or guarantee funding. Application statuses and checklist completion are maintained by students themselves.
Technology stack
Component	Technology
Programming language	Python 3.14.3
Backend and web framework	Django 6.1.4
Frontend	Django templates, HTML, CSS, JavaScript
Database	PostgreSQL
Database driver	Psycopg
Source retrieval and parsing	Requests, Beautiful Soup
Configuration	python-dotenv
Testing	Django test framework and unittest.mock
Version control	Git and GitHub
Versions above reflect the local development environment. Exact installed Python dependencies are listed in backend/requirements.txt.
Repository structure
Student-Funding-Navigator/
├── backend/
│   ├── config/                 # Django settings and root URL configuration
│   ├── scholarships/           # Scholarship model, eligibility logic and admin
│   │   ├── management/commands/ # Dataset import and source monitoring
│   │   ├── migrations/
│   │   ├── services.py
│   │   └── tests.py
│   ├── students/               # Profiles, saved items, tracking and views
│   │   ├── migrations/
│   │   ├── templates/students/
│   │   ├── forms.py
│   │   └── tests.py
│   ├── .env.example            # Environment variable template
│   ├── manage.py
│   └── requirements.txt
├── research/                    # Research scripts and curated JSON dataset
│   └── scholarships.json
├── .gitignore
├── README.md
└── requirements.md
Local installation (Windows PowerShell)
1. Prerequisites
Install Git, Python 3.14 (the development environment used Python 3.14.3), and a running PostgreSQL server. The database user must have permission to create tables in the application database. To run the automated tests, the user must also have permission to create a separate test database.
2. Clone the repository and create a virtual environment
git clone https://github.com/ilayda26/Student-Funding-Navigator.git
cd Student-Funding-Navigator\backend
py -3.14 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
The explicit virtual-environment Python path ensures that commands use the correct interpreter, even when another Python installation is present.
3. Configure PostgreSQL and environment variables
Create a PostgreSQL database named student_funding_navigator, for example using pgAdmin. An existing PostgreSQL account with the appropriate permissions can be used for local development.

Copy the configuration template:
Copy-Item .env.example .env
Generate a development secret key:
.\venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
Open backend/.env (or .env when already inside backend) and replace the example secret key and database password with your local values. Adjust the database name, username, host and port if necessary. Never commit the real .env file.
4. Initialise the database
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py import_scholarships
.\venv\Scripts\python.exe manage.py createsuperuser
The import command loads the curated dataset from research/scholarships.json. It creates new records or updates existing records by scholarship ID. The superuser is used to access the administrative interface; students can register through the student-facing application.
5. Run the application
.\venv\Scripts\python.exe manage.py runserver
Open:
- Student registration: http://127.0.0.1:8000/accounts/register/
- Student login: http://127.0.0.1:8000/accounts/login/
- Administration: http://127.0.0.1:8000/admin/
The Django development server is intended for local demonstration and testing, not production deployment.
Eligibility assessment
The application compares student profile information with structured scholarship requirements. Individual checks can indicate that a requirement is met, not met, unknown, requires action or requires manual review. These checks contribute to one of three overall results:
- Potentially Eligible: the recorded checks support preliminary eligibility without unresolved review conditions.
- Needs Review: information, evidence, further action or manual assessment is required.
- Not Eligible: at least one recorded requirement is not met.
The results are limited to the rules available in the dataset. A negative result is not a formal rejection by a scholarship provider. Academic performance, individual exceptions, nationality-specific rules and other complex conditions may require direct review.
Dataset and research
The curated dataset currently contains five scholarship records from the following providers:
- DAAD
- Heinrich Böll Foundation
- Friedrich Ebert Foundation
- Friedrich Naumann Foundation for Freedom
- Rosa Luxemburg Foundation
Each record contains structured eligibility and application information, funding fields, an official source URL, a verification date/status and notes. Unknown information is represented explicitly rather than invented. The current records are marked partially_verified; some dates are based on recurring schedules and some requirements remain subject to provider confirmation.

Research scripts in research/ document exploratory source access, extraction and monitoring experiments. They are not required to run the Django application. Some exploratory PDF scripts require additional packages (such as pypdf) or locally obtained source files. Raw downloaded documents and source snapshots are intentionally excluded from the current Git working tree's tracked files; older repository history may still contain previously committed copies.
Source monitoring
From the backend directory, run:
.\venv\Scripts\python.exe manage.py monitor_sources
To check a single record:
.\venv\Scripts\python.exe manage.py monitor_sources --scholarship-id 50026200
The command retrieves the main configured source page, extracts text and compares it with the accepted snapshot. Changed content is stored for administrative review. An administrator can inspect the displayed differences and use Accept Reviewed Changes to establish the new comparison baseline.

Accepting a snapshot does not automatically update scholarship eligibility rules or certify the accuracy of the dataset. Scholarship data must be reviewed and updated separately. Source checks are manually initiated; no background scheduler is configured. Text changes may be caused by translation, layout or other non-policy changes, and the mechanism does not monitor every linked document or supplementary reference.
Testing and evaluation
Run from the backend directory:
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test scholarships students --verbosity 2
Recorded local test result after the final dataset import (17 December 2026):
Test group	Passed	Total
Eligibility unit tests	10	10
Source monitoring tests	2	2
Student integration tests	20	20
Total	32	32
The reported execution time was 5.626 seconds, with no test failures or errors. Tests use a separate database and the monitoring tests mock retrieved source content. These results demonstrate the tested behaviours, not exhaustive coverage or verification of all scholarship rules.

A manual source monitoring run also detected a change after the Rosa Luxemburg source was switched from English to German. After administrator acceptance, a subsequent run reported no changes for all five configured sources. This demonstrates snapshot comparison and review, not a confirmed change in scholarship policy.
Limitations and future work
- The dataset covers five selected scholarship records rather than all funding opportunities in Germany.
- Some eligibility rules, deadlines, funding amounts and document lists remain incomplete or conditional.
- The platform is a decision support tool, not a funding provider or application submission system.
- Monitoring is manual and limited to configured main source pages.
- Source text changes are not automatically translated into structured rules.
- A fresh installation on an independent environment and production deployment/security review are not yet verified.
- Broader dataset coverage, scheduled monitoring, notifications and additional testing could be considered in future work.
Author
Ilayda Ray — Software Engineering student, GISMA University of Applied Sciences.