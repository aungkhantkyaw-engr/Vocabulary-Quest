# Vocabulary Quest

A Python desktop application for learning vocabulary using
the Gemini API, taking quizzes, and reviewing learning
history saved in SQLite.

## Features

- Select a language and topic.
- Generate ten vocabulary words with pronunciation,
  English translations, and example sentences.
- Generate five multiple-choice questions based on
  the vocabulary.
- Calculate quiz scores in Python and display correct answers.
- Save vocabulary and quiz results in a local SQLite database.
- Review previous learning sessions through a Tkinter interface.

## Setup (macOS)

1. Install Python 3.11 or newer from
   [python.org](https://www.python.org/downloads/macos/).

2. Open the project folder in Terminal and run:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   cp .env.example .env
   ```

3. Obtain a Gemini API key from
   [Google AI Studio](https://aistudio.google.com/apikey).
   Configure `GEMINI_API_KEY` in the local `.env` file.
   Select a supported Gemini model if the default model
   is unavailable. Keep `.env` private.

4. Verify Tkinter:

   ```bash
   python -m tkinter
   ```

5. Close the test window and launch the application:

   ```bash
   python main.py
   ```

The SQLite database (`vocabulary.db`) is created automatically.
An internet connection is required to generate vocabulary and
quizzes. Saved learning history can be accessed offline.

## Project Files

- `main.py`: Graphical user interface and application logic.
- `gemini_api.py`: Gemini API requests, response processing,
  and quiz scoring.
- `database.py`: SQLite database operations.
- `test_project.py`: Automated tests.
- `requirements.txt`: Required Python packages.
- `.env.example`: API configuration template.
- `.gitignore`: Excludes private and temporary files.

## Testing

Run the automated tests using:

```bash
python -m unittest -v
```

## Demonstration Video

[Download the application demonstration video](https://github.com/aungkhantkyaw-engr/Vocabulary-Quest/releases/download/v1.0/Python.Project.Recording.mp4)
