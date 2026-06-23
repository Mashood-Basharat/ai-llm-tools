from flask import Flask, render_template, request, Response
import json

app = Flask(__name__, template_folder="templates")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/stream_chat", methods=["POST"])
def stream_chat():
    def generate():
        yield json.dumps({"response": "Your request is accepted"}) + "\n"

    return Response(generate(), mimetype="text/plain")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
