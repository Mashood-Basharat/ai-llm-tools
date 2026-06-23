from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from main import generate_image

app = Flask(__name__)

# Create output folder if it doesn't exist
OUTPUT_FOLDER = 'output'
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        prompt = data.get('prompt', '')
        num_inference_steps = int(data.get('num_inference_steps', 10))
        guidance_scale = float(data.get('guidance_scale', 8.0))
       
        if not prompt:
            return jsonify({'error': 'Prompt is required'}), 400
       
        # Generate image using main.py function
        filename = generate_image(prompt, num_inference_steps, guidance_scale)
       
        return jsonify({
            'success': True,
            'image_url': f'/output/{filename}',
            'filename': filename
        })
   
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/output/<filename>')
def output_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
