"""
Instagram Reel Optimizer
Converts any video to perfect Instagram Reels specs:
- 1080x1920 (9:16), H.264, AAC 48kHz, 5500kbps, 30fps, MP4
"""

import os
import subprocess
import json
from flask import Flask, request, render_template_string, send_file, jsonify
from werkzeug.utils import secure_filename
import threading

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024 * 1024  # 4GB max

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv', 'webm', 'flv', '3gp', 'wmv', 'm4v'}

progress_store = {}  # job_id -> progress info


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_video_info(input_path):
    """Get video metadata using ffprobe."""
    cmd = [
        'ffprobe', '-v', 'quiet', '-print_format', 'json',
        '-show_streams', '-show_format', input_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return None
    data = json.loads(result.stdout)
    info = {'duration': 0, 'width': 0, 'height': 0, 'fps': 0, 'size_mb': 0}
    for stream in data.get('streams', []):
        if stream.get('codec_type') == 'video':
            info['width'] = stream.get('width', 0)
            info['height'] = stream.get('height', 0)
            fps_str = stream.get('r_frame_rate', '0/1')
            try:
                num, den = fps_str.split('/')
                info['fps'] = round(int(num) / int(den), 2)
            except:
                info['fps'] = 0
    fmt = data.get('format', {})
    info['duration'] = round(float(fmt.get('duration', 0)), 2)
    info['size_mb'] = round(int(fmt.get('size', 0)) / (1024 * 1024), 2)
    return info


def optimize_reel(input_path, output_path, job_id):
    """
    Re-encode video to perfect Instagram Reels specs using FFmpeg.
    Target: 1080x1920, H.264, 5500kbps, 30fps, AAC 192kbps 48kHz, MP4
    """
    progress_store[job_id] = {'status': 'processing', 'progress': 0, 'message': 'Starting...'}

    # Get input video duration for progress tracking
    info = get_video_info(input_path)
    duration = info['duration'] if info else 0

    # Build FFmpeg command
    # vf filter: scale+pad to 1080x1920 with black bars if needed (no cropping)
    # fps=30: normalize frame rate
    # format=yuv420p: force 4:2:0 chroma (Instagram requirement)
    vf_filter = (
        "fps=30,"
        "scale=w=1080:h=1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,"
        "format=yuv420p"
    )

    cmd = [
        'ffmpeg', '-y',
        '-i', input_path,
        '-vf', vf_filter,
        '-c:v', 'libx264',
        '-preset', 'slow',          # better compression quality
        '-profile:v', 'high',        # H.264 High profile
        '-level', '4.0',
        '-b:v', '5500k',             # 5500 kbps video bitrate (sweet spot)
        '-maxrate', '6500k',
        '-bufsize', '11000k',
        '-c:a', 'aac',
        '-b:a', '192k',              # high quality audio
        '-ar', '48000',              # 48kHz sample rate
        '-ac', '2',                  # stereo
        '-movflags', '+faststart',   # web-optimized MP4 (moov atom first)
        '-pix_fmt', 'yuv420p',
        output_path
    ]

    process = subprocess.Popen(
        cmd,
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True,
        bufsize=1
    )

    # Parse FFmpeg progress from stderr
    for line in process.stderr:
        line = line.strip()
        if 'time=' in line and duration > 0:
            try:
                time_part = line.split('time=')[1].split(' ')[0]
                h, m, s = time_part.split(':')
                elapsed = int(h)*3600 + int(m)*60 + float(s)
                pct = min(int((elapsed / duration) * 100), 99)
                progress_store[job_id]['progress'] = pct
                progress_store[job_id]['message'] = f'Re-encoding... {pct}%'
            except:
                pass

    process.wait()

    if process.returncode == 0:
        out_info = get_video_info(output_path)
        progress_store[job_id] = {
            'status': 'done',
            'progress': 100,
            'message': 'Done!',
            'output_size_mb': out_info['size_mb'] if out_info else 0,
            'filename': os.path.basename(output_path)
        }
    else:
        progress_store[job_id] = {
            'status': 'error',
            'progress': 0,
            'message': 'FFmpeg failed. Check video format.'
        }


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Instagram Reel Optimizer</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Segoe UI', sans-serif;
    background: linear-gradient(135deg, #833ab4, #fd1d1d, #fcb045);
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }
  .card {
    background: white;
    border-radius: 20px;
    padding: 40px;
    max-width: 550px;
    width: 100%;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  }
  h1 { font-size: 1.8rem; color: #333; margin-bottom: 6px; }
  .subtitle { color: #888; font-size: 0.95rem; margin-bottom: 30px; }

  .specs-box {
    background: #f8f0ff;
    border-left: 4px solid #833ab4;
    border-radius: 8px;
    padding: 14px 18px;
    margin-bottom: 28px;
    font-size: 0.85rem;
    color: #555;
    line-height: 1.9;
  }
  .specs-box strong { color: #833ab4; }

  .drop-zone {
    border: 2px dashed #ccc;
    border-radius: 14px;
    padding: 40px 20px;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s;
    margin-bottom: 20px;
  }
  .drop-zone:hover, .drop-zone.dragover {
    border-color: #833ab4;
    background: #f8f0ff;
  }
  .drop-zone .icon { font-size: 2.5rem; margin-bottom: 10px; }
  .drop-zone p { color: #888; font-size: 0.95rem; }
  .drop-zone .file-name { color: #333; font-weight: 600; margin-top: 8px; font-size: 0.9rem; }
  #fileInput { display: none; }

  .info-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 20px;
    display: none;
  }
  .info-item {
    background: #f5f5f5;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 0.82rem;
  }
  .info-item label { color: #888; display: block; margin-bottom: 2px; }
  .info-item span { color: #333; font-weight: 600; }

  button.optimize-btn {
    width: 100%;
    padding: 14px;
    background: linear-gradient(135deg, #833ab4, #fd1d1d);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    display: none;
    transition: opacity 0.2s;
  }
  button.optimize-btn:hover { opacity: 0.9; }
  button.optimize-btn:disabled { opacity: 0.6; cursor: not-allowed; }

  .progress-wrap { display: none; margin-top: 20px; }
  .progress-bar-bg {
    background: #eee;
    border-radius: 999px;
    height: 12px;
    overflow: hidden;
    margin-bottom: 8px;
  }
  .progress-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #833ab4, #fd1d1d);
    border-radius: 999px;
    width: 0%;
    transition: width 0.4s;
  }
  .progress-msg { font-size: 0.88rem; color: #666; text-align: center; }

  .result-box {
    display: none;
    margin-top: 20px;
    background: #f0fff4;
    border: 1px solid #68d391;
    border-radius: 10px;
    padding: 16px 20px;
    text-align: center;
  }
  .result-box .check { font-size: 2rem; }
  .result-box p { color: #2d6a4f; margin: 6px 0; font-size: 0.9rem; }
  .download-btn {
    display: inline-block;
    margin-top: 12px;
    padding: 10px 28px;
    background: #2d6a4f;
    color: white;
    border-radius: 8px;
    text-decoration: none;
    font-weight: 600;
    font-size: 0.95rem;
  }

  .error-box {
    display: none;
    margin-top: 20px;
    background: #fff5f5;
    border: 1px solid #fc8181;
    border-radius: 10px;
    padding: 14px 18px;
    color: #c53030;
    font-size: 0.9rem;
    text-align: center;
  }
</style>
</head>
<body>
<div class="card">
  <h1>🎬 Reel Optimizer</h1>
  <p class="subtitle">Upload any video → get Instagram-ready MP4 in highest quality</p>

  <div class="specs-box">
    <strong>Output Specs:</strong><br>
    📐 1080 × 1920 px &nbsp;|&nbsp; 9:16 vertical<br>
    🎞️ H.264 High · 5500 kbps · 30 FPS<br>
    🔊 AAC · 192 kbps · 48 kHz stereo<br>
    📦 MP4 (web-optimized, faststart)
  </div>

  <div class="drop-zone" id="dropZone" onclick="document.getElementById('fileInput').click()">
    <div class="icon">📁</div>
    <p>Click or drag & drop your video here</p>
    <p style="font-size:0.8rem;margin-top:6px;">MP4, MOV, AVI, MKV, WEBM and more</p>
    <div class="file-name" id="fileName"></div>
  </div>
  <input type="file" id="fileInput" accept="video/*">

  <div class="info-grid" id="infoGrid">
    <div class="info-item"><label>Resolution</label><span id="iRes">-</span></div>
    <div class="info-item"><label>Duration</label><span id="iDur">-</span></div>
    <div class="info-item"><label>FPS</label><span id="iFps">-</span></div>
    <div class="info-item"><label>File Size</label><span id="iSize">-</span></div>
  </div>

  <button class="optimize-btn" id="optimizeBtn" onclick="startOptimize()">
    ⚡ Optimize for Instagram
  </button>

  <div class="progress-wrap" id="progressWrap">
    <div class="progress-bar-bg">
      <div class="progress-bar-fill" id="progressFill"></div>
    </div>
    <div class="progress-msg" id="progressMsg">Processing...</div>
  </div>

  <div class="result-box" id="resultBox">
    <div class="check">✅</div>
    <p><strong>Optimization complete!</strong></p>
    <p id="resultInfo"></p>
    <a class="download-btn" id="downloadLink" href="#">⬇️ Download Optimized Reel</a>
  </div>

  <div class="error-box" id="errorBox"></div>
</div>

<script>
let selectedFile = null;
let jobId = null;
let pollInterval = null;

const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');

dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('dragover'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('dragover');
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});
fileInput.addEventListener('change', e => {
  if (e.target.files[0]) handleFile(e.target.files[0]);
});

async function handleFile(file) {
  selectedFile = file;
  document.getElementById('fileName').textContent = file.name;
  document.getElementById('errorBox').style.display = 'none';
  document.getElementById('resultBox').style.display = 'none';

  // Get video info
  const formData = new FormData();
  formData.append('video', file);
  try {
    const res = await fetch('/info', { method: 'POST', body: formData });
    const data = await res.json();
    if (data.success) {
      document.getElementById('iRes').textContent = data.width + 'x' + data.height;
      document.getElementById('iDur').textContent = data.duration + 's';
      document.getElementById('iFps').textContent = data.fps + ' fps';
      document.getElementById('iSize').textContent = data.size_mb + ' MB';
      document.getElementById('infoGrid').style.display = 'grid';
    }
  } catch(e) {}

  document.getElementById('optimizeBtn').style.display = 'block';
}

async function startOptimize() {
  if (!selectedFile) return;
  const btn = document.getElementById('optimizeBtn');
  btn.disabled = true;
  btn.textContent = 'Uploading...';

  document.getElementById('progressWrap').style.display = 'block';
  document.getElementById('resultBox').style.display = 'none';
  document.getElementById('errorBox').style.display = 'none';

  const formData = new FormData();
  formData.append('video', selectedFile);

  try {
    const res = await fetch('/upload', { method: 'POST', body: formData });
    const data = await res.json();
    if (data.job_id) {
      jobId = data.job_id;
      btn.textContent = 'Processing...';
      pollInterval = setInterval(checkProgress, 1500);
    } else {
      showError(data.error || 'Upload failed');
      btn.disabled = false;
      btn.textContent = '⚡ Optimize for Instagram';
    }
  } catch(e) {
    showError('Upload failed: ' + e.message);
    btn.disabled = false;
    btn.textContent = '⚡ Optimize for Instagram';
  }
}

async function checkProgress() {
  if (!jobId) return;
  try {
    const res = await fetch('/progress/' + jobId);
    const data = await res.json();
    document.getElementById('progressFill').style.width = data.progress + '%';
    document.getElementById('progressMsg').textContent = data.message;

    if (data.status === 'done') {
      clearInterval(pollInterval);
      document.getElementById('progressWrap').style.display = 'none';
      document.getElementById('resultBox').style.display = 'block';
      document.getElementById('resultInfo').textContent =
        'Output size: ' + data.output_size_mb + ' MB · Ready to post on Instagram!';
      document.getElementById('downloadLink').href = '/download/' + jobId;
      const btn = document.getElementById('optimizeBtn');
      btn.disabled = false;
      btn.textContent = '⚡ Optimize for Instagram';
    } else if (data.status === 'error') {
      clearInterval(pollInterval);
      document.getElementById('progressWrap').style.display = 'none';
      showError(data.message);
      const btn = document.getElementById('optimizeBtn');
      btn.disabled = false;
      btn.textContent = '⚡ Optimize for Instagram';
    }
  } catch(e) {}
}

function showError(msg) {
  const box = document.getElementById('errorBox');
  box.textContent = '❌ ' + msg;
  box.style.display = 'block';
}
</script>
</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/info', methods=['POST'])
def video_info():
    if 'video' not in request.files:
        return jsonify({'success': False, 'error': 'No file'})
    file = request.files['video']
    if not allowed_file(file.filename):
        return jsonify({'success': False, 'error': 'Invalid format'})
    filename = secure_filename(file.filename)
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], 'info_' + filename)
    file.save(temp_path)
    info = get_video_info(temp_path)
    os.remove(temp_path)
    if info:
        return jsonify({'success': True, **info})
    return jsonify({'success': False})


@app.route('/upload', methods=['POST'])
def upload():
    if 'video' not in request.files:
        return jsonify({'error': 'No file provided'})
    file = request.files['video']
    if not file.filename or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file format. Use MP4, MOV, AVI, MKV, WEBM, etc.'})

    import uuid
    job_id = str(uuid.uuid4())[:8]
    filename = secure_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], job_id + '_' + filename)
    output_name = job_id + '_instagram_reel.mp4'
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_name)

    file.save(input_path)
    progress_store[job_id] = {'status': 'queued', 'progress': 0, 'message': 'Queued...'}

    # Run FFmpeg in background thread
    t = threading.Thread(target=optimize_reel, args=(input_path, output_path, job_id))
    t.daemon = True
    t.start()

    return jsonify({'job_id': job_id})


@app.route('/progress/<job_id>')
def progress(job_id):
    data = progress_store.get(job_id, {'status': 'not_found', 'progress': 0, 'message': 'Job not found'})
    return jsonify(data)


@app.route('/download/<job_id>')
def download(job_id):
    data = progress_store.get(job_id, {})
    if data.get('status') != 'done':
        return 'Not ready', 404
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], data['filename'])
    if not os.path.exists(output_path):
        return 'File not found', 404
    return send_file(output_path, as_attachment=True, download_name='instagram_reel_optimized.mp4')


if __name__ == '__main__':
    print("\n🎬 Instagram Reel Optimizer running!")
    print("📌 Open: http://localhost:5000\n")
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
