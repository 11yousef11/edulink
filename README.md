# EduLink

EduLink is an educational platform built with Django. It joins two ways of learning in one site:

- **Courses**: students browse published courses, enroll, open the lessons in order and mark them as completed. A progress bar shows completed lessons / total lessons x 100.
- **Private sessions**: students browse approved tutors, see their reviews, and book one of the free times the tutor published. The tutor accepts or rejects the booking, then marks it as done after the session, and the student can leave one review.

Live site: https://ysawwan.pythonanywhere.com
Code: https://github.com/11yousef11/edulink

Made by Yousef Mosa Sawwan (120210543) for Advanced Web Programming, Faculty of Information Technology, The Islamic University.

## Roles

| Role | What they can do |
|---|---|
| Visitor | Browse courses and approved tutors. Trying to enroll or book sends them to the login page. |
| Student | Enroll in courses, open lessons and mark them done, keep favorite courses (session), book sessions, cancel their bookings, review finished sessions. |
| Tutor | Create, edit and delete their own courses and lessons, add free time slots, accept or reject bookings, mark sessions as done, see a dashboard with courses, bookings, average rating and two charts. A new tutor stays hidden until the admin approves them. |
| Admin | Approve tutors with an admin action, manage categories, review courses, bookings and reviews in the admin panel. |

## Apps

| App | Contents |
|---|---|
| `accounts` | Profile model, signup with role, login, logout, profile page, change password, `role_required` decorator, `LastActivityMiddleware`, `seed_demo` command |
| `courses` | Category, Course, Lesson, Enrollment, course list with search, filter and pagination, lessons and progress, favorites, tutor course management, the `rating_stars` custom filter |
| `tutoring` | AvailabilitySlot, Booking, Review, Notification, tutors, booking lifecycle, reviews, tutor dashboard, notifications |
| `api` | Django REST Framework serializers, permissions and endpoints |

## Database

9 models (plus Django's User) in MySQL:

- One to one: `Profile` - `User`, `Review` - `Booking`
- One to many: `Category` - `Course`, `Course` - `Lesson`, tutor - `AvailabilitySlot`, `AvailabilitySlot` - `Booking`, user - `Notification`
- Many to many: student - course through `Enrollment`, `Enrollment.completed_lessons` - `Lesson`

![ERD](docs/erd.png)

## Business rules

Each rule is checked in the model, form or view, not only by hiding buttons.

| Rule | Where |
|---|---|
| BR-1 non approved tutors are hidden, cannot get bookings and cannot accept old ones | `visible_courses()` and `approved_tutors()` querysets, `Booking.clean()`, `Booking.status_error()` |
| BR-2 one enrollment per course | `unique_enrollment` constraint and check in the `enroll` view |
| BR-3 progress = completed / total x 100 | `Enrollment.progress()`, rounded, and 100 only when every lesson is done |
| BR-4 slot not in the past, end after start | `AvailabilitySlot.clean()`, which also keeps a slot between 15 minutes and 4 hours and in the next 90 days |
| BR-5 slots of the same tutor do not overlap | `AvailabilitySlot.clean()`, with the tutor locked in `tutor_slots` while it is checked and saved |
| BR-6 a slot is booked once, free again after cancel, started slots cannot be booked | `Booking.clean()`, called by `Booking.book()` for the site and the API |
| BR-7 only allowed status changes | `Booking.TRANSITIONS` and `Booking.status_error()`, used by `Booking.change_status()` on the site and by `Booking.clean()` in the admin panel |
| BR-8 review only after done, one per booking | `Review.clean()`, one to one field, `review_create` view |
| BR-9 permissions by role | `role_required` decorator, `IsStudent` API permission |
| BR-10 users work with their own data | every query filters by `request.user` (`get_object_or_404(..., tutor=request.user)`) |

Booking status changes:

| From | To | Who |
|---|---|---|
| pending | confirmed | tutor, before the session starts |
| pending | cancelled | student or tutor (reject) |
| confirmed | done | tutor, after the session ends |
| confirmed | cancelled | student or tutor, before the session starts |

Anything else, for example done to pending, is rejected with an error message. A request the tutor did not answer before the session time is shown as expired and can only be cancelled. A student also cannot have two active sessions at the same time.

Two requests at the same moment: `Booking.book()` and `Booking.change_status()` lock the rows with `select_for_update()` inside `transaction.atomic()`, then check the rules again on the fresh data. SQLite has no row locks, so there `transaction_mode` is `IMMEDIATE` in `settings.py` and the second request waits for the first one.

Dashboard charts: `sessions_per_week()` in `tutoring/views.py` counts the finished sessions of the last 8 weeks, and `Count("enrollments")` counts the students per course. The page has the numbers in two small tables, `static/js/charts.js` reads them and draws the bars with [Chart.js](https://www.chartjs.org) 4.6.4 (MIT, saved in `static/js/chart.umd.min.js`). Without JavaScript the tables are shown instead.

When a tutor deletes a free time that has cancelled bookings, the time is only marked with `is_removed`, so the students keep their history.

## Run it locally (Windows)

You need Python 3.10 or newer and MySQL Server.

1. Create the database in MySQL:

```sql
CREATE DATABASE edulink CHARACTER SET utf8mb4;
```

2. Get the code and install the packages:

```bash
git clone https://github.com/11yousef11/edulink.git
cd edulink
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in your values (`SECRET_KEY`, `DB_PASSWORD`, and `DEBUG=True` for local work). To try the project without MySQL, set `DB_ENGINE=sqlite` and skip step 1.

4. Create the tables and the demo data, then run. `seed_demo` adds free times for the next 5 weeks and can be run again later to add new ones:

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000

## Demo accounts

All demo accounts use the password `EduLink2027`.

| Username | Role |
|---|---|
| `admin` | Admin (opens /admin/) |
| `tutor` | Approved tutor (Sara Hamdan) |
| `student` | Student with enrollments and bookings |
| `newtutor` | Tutor waiting for approval, to try the approve action |

`tutor2`, `tutor3` and `student2` to `student6` fill the lists and the dashboard charts.

## REST API

| Method | Path | What it does | Who |
|---|---|---|---|
| GET | `/api/courses/` | Published courses (supports `?search=` and `?category=`) | Anyone |
| GET | `/api/courses/{id}/` | Course details with its lessons (lesson text only for enrolled students and the owner) | Anyone |
| GET | `/api/bookings/` | The current student's bookings | Student |
| POST | `/api/bookings/` | Create a booking | Student |
| POST | `/api/token/` | Get a token for a username and password | Anyone |

Requests that break a rule get 400, wrong role gets 403, missing objects get 404, and no login gets 401.

Examples:

```bash
curl https://ysawwan.pythonanywhere.com/api/courses/

curl https://ysawwan.pythonanywhere.com/api/courses/8/

curl -X POST https://ysawwan.pythonanywhere.com/api/token/ -d "username=student&password=EduLink2027"

curl -H "Authorization: Token YOUR_TOKEN" https://ysawwan.pythonanywhere.com/api/bookings/

curl -X POST -H "Authorization: Token YOUR_TOKEN" -d "slot=5&note=Help with forms" https://ysawwan.pythonanywhere.com/api/bookings/
```

Booking the same slot again returns:

```json
{"slot": ["This time slot is already booked."]}
```

## Extra features

- In site notifications: the student is notified when a booking is accepted, rejected, cancelled or done, and the tutor when a booking is requested, cancelled or reviewed, or when an admin approves the account. Both are notified when an admin changes a booking. The texts are in `tutoring/notices.py`, and the site, the API and the admin panel all use them.
- Token authentication for the API.
- Charts on the tutor dashboard with Chart.js: finished sessions of the last 8 weeks and students per course.

## Design

- Plain CSS in `static/css/style.css`, no framework. Works on phones, tablets and computers, in light and dark mode. The sun and moon button saves the choice in a `theme` cookie, and `accounts/context_processors.py` reads it back.
- A tutor can upload a cover for a course (PNG, JPG or WebP, up to 5 MB, checked in `Course.clean_cover()`). A course without one gets a drawing of its category from `static/img/covers`, picked in `courses/covers.py`.
- `static/js/pages.js` opens links and sends forms with `fetch`, so the browser does not reload. If the answer is the same page (a filter, a search, a form with an error) it changes only the parts that are different and moves the cards to their new place. If it is another page, the new content slides in while the old one fades out. Nothing waits for these animations, so every click works at once. The views are normal Django views, and the site works the same with JavaScript turned off.
- Sign up is one form shown in two steps. Continue and Back send the form with a `step` value, `signup_view` checks the fields of the first step and answers with the step to show, and the account is created only by the last button. An error opens the step that has it.
- `static/js/main.js` handles the theme button, the messages and the confirm window.
- The font is Instrument Sans (SIL Open Font License, `static/fonts/OFL.txt`).

## Deployment

The live site runs on PythonAnywhere with SQLite (`DB_ENGINE=sqlite`), `DEBUG=False`, and the secrets in a `.env` file that is not pushed to GitHub (see `.gitignore`).

On the Web tab, two static files mappings are needed: `/static/` to `staticfiles` and `/media/` to `media`. Django serves uploaded covers itself only when `DEBUG=True`.
