# Servidor yt-dlp para o site Puxa.  pip install yt-dlp flask ; precisa do ffmpeg instalado.
# Rode: python servidor-ytdlp.py  (porta 8000). Hospede em Render/Railway/VPS e use a URL pública.
import os, tempfile, glob
from urllib.parse import urlparse
from flask import Flask, request, jsonify, send_file, abort
import yt_dlp

app = Flask(__name__)
COOKIES = os.environ.get("COOKIES_FILE", "/etc/secrets/cookies.txt")
def base():
    o = {"quiet": True, "noplaylist": True}
    txt = os.environ.get("YT_COOKIES")
    if txt:
        open("/tmp/cookies.txt", "w").write(txt); o["cookiefile"] = "/tmp/cookies.txt"
    elif os.path.exists(COOKIES):
        import shutil; shutil.copy(COOKIES, "/tmp/cookies.txt"); o["cookiefile"] = "/tmp/cookies.txt"
    return o
VIDEO = [("1080", "1080p"), ("720", "720p"), ("480", "480p"), ("360", "360p")]

@app.get("/")
def home():
    return "ok"

@app.errorhandler(Exception)
def erro(e):
    print("ERRO:", repr(e), flush=True)
    return jsonify(error=str(e)), 400

@app.get("/info")
def info():
    url = request.args.get("url") or abort(400)
    with yt_dlp.YoutubeDL(base()) as y:
        i = y.extract_info(url, download=False)
    heights = {f.get("height") for f in i.get("formats", []) if f.get("height")}
    fmts = [{"id": f"v{h}", "label": l, "kind": "video", "ext": "mp4"} for h, l in VIDEO if any(x and x >= int(h) for x in heights)]
    if not fmts: fmts = [{"id": "vbest", "label": "Melhor qualidade", "kind": "video", "ext": "mp4"}]
    fmts += [{"id": "amp3", "label": "MP3 192 kbps", "kind": "audio", "ext": "mp3"},
             {"id": "am4a", "label": "M4A original", "kind": "audio", "ext": "m4a"}]
    return jsonify(title=i.get("title"), thumbnail=i.get("thumbnail") or "", duration=i.get("duration") or 0,
                   uploader=i.get("uploader") or "", site=i.get("extractor_key") or urlparse(url).netloc, formats=fmts)

@app.get("/download")
def download():
    url, fid = request.args.get("url"), request.args.get("format", "")
    if not url: abort(400)
    d = tempfile.mkdtemp()
    o = {**base(), "outtmpl": os.path.join(d, "%(title)s.%(ext)s")}
    if fid.startswith("v"):
        h = fid[1:]
        o["format"] = "bv*+ba/b" if h == "best" else f"bv*[height<={h}]+ba/b[height<={h}]/bv*+ba/b"
        o["merge_output_format"] = "mp4"
    elif fid == "amp3":
        o["format"] = "ba"; o["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]
    else:
        o["format"] = "ba[ext=m4a]/ba"
    with yt_dlp.YoutubeDL(o) as y: y.download([url])
    f = glob.glob(os.path.join(d, "*"))[0]
    return send_file(f, as_attachment=True, download_name=os.path.basename(f))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
