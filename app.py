import os
from flask import Flask, render_template, request, send_file
from core_pipeline import smart_reframe_to_vertical

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    # Renders the front-end file upload page
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_video():
    if 'video' not in request.files:
        return "No video uploaded", 400
        
    file = request.files['video']
    if file.filename == '':
        return "No selected file", 400

    # Save the uploaded file locally
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(input_path)
    
    output_filename = "short_" + file.filename
    output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
    
    # Let's mock a cut for now: trimming a 30 second clip from timestamp 10.0 to 40.0
    # In your final version, you'll pass Whisper & LLM outputs directly here!
    start_time = 10.0
    end_time = 40.0
    
    try:
        # Run our smart close-up crop script
        smart_reframe_to_vertical(input_path, output_path, start_time, end_time)
        
        # Automatically download the finished, framed short file onto the user's browser
        return send_file(output_path, as_attachment=True)
    except Exception as e:
        return f"Error processing video: {str(e)}", 500

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True, port=5000)