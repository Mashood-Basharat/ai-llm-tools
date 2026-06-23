from flask import Flask, render_template, request, jsonify, Response
import requests
import json

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/stream_chat', methods=['POST'])
def stream_chat():
    try:
        user_message = request.json.get('message', '')
        
        if not user_message.strip():
            return jsonify({'error': 'Empty message'}), 400
        
        system_prompt = """You are a helpful AI assistant. Give one or two line answer when detail is not required. Keep responses concise but complete. Format your responses when needed."""

        full_prompt = f"{system_prompt}\nUser: {user_message}"
        
        def generate():
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": "phi3.5", "prompt": full_prompt, "stream": True},
                stream=True
            )
            
            for line in response.iter_lines():
                if line:
                    try:
                        chunk = json.loads(line)
                        if 'response' in chunk:
                            yield json.dumps({'response': chunk['response']}) + '\n'
                    except json.JSONDecodeError:
                        continue
        
        return Response(generate(), mimetype='text/plain')
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)
