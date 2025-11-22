from llama_cpp import Llama
import fitz  # PyMuPDF
import random

# Load the LLaMA model



MODEL_PATH = r"C:\Users\WELCOME\ai_quiz_app\models\llama-2-7b-chat-hf-q4_k_m.gguf" # Update path if needed
llm = Llama(model_path=MODEL_PATH, n_ctx=2048)

# Function to extract text from PDF
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

# Function to generate questions using LLaMA
def generate_questions_from_text(text):
    sentences = text.split('. ')
    random_segments = random.sample(sentences, min(5, len(sentences)))

    prompt = (
        "Generate exactly 5 multiple-choice questions (MCQs) based on the text below.\n"
        "Each question must have 4 options (a, b, c, d), with one correct answer marked '(Correct)'.\n\n"
        "Format:\n"
        "1. [Question]\n"
        "a. [Option]\n"
        "b. [Option]\n"
        "c. [Option] (Correct)\n"
        "d. [Option]\n\n"
        "Text:\n"
        f"{' '.join(random_segments)}\n\n"
        "Questions:\n"
    )

    # Increase max_tokens and use a stop condition that won't trigger early
    output = llm(prompt, max_tokens=1500, stop=["###"])  # Stop on "###" to avoid truncation
    return output["choices"][0]["text"].strip()

if __name__ == "__main__":
    path = input("Enter the full path to the PDF file: ")
    content = extract_text_from_pdf(path)
    print("\n--- Generating Questions ---\n")
    questions = generate_questions_from_text(content)
    print(questions)
