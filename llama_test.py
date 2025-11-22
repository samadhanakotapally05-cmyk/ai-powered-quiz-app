from llama_cpp import Llama

# Update this path to where you saved the model
MODEL_PATH = r"C:\Users\WELCOME\ai_quiz_app\models\llama-2-7b-chat-hf-q4_k_m.gguf"

# Load model
llm = Llama(model_path=MODEL_PATH, n_ctx=2048)

# Generate a simple test response
output = llm("Q: What is Python?\nA:", max_tokens=100, stop=["\n"])
print(output["choices"][0]["text"].strip())
