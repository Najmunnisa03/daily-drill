# DailyDrill — AI-Powered Student Practice Platform

A full-stack Django web application designed to help students practice daily through AI-generated quizzes, track their performance, and stay motivated with streaks — all managed by a comprehensive admin panel.

---

## Overview

DailyDrill tackles the challenge of daily academic consistency by providing students with AI-generated, scheduled quizzes and immediate personalized feedback. By grouping students and displaying leaderboards, the platform introduces a gamified competitive edge to everyday learning.

---

## Core Features

### Administrator Module
*   **Intelligent Quiz Generation:** Utilize the Google Gemini API to dynamically generate multiple-choice quizzes on any subject. Administrators can specify the exact number of questions, time limits, and a precise difficulty distribution (e.g., 5 Easy, 3 Medium, 2 Hard).
*   **Automated PDF Processing:** Automatically compiles AI-generated quizzes into professional PDF documents using ReportLab for offline distribution or archiving.
*   **Weekly Timetable Scheduling:** Plan the curriculum by assigning specific subjects or test days to calendar dates, automatically surfacing these requirements on the student dashboard.
*   **Advanced Analytics & Profiling:** Deep dive into individual student metrics including their average score, total tests attempted, and specific rank within their assigned study groups.
*   **Group Management:** Organize students into study groups and monitor collective performance through aggregated group leaderboards.

### Student Module
*   **Gamified Dashboard:** Track daily practice streaks, view upcoming scheduled tests, and monitor the study group leaderboard in real-time.
*   **Automated Testing Interface:** Take timed, scheduled quizzes directly within the browser. The system enforces strict single-attempt policies and enforces date-based access control.
*   **Instant AI-Powered Feedback:** Upon submission, the Google Gemini API analyzes the student's specific answers and generates highly personalized, constructive feedback to address knowledge gaps immediately.
*   **Performance Analytics:** View detailed visual analytics regarding consistency, topic-based strengths and weaknesses, and historical score trends.
*   **Historical Archive & Rank:** Access a complete archive of past test attempts, including the ability to download the original test PDF and view their specific rank compared to their group members for that exact test.
*   **Real-Time Group Chat:** Communicate with study group members via a WebSocket-powered (Django Channels) real-time chat interface.

---

## Project Structure

```
daily-drill/
├── DailyDrill/          # Core Django project settings, WSGI/ASGI configurations, and root routing
├── admin_panel/         # Administrative views: scheduling, student analytics, AI generation triggers
├── student_panel/       # Student-facing views: dashboard, quiz interfaces, and performance charts
├── quiz/                # Core logic for Test Documents, Questions, and Student Test Attempts
├── planner/             # Weekly timetable and subject scheduling models
├── communication/       # WebSocket-based group chat implementation
├── users/               # Custom user profiles, authentication, and study group models
├── core/                # Shared utilities including the Gemini AI wrapper and ReportLab PDF generator
├── Templates/           # HTML templates organized by application context
├── static/              # CSS, JavaScript assets, and client-side charting scripts
├── media/               # Storage for user profile images and auto-generated PDFs
├── .env.example         # Template for required environment variables
├── .gitignore           # Version control exclusion rules
└── requirements.txt     # Python dependencies
```

---

## Technology Stack

*   **Backend:** Django 5.2
*   **AI Integration:** Google Gemini API (`google-generativeai`)
*   **Real-time Communication:** Django Channels + Daphne (WebSockets)
*   **Database:** SQLite (Development)
*   **PDF Generation:** ReportLab
*   **Frontend:** HTML, CSS, JavaScript (Chart.js for Analytics)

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

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key (Required) |
| `GEMINI_API_KEY` | Google Gemini API key for AI features (Required) |

*Important: Never commit your `.env` file. It is explicitly listed in `.gitignore`.*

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
