# Vocabulary Quest

A Python desktop application for learning vocabulary using the Gemini API, taking a quiz, and reviewing learning history saved in SQLite.

## Features

- Choose a language and topic; generate ten vocabulary words with pronunciation, English translations and example sentences.
- Generate five multiple-choice questions based on the lesson, calculate the score in Python, and display correct answers.
- Save lessons and the latest quiz score for each lesson in a local SQLite database.
- Review saved vocabulary and scores using a Tkinter interface.

## Setup (macOS)

1. Install Python 3.11 or newer from https://www.python.org/downloads/macos/.
2. Open the project folder in a terminal and run:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   cp .env.example .env
   ```

3. Create an API key at https://aistudio.google.com/apikey. Edit the local `.env` file and replace `paste_your_key_here` with your key. Select a supported Gemini model with access under your project if the default model is unavailable. Never commit `.env`.
4. Check Tkinter with `python -m tkinter`, close the test window, then run:

   ```bash
   python main.py
   ```

SQLite creates `vocabulary.db` automatically. An internet connection is required for generating lessons and quizzes; history can be viewed offline.

## Files

- `main.py`: Tkinter application and interaction flow.
- `gemini_api.py`: Gemini requests, response validation, and scoring.
- `database.py`: SQLite storage and retrieval.
- `test_project.py`: Offline tests for scoring, response processing and database operations.

Run offline tests using `python -m unittest -v`.

## Demonstration video

## Demonstration Video

[Download the application demonstration video](https://github.com/aungkhantkyaw-engr/Vocabulary-Quest/releases/download/v1.0/Python.Project.Recording.mp4)

Replace the placeholder with the accessible link to your recorded demonstration before submitting.
