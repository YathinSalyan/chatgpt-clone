from flask import Flask, render_template, jsonify, request
from flask_pymongo import PyMongo
from openai import OpenAI

# ✅ Directly include API key (use env vars for production)
client = OpenAI(api_key="enter your api key ")

app = Flask(__name__)
app.config["MONGO_URI"] = "mongodb://localhost:27017/chatgpt"
mongo = PyMongo(app)

@app.route("/")
def home():
    chats = mongo.db.chats.find({})
    myChats = [chat for chat in chats]
    print(myChats)
    return render_template("index.html", myChats=myChats)

@app.route("/api", methods=["GET", "POST"])
def qa():
    if request.method == "POST":
        print(request.json)
        question = request.json.get("question")
        chat = mongo.db.chats.find_one({"question": question})
        print(chat)
        if chat:
            data = {"question": question, "answer": f"{chat['answer']}"}
            return jsonify(data)
        else:
            # ✅ New Chat Completions API
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": question}
                ],
                max_tokens=256,
                temperature=0.7,
            )
            
            answer = response.choices[0].message.content.strip()
            print(answer)

            # ✅ Save Q&A to MongoDB
            mongo.db.chats.insert_one({"question": question, "answer": answer})

            data = {"question": question, "answer": answer}
            return jsonify(data)

    data = {"result": "Thank you! I'm just a machine learning model designed to respond to questions and generate text. Is there anything specific you'd like to ask or discuss?"}
    return jsonify(data)

app.run(debug=True, port=5001)
