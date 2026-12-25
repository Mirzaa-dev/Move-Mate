[MoveMate_README.md](https://github.com/user-attachments/files/36844918/MoveMate_README.md)
# MoveMate – Smart Movement & Break Reminder Application

## 1. Project Overview
MoveMate is a web-based movement and break reminder application designed to encourage students and employees to take short movement breaks during long study or work sessions. It provides a break timer, guided stretching exercises, activity tracking, routines, and personal settings.

**Project type:** Web application  
**Backend:** Python with Flask  
**Database:** SQLite  
**Frontend:** HTML, CSS, JavaScript, Bootstrap  
**Testing:** Python `unittest`

## 2. Problem Statement
People who spend long periods studying or working at a desk may forget to take movement breaks. This can contribute to discomfort, reduced movement, and eye strain. MoveMate provides a simple way to plan breaks, follow basic stretches, and monitor completed activity.

## 3. Objectives
- Encourage regular movement breaks during study and work.
- Provide a simple timer with start, pause, reset, postpone, and skip controls.
- Offer a small library of guided stretching and eye-relaxation activities.
- Allow users to record completed breaks and exercises.
- Display activity totals and progress charts.
- Let users customize break intervals, daily goals, duration, and stretch type.

## 4. Main Features
- User registration and login.
- Password hashing using Werkzeug security helpers.
- Dashboard with daily activity information, routines, and recent activity.
- Exercise library grouped by category.
- Break timer with completion recording.
- Progress page with break and exercise summaries and charts.
- User profile editing and password changing.
- Settings for break interval, duration, daily goal, stretch type, sound, and browser notifications.
- Create and delete personal routines.
- CSRF token checks for POST requests and login-required protection for private pages.

**Known limitation:** The Forgot Password page is informational only. Email delivery and reset links are not configured in this development build. Users can change their password from the profile page after logging in.

## 5. Technologies and Tools
| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Flask | Web application framework and routing |
| SQLite | Relational database |
| HTML | Page structure |
| CSS | Application styling |
| JavaScript | Timer, API requests, and interactive behaviour |
| Bootstrap 5.3.3 | Responsive layout and UI components |
| Bootstrap Icons | Interface icons |
| Chart.js 4.4.3 | Progress charts |
| Werkzeug | Password hashing and verification |
| `unittest` | Automated unit/integration-style tests |
| Git and GitHub | Recommended source control and code hosting |

Some frontend libraries are loaded from public CDNs, so an internet connection may be needed for those assets to load.

## 6. Project Structure
```text
MoveMate/
├── app.py
├── database.py
├── requirements.txt
├── .env.example
├── movemate.db                 # local development database; do not publish real user data
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── exercises.html
│   ├── timer.html
│   ├── progress.html
│   ├── settings.html
│   ├── profile.html
│   ├── forgot.html
│   ├── _break.html
│   └── _settings.html
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   ├── js/timer.js
│   ├── js/charts.js
│   └── images/stretch.svg
└── tests/
    ├── __init__.py
    └── test_app.py
```

## 7. Installation and Setup
### Prerequisites
- Python 3.10 or later is recommended.
- pip (Python package installer).
- A web browser.

### Steps (Windows PowerShell)
1. Extract the project ZIP.
2. Open PowerShell in the `MoveMate` project folder.
3. (Optional but recommended) Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
pip install -r requirements.txt
```

5. Set a development secret key for the current PowerShell session:

```powershell
$env:SECRET_KEY = "replace-this-with-a-long-random-secret"
```

6. Start the application:

```powershell
python app.py
```

7. Open the local address shown in the terminal (normally `http://127.0.0.1:5000`) in your browser.

The application initializes the SQLite schema and seeds the exercise list when the database is first created. The database path defaults to `movemate.db` in the project folder.

## 8. Running Automated Tests
From the project root, run:

```powershell
python -m unittest discover -s tests -v
```

### Recorded test result
The project owner ran the command above on Python 3.14. The reported output showed **9 tests run, 9 passed, 0 failures, 0 errors**, with a runtime of **2.493 seconds**.

The tests cover:
- Successful registration.
- Invalid email rejection.
- Password confirmation mismatch.
- Duplicate registration prevention.
- Invalid login rejection.
- Redirecting unauthenticated users from the dashboard.
- CSRF request rejection.
- Main workflow: exercise completion, break completion, progress retrieval, settings update, and access to core pages.
- Routine creation, validation, listing, deletion, and profile page access.

## 9. Software Construction Concepts Applied
### Modular programming
The backend application routes and application setup are in `app.py`, while database schema, database connections, and exercise seed data are in `database.py`. HTML templates, static CSS/JavaScript, and tests are kept in separate folders.

### Coding standards and readability
The code uses named functions, route-specific handlers, and separate files for key responsibilities. Further refactoring into route modules or Flask Blueprints could improve maintainability as the project grows.

### Input validation and defensive programming
The application checks required registration fields, email format, password length and confirmation, duplicate email, routine values, settings ranges, and break duration. Invalid API input returns appropriate HTTP error responses.

### Exception and error handling
The application handles invalid settings conversions and malformed or invalid API input with error responses. The frontend API helper also detects unsuccessful HTTP responses and displays an error message. More comprehensive logging and database exception handling could be added in a future version.

### Security measures
Passwords are stored as hashes, private pages require login, POST requests are checked for a CSRF token, and session cookie settings include HttpOnly and SameSite. For deployment, configure a strong secret key and HTTPS.

### Reusable components
Shared page layout and settings/break UI are implemented using reusable Jinja templates. Common frontend API and notification functions are in `static/js/main.js`.

### Version control
Use Git to track changes and publish the complete source code to a GitHub repository. Add the actual repository URL below before submission.

**GitHub repository:** [Add your GitHub repository URL here]

### Refactoring opportunities
For a larger future version, route handlers can be moved into separate modules/Blueprints, configuration can be separated from application logic, and logging can be centralized.

## 10. System Design and Database
### High-level architecture
```text
User / Web Browser
        |
        | HTML pages, forms, JavaScript requests
        v
Flask Application (app.py)
        |
        | validation, authentication, routes, API responses
        v
Database Layer (database.py)
        |
        v
SQLite Database (movemate.db)
```

### Main database entities
- `users`: account name, email, password hash, and creation timestamp.
- `user_settings`: each user's break interval, daily goal, reminder preferences, duration, and stretch type.
- `exercises`: seeded exercise library including category, name, duration, difficulty, steps, and benefits.
- `completed_exercises`: records exercises completed by users.
- `completed_breaks`: records completed breaks and their duration.
- `routines`: user-created routines with interval, duration, and stretch type.

## 11. Limitations and Future Improvements
- Configure email-based password recovery.
- Add broader automated tests for settings boundaries, password updates, invalid exercise IDs, and break-duration boundaries.
- Add centralized logging and more comprehensive database error handling.
- Consider separating routes into modules or Flask Blueprints.
- Consider adding deployment configuration and production security review.
- Confirm that browser notification permissions and sound work in the target browser.

## 12. Conclusion
MoveMate provides a practical web-based solution for encouraging movement during long study and work sessions. It combines user accounts, a break timer, guided exercises, routines, progress tracking, and customizable settings. The project demonstrates the use of Flask, SQLite, frontend technologies, input validation, authentication protections, reusable templates, and automated testing.

## 13. References
- Python Documentation: https://docs.python.org/3/
- Flask Documentation: https://flask.palletsprojects.com/
- SQLite Documentation: https://www.sqlite.org/docs.html
- Bootstrap Documentation: https://getbootstrap.com/docs/5.3/
- Chart.js Documentation: https://www.chartjs.org/docs/latest/
- Werkzeug Documentation: https://werkzeug.palletsprojects.com/
