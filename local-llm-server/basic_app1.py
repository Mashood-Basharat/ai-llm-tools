from flask import Flask

app = Flask(__name__)

@app.route("/")
def status():
    return "<h1>We are about to Start Local Server LLM!!!!</h1>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
