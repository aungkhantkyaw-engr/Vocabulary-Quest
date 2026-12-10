# Vocabulary Quest - Gemini API functions
# Generates vocabulary and quiz questions from user selections.

import json
import os
from pathlib import Path


def get_client():
    """Create a Gemini client using a key stored outside the source code."""
    from dotenv import load_dotenv
    from google import genai

    load_dotenv(Path(__file__).with_name('.env'))
    key = os.getenv('GEMINI_API_KEY')
    if not key or key == 'paste_your_key_here':
        raise ValueError('Set GEMINI_API_KEY in your private .env file first.')
    return genai.Client(api_key=key)


def generate_json(prompt, schema):
    """Request structured JSON from Gemini and convert it to Python data."""
    client = get_client()
    model = os.getenv('GEMINI_MODEL', 'gemini-4-hydrogen')
    with client:
        response = client.interactions.create(
            model=model,
            input=prompt,
            response_format={
                'type': 'text',
                'mime_type': 'application/json',
                'schema': schema
            }
        )
        return json.loads(response.output_text)


def generate_vocabulary(language, topic):
    """Generate and validate ten vocabulary dictionaries."""
    fields = ['word', 'pronunciation', 'translation', 'sentence', 'sentence_translation']
    schema = {
        'type': 'object',
        'properties': {'words': {'type': 'array', 'items': {
            'type': 'object',
            'properties': {field: {'type': 'string'} for field in fields},
            'required': fields
        }}},
        'required': ['words']
    }
    prompt = (
        f'Teach a beginner 10 distinct vocabulary words in {language} about {topic}. '
        'Include the word, its pronunciation (pinyin for Mandarin), English translation, '
        'a natural example sentence in the target language, and its English translation. '
        'Use short, accurate examples.'
    )
    words = generate_json(prompt, schema)['words']
    if len(words) != 10 or len({w['word'].strip().casefold() for w in words}) != 10:
        raise ValueError('Gemini did not return 10 distinct words. Please try again.')
    if any(not isinstance(w.get(f), str) or not w[f].strip() for w in words for f in fields):
        raise ValueError('Vocabulary is incomplete. Please try again.')
    return words


def generate_quiz(language, words):
    """Generate five multiple-choice questions using the learned words."""
    schema = {
        'type': 'object',
        'properties': {'questions': {'type': 'array', 'items': {
            'type': 'object',
            'properties': {
                'question': {'type': 'string'},
                'options': {'type': 'array', 'items': {'type': 'string'}},
                'correct_index': {'type': 'integer'}
            },
            'required': ['question', 'options', 'correct_index']
        }}},
        'required': ['questions']
    }
    prompt = (
        f'Create exactly 5 beginner multiple-choice questions about these {language} '
        'vocabulary words. Use translation and fill-in-the-blank questions. '
        'Each question must have four distinct options and exactly one correct answer. '
        'correct_index is the zero-based index (0, 1, 2, or 3) of the correct option. '
        'Vary the correct answer positions. Base every question on the supplied lesson:\n'
        + json.dumps(words, ensure_ascii=False)
    )
    questions = generate_json(prompt, schema)['questions']
    if len(questions) != 5:
        raise ValueError('Gemini did not return 5 questions. Please try again.')
    for q in questions:
        options = q['options']
        if (len(options) != 4 or len({o.strip().casefold() for o in options}) != 4
                or any(not o.strip() for o in options) or not q['question'].strip()
                or type(q['correct_index']) is not int or q['correct_index'] not in range(4)):
            raise ValueError('Gemini returned an invalid question. Please try again.')
    return questions


def calculate_score(questions, answers):
    """Count the user's correct answers using Python."""
    if len(questions) != len(answers):
        raise ValueError('Answer every question before submitting.')
    return sum(answer == question['correct_index']
               for question, answer in zip(questions, answers))
