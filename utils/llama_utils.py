import re
import random
from typing import List, Dict, Union
from llama_cpp import Llama

MODEL_PATH = r"C:\Users\WELCOME\ai_quiz_app\models\llama-2-7b-chat-hf-q4_k_m.gguf"
llm = Llama(model_path=MODEL_PATH, n_ctx=2048)

def parse_mcq_output(text):
    questions = []
    blocks = re.split(r'\n(?=\d+\.\s)', text.strip())

    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 5:
            continue

        question = lines[0].strip()
        options = {}
        correct_answer = ""
        explanation = ""

        for line in lines[1:5]:
            match = re.match(r'^([a-dA-D])\.\s+(.*?)(?:\s*\(Correct\))?$', line.strip())
            if match:
                key, val = match.groups()
                val = val.strip()
                options[key.lower()] = val
                if '(Correct)' in line:
                    correct_answer = val

        for line in lines[5:]:
            if line.strip().lower().startswith("explanation:"):
                explanation = line.split(":", 1)[-1].strip()
                break

        if not correct_answer:
            correct_answer = list(options.values())[0]

        items = list(options.items())
        random.shuffle(items)

        shuffled_options = {}
        new_correct_answer = ""
        for idx, (key, value) in enumerate(items):
            new_key = chr(ord('a') + idx)
            shuffled_options[new_key] = value
            if value == correct_answer:
                new_correct_answer = value

        questions.append({
            'type': 'mcq',
            'question': question,
            'options': shuffled_options,
            'correct': new_correct_answer,
            'explanation': explanation
        })

    return questions

def parse_fill_in_blank_output(text):
    questions = []
    blocks = re.split(r'\n(?=\d+\.\s)', text.strip())

    for block in blocks:
        lines = block.strip().split('\n')
        if not lines:
            continue
        match = re.match(r'^(\d+)\.\s*(.*?)\s*Answer:\s*(.*?)$', block.strip(), re.IGNORECASE)
        if match:
            _, question_text, answer = match.groups()
            questions.append({
                'type': 'fill_in_the_blank',
                'question': question_text.strip(),
                'answer': answer.strip()
            })

    return questions

def generate_prompt(text_or_topic, question_type="mcq", from_topic=False):
    base_intro = f"Generate exactly 5 {question_type.upper()} questions "
    base_intro += f"based on the topic '{text_or_topic}'." if from_topic else "based on the text below."

    if question_type == "mcq":
        prompt = (
            f"{base_intro}\n"
            "Each question must have 4 options (a, b, c, d), and mark the correct option with '(Correct)'.\n"
            "Also include a brief explanation.\n\n"
            "Format:\n"
            "1. [Question]\n"
            "a. [Option]\n"
            "b. [Option]\n"
            "c. [Option] (Correct)\n"
            "d. [Option]\n"
            "Explanation: [Explanation]\n\n"
        )
    elif question_type == "fill_in_the_blank":
        prompt = (
            f"{base_intro}\n"
            "Each question must be a fill-in-the-blank format with a clearly indicated answer.\n"
            "Example:\n"
            "1. The capital of France is _______. Answer: Paris\n\n"
            "Explanation: Paris is the capital city of France.\n\n"
        )
    else:
        raise ValueError("Unsupported question type. Choose 'mcq' or 'fill_in_the_blank'.")

    if not from_topic:
        prompt += f"Text:\n{text_or_topic}\n\n"

    prompt += "Questions:\n"
    return prompt

def generate_questions(input_text, question_type="mcq", from_topic=False):
    # Use 5 random segments if input is large
    if not from_topic:
        sentences = input_text.split('. ')
        input_text = ' '.join(random.sample(sentences, min(5, len(sentences))))

    prompt = generate_prompt(input_text, question_type, from_topic)
    response = llm(prompt, max_tokens=2000, stop=["###"])
    raw_output = response["choices"][0]["text"].strip()

    if question_type == "mcq":
        return parse_mcq_output(raw_output)
    elif question_type == "fill_in_the_blank":
        return parse_fill_in_blank_output(raw_output)

# Usage examples:
# generate_questions("Functions of Financial Markets", question_type="mcq", from_topic=True)
# generate_questions(pdf_text, question_type="fill_in_the_blank", from_topic=False)