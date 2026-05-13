from flask import Flask, request, jsonify
import subprocess
from flask_cors import CORS
app = Flask(__name__)
CORS(app)

@app.route('/run', methods=['POST'])
def run_pipeline():
    data = request.json
    run_id = data.get('run_id')

    if not run_id:
        return jsonify({'error': 'Missing run_id'}), 400

    try:
        # Run server_to_local.py to transfer data
        subprocess.run(['python', 'server_to_local.py', run_id], check=True)

        # Run tfeds_runs.py to process data
        subprocess.run(['python', '-c',
                        f"from tfeds_runs import TfedsEdeblockRuns; TfedsEdeblockRuns('{run_id}').data_collection()"],
                       check=True)

        return jsonify({'message': 'Process completed successfully'}), 200
    except subprocess.CalledProcessError as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
