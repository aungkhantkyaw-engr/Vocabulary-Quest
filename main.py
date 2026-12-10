# Vocabulary Quest - Main application
# A Tkinter language-learning application using Gemini and SQLite.

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

import database
import gemini_api


class Window:
    """Manage the vocabulary, quiz, and history screens."""

    def __init__(self, window):
        """Set up the main window and application state."""
        self.window = window
        self.window.title('Vocabulary Quest')
        self.window.geometry('850x650')
        self.window.minsize(620, 470)
        self.words = []
        self.session_id = None
        self.lesson_language = ''
        self.questions = []
        self.answers = []

        database.initialize_database()
        panel = ttk.Frame(window, padding=20)
        panel.pack(fill='both', expand=True)
        ttk.Label(panel, text='Vocabulary Quest', font=('Helvetica', 25, 'bold')).pack(anchor='w')
        ttk.Label(panel, text='Learn new words, test yourself, and track your progress.').pack(anchor='w', pady=(0, 15))

        controls = ttk.Frame(panel)
        controls.pack(fill='x', pady=5)
        ttk.Label(controls, text='Language:').grid(row=0, column=0, sticky='w')
        self.language = ttk.Combobox(controls, values=['Mandarin Chinese', 'Spanish', 'French',
            'Japanese', 'Korean', 'Burmese', 'Portuguese', 'German'], width=20)
        self.language.set('Mandarin Chinese')
        self.language.grid(row=0, column=1, padx=(6, 16), sticky='ew')
        ttk.Label(controls, text='Topic:').grid(row=0, column=2, sticky='w')
        self.topic = ttk.Combobox(controls, values=['Everyday Conversations', 'Food', 'Travel',
            'School', 'Work', 'Shopping', 'Engineering'], width=23)
        self.topic.set('Everyday Conversations')
        self.topic.grid(row=0, column=3, padx=6, sticky='ew')
        controls.columnconfigure(1, weight=1)
        controls.columnconfigure(3, weight=1)

        buttons = ttk.Frame(panel)
        buttons.pack(fill='x', pady=10)
        self.generate_button = ttk.Button(buttons, text='Generate Vocabulary', command=self.learn)
        self.generate_button.pack(side='left', padx=(0, 6))
        self.quiz_button = ttk.Button(buttons, text='Take Quiz', command=self.start_quiz, state='disabled')
        self.quiz_button.pack(side='left', padx=6)
        ttk.Button(buttons, text='View History', command=self.show_history).pack(side='left', padx=6)
        self.output = scrolledtext.ScrolledText(panel, wrap='word', font=('Helvetica', 13), padx=12, pady=12)
        self.output.pack(fill='both', expand=True, pady=(5, 10))
        self.status = tk.StringVar(value='Ready')
        ttk.Label(panel, textvariable=self.status).pack(anchor='w')
        self.display('Choose a language and topic, then click Generate Vocabulary.')

    def display(self, text):
        """Replace the read-only main output with the given text."""
        self.output.configure(state='normal')
        self.output.delete('1.0', 'end')
        self.output.insert('end', text)
        self.output.configure(state='disabled')

    def format_words(self, words):
        """Format vocabulary dictionaries as readable learning notes."""
        lines = []
        for number, word in enumerate(words, 1):
            lines.append(f"{number}. {word['word']} ({word['pronunciation']})\n"
                         f"Meaning: {word['translation']}\n"
                         f"Example: {word['sentence']}\n"
                         f"English: {word['sentence_translation']}\n")
        return '\n'.join(lines)

    def learn(self):
        """Get a new lesson from Gemini, display it, and save it in SQLite."""
        language, topic = self.language.get().strip(), self.topic.get().strip()
        if not language or not topic:
            messagebox.showwarning('Missing input', 'Please enter a language and topic.')
            return
        self.status.set('Generating vocabulary with Gemini...')
        self.window.update_idletasks()
        try:
            words = gemini_api.generate_vocabulary(language, topic)
            session_id = database.save_session(language, topic, words)
        except Exception as error:
            self.show_error(error)
            return
        self.words, self.session_id, self.lesson_language = words, session_id, language
        self.display(f'{language} | {topic}\n\n' + self.format_words(words))
        self.quiz_button.configure(state='normal')
        self.status.set('10 words generated and saved. Ready for the quiz.')

    def show_error(self, error):
        """Show a useful error without displaying private API credentials."""
        self.status.set('Request failed. Please try again.')
        if isinstance(error, ValueError) and 'GEMINI_API_KEY' in str(error):
            detail = 'Set GEMINI_API_KEY in your private .env file first.'
        else:
            code = getattr(error, 'code', None)
            detail = f'Error: {type(error).__name__}'
            if isinstance(code, int):
                detail += f' (status {code})'
            detail += '\nCheck your API key, model, quota, internet connection, and try again.'
        messagebox.showerror('Vocabulary Quest', detail)

    def start_quiz(self):
        """Request five questions about the current lesson and open the quiz."""
        self.status.set('Generating quiz with Gemini...')
        self.window.update_idletasks()
        try:
            self.questions = gemini_api.generate_quiz(self.lesson_language, self.words)
        except Exception as error:
            self.show_error(error)
            return
        self.answers = []
        self.quiz = tk.Toplevel(self.window)
        self.quiz.title('Vocabulary Quiz')
        self.quiz.geometry('650x410')
        self.quiz.transient(self.window)
        self.quiz.grab_set()
        self.quiz.protocol('WM_DELETE_WINDOW', self.cancel_quiz)
        self.quiz_panel = ttk.Frame(self.quiz, padding=20)
        self.quiz_panel.pack(fill='both', expand=True)
        self.status.set('Quiz in progress.')
        self.show_question()

    def cancel_quiz(self):
        """Close an unfinished quiz without saving an incomplete score."""
        self.quiz.destroy()
        self.status.set('Quiz canceled. You can try again.')

    def show_question(self):
        """Display the next quiz question and four answer options."""
        for widget in self.quiz_panel.winfo_children():
            widget.destroy()
        index = len(self.answers)
        question = self.questions[index]
        ttk.Label(self.quiz_panel, text=f'Question {index + 1} of {len(self.questions)}',
                  font=('Helvetica', 16, 'bold')).pack(anchor='w', pady=(0, 10))
        ttk.Label(self.quiz_panel, text=question['question'], wraplength=570).pack(anchor='w', pady=(0, 15))
        self.selected = tk.IntVar(value=-1)
        for number, option in enumerate(question['options']):
            ttk.Radiobutton(self.quiz_panel, text=option, variable=self.selected, value=number).pack(anchor='w', pady=6)
        label = 'Submit Quiz' if index == len(self.questions) - 1 else 'Next Question'
        ttk.Button(self.quiz_panel, text=label, command=self.next_question).pack(anchor='e', pady=15)

    def next_question(self):
        """Save the selected answer, then advance or score the quiz."""
        answer = self.selected.get()
        if answer == -1:
            messagebox.showwarning('Choose an answer', 'Select an option first.', parent=self.quiz)
            return
        self.answers.append(answer)
        if len(self.answers) < len(self.questions):
            self.show_question()
        else:
            self.finish_quiz()

    def finish_quiz(self):
        """Calculate the score in Python and save and display the results."""
        score = gemini_api.calculate_score(self.questions, self.answers)
        total = len(self.questions)
        lines = [f'Final Score: {score}/{total} ({score / total:.0%})\n']
        for i, (question, answer) in enumerate(zip(self.questions, self.answers), 1):
            correct = question['correct_index']
            result = 'Correct' if answer == correct else 'Incorrect'
            lines.append(f"{i}. {question['question']}\nYour answer: {question['options'][answer]} ({result})\n"
                         f"Correct answer: {question['options'][correct]}\n")
        self.quiz.destroy()
        self.display('\n'.join(lines))
        try:
            database.save_score(self.session_id, score, total)
        except Exception as error:
            self.show_error(error)
            return
        self.status.set(f'Quiz complete. Score {score}/{total} saved in SQLite.')

    def show_history(self):
        """Retrieve and display past learning sessions and saved scores."""
        try:
            records = database.get_sessions()
        except Exception as error:
            self.show_error(error)
            return
        if not records:
            self.display('No saved lessons yet. Generate vocabulary to begin.')
            return
        lines = ['Learning History\n']
        for record in records:
            score = 'Not taken' if record['score'] is None else f"{record['score']}/{record['total']}"
            lines.append(f"Session {record['id']} | {record['created_at']} UTC\n"
                         f"{record['language']} | {record['topic']}\nQuiz score: {score}\n\n"
                         + self.format_words(record['vocabulary']) + '\n' + '=' * 50 + '\n')
        self.display('\n'.join(lines))
        self.status.set(f'{len(records)} saved session(s).')


def main():
    """Start the application and run the Tkinter event loop."""
    root = tk.Tk()
    Window(root)
    root.mainloop()


if __name__ == '__main__':
    main()
