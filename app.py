from flask import Flask, request, jsonify
import subprocess
import json

app = Flask(__name__)

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'error': 'no url'}), 400
    try:
        result = subprocess.run(
            ['yt-dlp', '-j', '--no-playlist', url],
            capture_output=True, text=True, timeout=60
        )
        info = json.loads(result.stdout)
        formats = info.get('formats', [])
        best = None
        for f in formats:
            if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                if best is None or f.get('height', 0) > best.get('height', 0):
                    best = f
        if best:
            return jsonify({'url': best['url'], 'title': info.get('title', '')})
        return jsonify({'error': 'no format'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
