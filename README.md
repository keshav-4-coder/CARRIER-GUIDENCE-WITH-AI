# PathFinders

Career guidance for students in Nepal. Talk to an AI mentor, get a step-by-step roadmap you can tick off, and book an hour with a real person.

![Home page](docs/home.png)

| AI mentor | Your trail |
| --- | --- |
| ![AI mentor](docs/mentor.png) | ![Trail](docs/trail.png) |

## What it does

- An AI mentor that asks questions, remembers the conversation and builds a roadmap for the career that fits
- Roadmaps saved to each account, with progress and a print view
- Mentor profiles that staff approve before they appear
- Booking by free hour, with emails when a session is requested, confirmed, completed or cancelled
- Ratings that only count from completed sessions
- A staff page for mentors, sessions and people

## Built with

React 19 and Vite. Django 5.2, Django REST Framework and JWT sign-in. The Gemini API or the Claude API for the mentor. SQLite on your computer, PostgreSQL online.

## Run it

You need Python 3.11 or newer and Node.js 20.19 or newer.

```bash
cd myproject-backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then add your GEMINI_API_KEY or ANTHROPIC_API_KEY
python manage.py migrate
python manage.py seed_demo      # example mentors
python manage.py createsuperuser
python manage.py runserver
```

In a second terminal:

```bash
cd myproject-frontend
npm install
npm run dev
```

Open http://localhost:5173. Without an API key everything works except the AI mentor.

## Test it

```bash
cd myproject-backend && python manage.py test
cd myproject-frontend && npm run lint && npm run build
```

The tests never call the real AI service.

## Put it online

Two free accounts are enough: [Neon](https://neon.com) for the database and [Render](https://render.com) for the site.

1. In Neon, create a project and copy its connection string. It starts with `postgresql://`.
2. In Render, create a Blueprint from this repository. It reads `render.yaml`.
3. When asked, paste the connection string as `DATABASE_URL`, and add your `GEMINI_API_KEY` (free plan) or `ANTHROPIC_API_KEY`. One is enough, and Gemini is used first. `GOOGLE_CLIENT_ID` is optional.

Render has free databases too, but they are deleted after about a month.

## How it is organised

```
myproject-backend/
  accounts/   sign-up, sign-in, profiles
  chat/       the AI mentor (mentor.py), conversations, roadmaps
  mentors/    mentor profiles, bookings, emails
  tests/
myproject-frontend/src/
  pages/      one file per page
  api.js      every request to the backend
  Trail.jsx   the roadmap drawing
```

## Design decisions

**The AI returns data, not just text.** Each reply follows a fixed schema with a message and an optional roadmap, so the site can draw the roadmap and track progress.

**A failed answer saves nothing.** The question and the reply are stored together, and the student's text goes back in the box.

**The database prevents double booking.** A unique rule on mentor, date and time covers two students booking at the same moment. Cancelling frees the slot.

**Students only see their own data.** Conversations are not shown on the staff pages. Mentor emails are private.

## Limits

- The mentor can be wrong about fees, dates and cut-off marks. It says so and tells students to check.
- Mentors do not have their own sign-in yet. Staff confirm sessions for them.

## Who runs it

[Keshav Thapa](https://github.com/keshav-4-coder). It began as a university group project of three, where he was the full-stack developer. He updates and runs it now.
