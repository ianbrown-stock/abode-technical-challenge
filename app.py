"""
Name Verification Application
A Flask web application with two independent components:
1. Target Name Generator - generates names from prompts
2. Name Verifier - verifies candidate names against the latest generated target name
"""

from flask import Flask, render_template, request, jsonify
import os
from name_generator import NameGenerator
from name_verifier import NameVerifier

app = Flask(__name__)

# Initialize components
generator = NameGenerator()
verifier = NameVerifier()

# Store the latest generated target name
latest_target_name = None


@app.route('/')
def index():
    """Main page with both generator and verifier interfaces"""
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_name():
    """Generate a target name from a user prompt"""
    global latest_target_name
    
    data = request.get_json()
    prompt = data.get('prompt', '').strip()
    
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        target_name = generator.generate(prompt)
        latest_target_name = target_name
        return jsonify({
            'target_name': target_name,
            'success': True
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/verify', methods=['POST'])
def verify_name():
    """Verify a candidate name against the latest generated target name"""
    global latest_target_name
    
    data = request.get_json()
    candidate_name = data.get('candidate_name', '').strip()
    
    if not candidate_name:
        return jsonify({'error': 'Candidate name is required'}), 400
    
    if latest_target_name is None:
        return jsonify({
            'error': 'No target name has been generated yet. Please generate a target name first.',
            'match': False,
            'confidence': 0.0,
            'explanation': 'No target name available for comparison'
        }), 400
    
    try:
        result = verifier.verify(candidate_name, latest_target_name)
        return jsonify({
            'match': result['match'],
            'confidence': result['confidence'],
            'explanation': result['explanation'],
            'target_name': latest_target_name,
            'candidate_name': candidate_name
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/latest', methods=['GET'])
def get_latest():
    """Get the latest generated target name"""
    global latest_target_name
    
    if latest_target_name is None:
        return jsonify({
            'target_name': None,
            'message': 'No target name has been generated yet'
        })
    
    return jsonify({
        'target_name': latest_target_name
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)

