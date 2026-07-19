# DailyDrill — AI-Powered Student Practice Platform

A full-stack Django web application designed to help students practice daily through AI-generated quizzes, track their performance, and stay motivated with streaks — all managed by a comprehensive admin panel.

---

## Features

### Admin Panel
*   Create and schedule weekly timetables for subjects
*   Upload or AI-generate quiz questions using Google Gemini
*   Manage students, groups, and registrations
*   View detailed student performance analytics
*   Generate and download test PDFs automatically

### Student Dashboard
*   Take timed quizzes on scheduled topics
*   Receive AI-powered personalized feedback after every test
*   Track daily streaks to stay motivated
*   View test history and score archive
*   Communicate with group members via built-in real-time chat
*   Manage profile and profile photo

### AI Integration (Google Gemini)
*   Automatically generates MCQ quiz questions by topic
*   Supports custom difficulty distribution (Easy / Medium / Hard)
*   Provides detailed personalized feedback after test completion
*   Falls back gracefully to demo mode if no API key is configured

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Django 5.2 |
| AI Integration | Google Gemini API (`google-generativeai`) |
| Real-time Communication| Django Channels + Daphne (WebSockets) |
| Database | SQLite (default) |
| PDF Generation | ReportLab |
| Authentication | Django Built-in Auth |
| Frontend | HTML, CSS, JavaScript |

---

## Getting Started

### Prerequisites
*   Python 3.10 or higher
*   A Google Gemini API Key: [Get one here](https://aistudio.google.com/app/apikey)

### 1. Clone the Repository

```bash
git clone https://github.com/Najmunnisa03/daily-drill.git
cd daily-drill
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the example environment file
copy .env.example .env       # Windows
cp .env.example .env         # macOS / Linux
```

Update the `.env` file with your specific values:

```env
SECRET_KEY=your-django-secret-key-here
GEMINI_API_KEY=your-gemini-api-key-here
```
*Note: You can generate a Django secret key using standard key generators.*

### 5. Apply Migrations

```bash
python manage.py migrate
```

### 6. Create a Superuser (Administrator Account)

```bash
python manage.py createsuperuser
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

The application will be accessible at:
*   Student Portal: `http://127.0.0.1:8000/`
*   Admin Panel: `http://127.0.0.1:8000/admin/`

---

## Project Structure

```
daily-drill/
├── DailyDrill/          # Django project settings and URLs
├── admin_panel/         # Admin views: quiz creation, scheduling, analytics
├── student_panel/       # Student views: dashboard, streaks, profile
├── quiz/                # Quiz models, test attempts, PDF storage
├── planner/             # Weekly timetable and subject scheduling
├── communication/       # Group chat (WebSocket-based)
├── users/               # Custom user profile and student groups
├── core/                # Shared utilities: AI helper, PDF generator
├── Templates/           # HTML templates
├── static/              # CSS, JavaScript assets
├── .env.example         # Environment variable template
└── requirements.txt     # Python dependencies
```

---

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key (Required) |
| `GEMINI_API_KEY` | Google Gemini API key for AI features |

*Important: Never commit your `.env` file. It is explicitly listed in `.gitignore`.*

---

## Pages Overview

| Path | Description |
|---|---|
| `/` | Login page |
| `/register/` | Student registration |
| `/student/dashboard/` | Student home with streak and schedule |
| `/admin-panel/dashboard/` | Admin home with analytics |
| `/quiz/` | Active quiz interface |
| `/student/archive/` | Past test results |
| `/communication/` | Group chat room |

---

## Contributing

Contributions are welcome. For major changes, please open an issue first to discuss what you would like to change.

---

## License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">
  Developed by <a href="https://github.com/Najmunnisa03">Najmunnisa</a>
</div>
