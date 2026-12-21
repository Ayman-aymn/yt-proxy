from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'error': 'no url'}), 400
    try:
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            # إذا كان الفيديو مدمجاً، أعد رابط الفيديو
            if 'url' in info:
                return jsonify({
                    'url': info['url'],
                    'title': info.get('title', ''),
                    'ext': info.get('ext', 'mp4')
                })
            # وإلا، أعد رابط أفضل صيغة متاحة
            formats = info.get('formats', [])
            for f in reversed(formats):
                if f.get('url'):
                    return jsonify({
                        'url': f['url'],
                        'title': info.get('title', ''),
                        'ext': f.get('ext', 'mp4')
                    })
            return jsonify({'error': 'no format available'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
