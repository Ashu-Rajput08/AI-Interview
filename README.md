# Automated Interview System

## Overview

An automated voice-based interview platform designed to streamline introductory recruitment interviews. It conducts timed interviews using predefined spoken questions, automatically detects audio activity and silence, and records applicants' audio and video for recruiter review.

## Features

- Password-protected recruiter dashboard.
- Unique interview invitation links.
- Mandatory applicant registration and recording consent.
- Browser-based camera and microphone access.
- Automated text-to-speech interview questions.
- RMS-based audio activity and silence detection.
- Automatic question transitions.
- Ten-minute interview countdown timer.
- Continuous audio and video recording.
- Interview recording storage, playback and download.

## Tech Stack

- **Frontend:** HTML5, CSS3, JavaScript
- **Backend:** Python, Flask, Jinja2
- **Database:** SQLite
- **Voice Generation:** Web Speech API, Speech Synthesis API
- **Media Access:** MediaDevices API
- **Recording:** MediaRecorder API
- **Audio Processing:** Web Audio API, RMS
- **Authentication:** HTTP Basic Authentication
- **Configuration:** JSON

## Project Structure

```text
Matchpoint-Interview-Automatic/
├── app.py                # Backend and database logic
├── questions.json        # Interview questions
├── requirements.txt      # Python dependencies
├── START.bat             # Application launcher
├── README.md             # Project documentation
├── templates/
    ├── base.html         # Common layout and styling
    ├── dashboard.html    # Recruiter dashboard
    └── interview.html    # Interview interface and logic

```

## Installation and Execution

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:8502` in your browser.

Recruiter credentials are displayed in the terminal during startup.

Alternatively, Windows users can run `START.bat`.


