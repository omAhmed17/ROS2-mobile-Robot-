from flask import Flask, jsonify
import json
import os

app = Flask(__name__)

@app.route('/map')
def get_map():
    try:
        file_path = os.path.join(os.getcwd(), 'map.json')
        with open(file_path, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return {'error': str(e)}, 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
