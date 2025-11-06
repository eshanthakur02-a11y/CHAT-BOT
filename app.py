from flask import Flask, render_template, request, jsonify, Response
from openai import OpenAI
import os
import random
import time

# -----------------------------
# ⚙️ Initialize App & Client
# -----------------------------
app = Flask(__name__)

# ✅ Secure Flask App API key (for your own API protection)
API_KEY = os.getenv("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")

# ✅ OpenAI Client Setup
# 🔑 PASTE YOUR OPENAI API KEY HERE 👇
client = OpenAI(api_key="PASTE_YOUR_OPENAI_API_KEY_HERE")

# -----------------------------
# 🧠 Static Cybersecurity Data
# -----------------------------
CYBER_TOPICS = {
    "malware": "🦠 Malware is malicious software designed to damage or gain unauthorized access to systems. Examples include viruses, worms, and trojans. Avoid downloading unknown files and always keep antivirus software updated.",
    "phishing": "🎣 Phishing is a cyberattack that tricks users into revealing sensitive information via fake emails or messages. Always check sender addresses and never click suspicious links.",
    "ransomware": "💰 Ransomware encrypts your files and demands payment to unlock them. Regular backups and avoiding suspicious attachments can protect you.",
    "ddos": "🌐 A Denial-of-Service (DDoS) attack floods a server or network with traffic, making it unavailable. Protect systems using firewalls and load balancers.",
    "social engineering": "🕵️‍♂️ Social Engineering manipulates people into revealing confidential information. Always verify identities before sharing data or clicking links."
}

QUIZ_QUESTIONS = [
    {
        "question": "1️⃣ What does 'phishing' usually involve?",
        "options": ["Stealing data via fake emails", "Encrypting files", "Overloading a website", "Installing antivirus software"],
        "answer": "Stealing data via fake emails"
    },
    {
        "question": "2️⃣ What should you do if you receive a suspicious link?",
        "options": ["Click it to check", "Ignore and delete it", "Forward to all friends", "Enter your info to test"],
        "answer": "Ignore and delete it"
    },
    {
        "question": "3️⃣ Ransomware attacks usually ask victims to:",
        "options": ["Update their password", "Pay money to regain data access", "Restart their system", "Install security patches"],
        "answer": "Pay money to regain data access"
    },
    {
        "question": "4️⃣ A DDoS attack tries to:",
        "options": ["Steal data", "Overload a network or website", "Spy on users", "Fix vulnerabilities"],
        "answer": "Overload a network or website"
    },
    {
        "question": "5️⃣ Social Engineering mainly targets:",
        "options": ["People’s trust and behavior", "Firewalls", "Operating systems", "Hardware components"],
        "answer": "People’s trust and behavior"
    }
]

# -----------------------------
# 🔐 API Key Middleware
# -----------------------------
@app.before_request
def verify_api_key():
    if request.endpoint == "chat":  # Only protect /chat route
        key = request.headers.get("x-api-key") or (
            request.json.get("api_key") if request.is_json else None
        )
        if key != API_KEY:
            return jsonify({"error": "Unauthorized: Invalid or missing API key"}), 401

# -----------------------------
# 🏠 Home Route
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")

# -----------------------------
# 💬 Chat Route
# -----------------------------
@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message", "").lower().strip()
    if not user_msg:
        return jsonify({"reply": "⚠️ Please enter a message."})

    # 🔹 Static Responses
    for topic in CYBER_TOPICS.keys():
        if topic in user_msg:
            return jsonify({"reply": CYBER_TOPICS[topic]})

    # 🔹 Quiz Responses
    if "quiz" in user_msg or "mcq" in user_msg:
        quiz_text = "🧠 Cybersecurity Awareness Quiz!\n\n"
        for q in QUIZ_QUESTIONS:
            quiz_text += f"{q['question']}\n"
            for opt in q["options"]:
                quiz_text += f" - {opt}\n"
            quiz_text += "\n"
        quiz_text += "👉 Type 'show answers' to view the correct answers."
        return jsonify({"reply": quiz_text})

    if "answer" in user_msg or "show" in user_msg:
        answers_text = "✅ Correct Answers:\n"
        for q in QUIZ_QUESTIONS:
            answers_text += f"{q['question']} — {q['answer']}\n\n"
        return jsonify({"reply": answers_text})

    # 🔹 Dynamic AI-Generated Response using OpenAI
    def generate_ai_response():
        start = time.time()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            stream=True,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a friendly and knowledgeable cybersecurity assistant 🤖. "
                        "Explain cybersecurity topics, threats, prevention tips, and awareness using markdown and emojis. "
                        "If the question is unrelated, politely guide the user back to cybersecurity topics."
                    ),
                },
                {"role": "user", "content": user_msg},
            ],
        )

        for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
        print("Response time:", time.time() - start)

    return Response(generate_ai_response(), mimetype="text/plain")

# -----------------------------
# 🚀 Run Server
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5050)
