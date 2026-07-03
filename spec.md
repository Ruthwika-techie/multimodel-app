# Spec — Multi-Model Comparison Tool

## Goal

Compare responses from multiple LLMs using OpenRouter.

The application should send the same question to multiple models and display:

* Answer
* Latency
* Token usage
* Estimated cost

This helps compare model quality, speed, and pricing.

---

## Input

* A single question (hardcoded initially)
* Later versions may accept user input

Example:

What is Retrieval Augmented Generation (RAG)?

---

## Models

Use the following OpenRouter models:

* qwen/qwen-3
* deepseek/deepseek-chat-v3

---

## Output (Per Model)

Display:

* Model name
* Answer text
* Latency (seconds)
* Input tokens
* Output tokens
* Estimated cost (USD)

Example:

Model: DeepSeek

Latency: 1.2s

Input Tokens: 25

Output Tokens: 180

Cost: $0.0004

Answer:
...

---

## Pipeline

1. Load OPENROUTER_API_KEY from .env
2. Define a question string
3. Send the same question to every model
4. Measure latency for each request
5. Read token usage from the API response
6. Calculate estimated cost
7. Print the results

---

## Error Handling

* Wrap every model call in try/except
* If one model fails:

  * Print the error
  * Continue with remaining models
* Never stop the program because of one failed model

---

## MVP (Version 1)

Requirements:

* Load API key from .env
* Call DeepSeek
* Call Qwen
* Print both answers

Do NOT include:

* Streamlit
* Cost calculation
* Token tracking
* Latency measurement

---

## Version 2

Add:

* Latency measurement

---

## Version 3

Add:

* Input token count
* Output token count

---

## Version 4

Add:

* Cost calculation

---

## Version 5

Add:

* Streamlit UI

Features:

* Text input box
* Compare button
* Results displayed side by side

---

## Project Structure

multimodel-app/

├── .env

├── .gitignore

├── requirements.txt

├── spec.md

├── main.py

└── README.md

---

## Done When

* Same question is sent to both models
* Both answers are displayed
* One model failure does not stop the other
* API key is stored only in .env
* MVP runs successfully from terminal
