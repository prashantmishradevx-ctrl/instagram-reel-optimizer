# 🎬 Instagram Reel Optimizer

> **Upload better. Look sharper. Get more views.**
> A Python-powered web tool that re-encodes any video to **perfect Instagram Reels quality** — so your content looks as good on Instagram as it does on your device.

---

## 📸 The Problem

Ever uploaded a Reel and it came out blurry or pixelated — even though the original video looked great? That's because **Instagram recompresses every video you upload**. If your video isn't in the right format before uploading, Instagram's compression makes it look much worse.

This tool fixes that. It converts your video to the exact specs Instagram prefers, so after their recompression, it still looks **crisp and sharp**.

---

## ✨ Features

- 🎞️ **Auto re-encodes** any video to Instagram-optimal specs
- 📐 **Smart resizing** — adds black bars instead of cropping (no content lost)
- 🌐 **Web-based UI** — drag & drop interface, no command line needed
- 📊 **Live progress bar** — see encoding % in real time
- 📥 **Instant download** — get your optimized MP4 with one click
- 🎵 **Audio preserved** — re-encodes to high quality AAC stereo
- 📦 **Supports all major formats** — MP4, MOV, AVI, MKV, WEBM, FLV, 3GP, WMV, M4V

---

## 🎯 Output Specs (Instagram Sweet Spot)

| Setting | Value | Why It Matters |
|---|---|---|
| 📐 Resolution | `1080 × 1920 px` | Instagram's native vertical canvas |
| 🎞️ Video Codec | `H.264 High Profile` | Instagram's preferred codec |
| ⚡ Video Bitrate | `5500 kbps` | Sweet spot — too high triggers harder recompression |
| 🎬 Frame Rate | `30 FPS` | Instagram standard, normalized before upload |
| 🔊 Audio Codec | `AAC Stereo` | Universally supported |
| 🎵 Audio Bitrate | `192 kbps` | High quality audio |
| 🎙️ Sample Rate | `48000 Hz` | Professional audio standard |
| 📦 Container | `MP4 (faststart)` | Web-optimized, moov atom first |
| 🎨 Chroma | `YUV 4:2:0` | Instagram requirement |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| 🐍 Backend | Python 3.8+ |
| 🌐 Web Framework | Flask |
| 🎬 Video Processing | FFmpeg (via subprocess) |
| 🖥️ Frontend | HTML5 + CSS3 + Vanilla JS |
| 📤 File Handling | Werkzeug |
| ⚙️ Processing | Python Threading (non-blocking) |

---

## 🚀 Getting Started

### Prerequisites

Make sure you have these installed:

- **Python 3.8+** → [python.org](https://www.python.org/downloads/)
- **FFmpeg** → [ffmpeg.org](https://ffmpeg.org/download.html)
- **pip** (comes with Python)

---

### 📦 Install FFmpeg

**Windows:**
1. Download from [ffmpeg.org](https://ffmpeg.org/download.html) → Windows builds by BtbN
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your System PATH
4. Restart terminal → verify with `ffmpeg -version`

**Ubuntu / Linux:**
```bash
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

---

### ⚙️ Installation

**1. Clone the repository**
```bash
git clone https://github.com/YourUsername/instagram-reel-optimizer.git
cd instagram-reel-optimizer
```

**2. Install Python dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the app**
```bash
python app.py
```

**4. Open your browser**
```
http://localhost:5000
```

---

## 🖥️ How to Use

```
1. 🌐  Open  →  http://localhost:5000
2. 📁  Drag & drop your video  (or click to browse)
3. 👀  Check your video's current specs  (resolution, FPS, size)
4. ⚡  Click "Optimize for Instagram"
5. ⏳  Watch the live progress bar
6. ⬇️  Download your optimized MP4
7. 📱  Upload directly to Instagram  ✅
```

---

## 📁 Project Structure

```
instagram-reel-optimizer/
│
├── app.py               # 🐍 Main Flask app + FFmpeg logic
├── requirements.txt     # 📦 Python dependencies
├── README.md            # 📖 You are here
│
├── uploads/             # 📤 Temporary input videos (auto-created)
└── outputs/             # 📥 Optimized output videos (auto-created)
```

---

## 🔬 Why 5500 kbps?

Instagram's compression algorithm is smarter than most people think. When you upload a video:

- ✅ **5000–6000 kbps** → Instagram compresses it lightly → result looks sharp
- ❌ **Too high (15,000+ kbps)** → Instagram applies aggressive compression → result looks worse
- ❌ **Too low (< 3000 kbps)** → Already degraded before Instagram even touches it

**5500 kbps is the documented sweet spot** — high enough to preserve detail, low enough to avoid triggering Instagram's heavy recompression pipeline.

---

## 🧩 Supported Input Formats

| Format | Extension |
|---|---|
| MP4 | `.mp4` |
| QuickTime | `.mov` |
| AVI | `.avi` |
| Matroska | `.mkv` |
| WebM | `.webm` |
| Flash Video | `.flv` |
| 3GPP | `.3gp` |
| Windows Media | `.wmv` |
| iTunes Video | `.m4v` |

---

## 🗺️ Roadmap

- [x] 🎬 FFmpeg video re-encoding
- [x] 🌐 Flask web interface with drag & drop
- [x] 📊 Live progress bar
- [x] 📥 One-click download
- [ ] 📱 Instagram API auto-upload (Meta Graph API)
- [ ] ☁️ Cloud deployment (Railway / Render)
- [ ] 👥 Multi-user support with queue system
- [ ] 🎨 Thumbnail preview before download
- [ ] ✂️ Video trimming before export

---

## ⚠️ Known Limitations

- 📏 Max file size: **4 GB** (configurable in `app.py`)
- ⏱️ Processing time depends on your CPU speed and video length
- 🔒 No authentication — meant for local/personal use
- 📡 Instagram API integration not included yet (Option B)

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

```bash
# Fork the repo, then:
git checkout -b feature/your-feature-name
git commit -m "Add your feature"
git push origin feature/your-feature-name
# Open a Pull Request
```

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Prashant**
- GitHub: [@YourUsername](https://github.com/YourUsername)
- Built with ❤️ using Python + FFmpeg

---

## 🙏 Acknowledgements

- [FFmpeg](https://ffmpeg.org/) — the backbone of all video processing
- [Flask](https://flask.palletsprojects.com/) — lightweight Python web framework
- [Meta for Developers](https://developers.facebook.com/) — Instagram API documentation

---

> 💡 **Tip:** For best results, record your original video at **4K 60fps** and let this tool downscale it to Instagram specs. Starting from higher quality always produces a better final output.
