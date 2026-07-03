# 🤖 Multi-Model AI Comparator

A Streamlit web app that compares multiple Large Language Models (LLMs) like GPT-4o Mini and DeepSeek in real-time.

It compares:
- ⚡ Response speed (latency)
- 💰 Cost per request
- 🔢 Token usage
- 🧠 Answer quality

---

## 🚀 Features

- Compare multiple LLMs at once
- Real-time API calls via OpenRouter
- Latency measurement
- Cost estimation per model
- Token usage tracking
- Beautiful Streamlit dashboard
- Interactive Plotly charts
- Winner detection (Fastest & Cheapest model)

---

## 🛠️ Tech Stack

- Python 🐍
- Streamlit 🎨
- OpenRouter API 🤖
- Plotly 📊
- Pandas 📑

---

## 📁 Project Structure

multimodel-app/
│── app.py
│── main.py
│── ui.py (optional)
│── .env
│── requirements.txt
│── README.md

---

## ⚙️ Setup Instructions

### 1. Clone repo

git clone https://github.com/your-username/multimodel-app.git
cd multimodel-app

### 2. Install dependencies

pip install -r requirements.txt

### 3. Add API key

Create a `.env` file:

OPENROUTER_API_KEY=your_api_key_here

### 4. Run the app

streamlit run app.py

---

## 🔑 API Used

OpenRouter API  
https://openrouter.ai/

Supports:
- GPT-4o Mini
- DeepSeek Chat
- Claude (if enabled)

---

## 📊 Output

- Model comparison
- Latency chart
- Cost chart
- Token usage chart
- Best model detection

---

## 🏆 Goal

LLM benchmarking + API integration + UI dashboard

---

## 👨‍💻 Author

Ruthwika Thota

---

## ⭐ If you like this project

Give a ⭐ on GitHub
