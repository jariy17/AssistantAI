from flask import Flask, request, jsonify
from assistant_agi import process, agent

app = Flask(__name__)

@app.route('/process', methods=['POST'])
def process_query():
    data = request.json
    if not data or 'query' not in data:
        return jsonify({'error': 'Missing query parameter'}), 400
    
    try:
        response = process(data['query'])
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat_query():
    data = request.json
    if not data or 'query' not in data:
        return jsonify({'error': 'Missing query parameter'}), 400
    
    try:
        response = agent.chat(data['query'])
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def run_server():
    """Entry point for the console script"""
    app.run(host='0.0.0.0', port=5000)

if __name__ == '__main__':
    run_server()
