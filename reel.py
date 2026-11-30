"""오늘의 두더지 릴스 렌더러 (render.py 가 원고에 "scenes" 가 있으면 부른다)

원고 형식 (posts/*.json, queue/*.json 모두 같음):
{
  "caption": "게시 캡션",
  "voice": "ko-KR-InJoonNeural",         # 생략 가능. edge-tts 한국어 음성 이름
  "rate": "+25%",                      # 생략 가능. 읽기 속도
  "scenes": [
    {"say": "읽어 줄 문장", "text": ["화면 큰 글씨", "[[강조]] 가능"]},
    {"say": "다음 문장"}                   # text 를 빼면 앞 장면의 큰 글씨를 그대로 둔다
  ]
}

결과: out/<원고이름>/reel.mp4 (1080x1920, 30fps, H.264/AAC), cover.png, caption.txt
필요한 것: Chrome, ffmpeg, edge-tts (pip install edge-tts)
  - edge-tts 는 Microsoft Edge 읽어주기 서비스를 쓰므로 인터넷이 필요하다.
"""
import json
import shutil
import subprocess
import sys

from render import fmt, lines, screenshot

VOICE = "ko-KR-InJoonNeural"  # 남성. 여성은 ko-KR-SunHiNeural
RATE = "+25%"  # 기본 읽기 속도는 릴스에 느려서 조금 빠르게. 원고의 "rate" 로 바꿀 수 있음
PAD = 0.25  # 장면 사이 숨 고르는 시간(초)

# 1080x1920 에서 위 230px, 아래 480px(캡션·음악 표시), 오른쪽 230px(버튼)은 가려지므로 비워 둔다.
REEL_CSS = """
html, body { width: 1080px; height: 1920px; }
.reel { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: var(--cream); }
.reel .art { position: absolute; left: 0; top: 230px; width: 1080px; height: 560px;
  background: url('../../assets/cover.webp') no-repeat center top / 1080px auto; }
.reel .big { position: absolute; left: 70px; width: 780px; top: 820px; min-height: 300px;
  background: var(--green); color: #fff; border-radius: 36px; padding: 44px 48px;
  font-family: 'Black Han Sans', sans-serif; font-size: 88px; line-height: 1.18; word-break: keep-all;
  box-shadow: 0 14px 0 rgba(0,0,0,.18); display: flex; align-items: center; }
.reel .say { position: absolute; left: 70px; width: 780px; top: 1190px; min-height: 200px;
  font-size: 46px; font-weight: 800; line-height: 1.4; color: var(--ink);
  display: flex; align-items: center; word-break: keep-all; }
.reel .handle { position: absolute; left: 70px; top: 1400px; font-size: 30px; font-weight: 700; color: var(--brown); }
"""


def scene_html(big, say, handle):
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="../../template/style.css">
<style>{REEL_CSS}</style>
</head><body>
<div class="reel">
  <div class="art"></div>
  <div class="big"><div>{lines(big)}</div></div>
  <div class="say"><div>{fmt(say)}</div></div>
  <div class="handle">{fmt(handle)}</div>
</div>
</body></html>
"""


def need(tool):
    if not shutil.which(tool):
        raise SystemExit(f"{tool} 이(가) 필요합니다 (ffmpeg 설치 / pip install edge-tts)")


def run(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit(f"실패: {' '.join(map(str, args[:3]))} ...\n{r.stderr[-1500:]}")
    return r.stdout


def duration(media):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(media)])
    return float(json.loads(out)["format"]["duration"])


def render_reel(data, browser, out_dir, build_dir, handle):
    need("ffmpeg")
    need("ffprobe")
    scenes = data["scenes"]
    voice = data.get("voice") or VOICE
    rate = data.get("rate") or RATE
    for old in list(out_dir.glob("*.png")) + list(out_dir.glob("*.mp4")):
        old.unlink()

    segs, big, total = [], "", 0.0
    for n, s in enumerate(scenes, start=1):
        if not s.get("say"):
            raise SystemExit(f"장면 {n}: say(읽을 문장)가 비어 있습니다")
        big = s.get("text") or big
        html_file = build_dir / f"r{n:02d}.html"
        html_file.write_text(scene_html(big, s["say"], handle), encoding="utf-8")
        png = build_dir / f"r{n:02d}.png"
        screenshot(browser, html_file, png, size="1080,1920")

        mp3 = build_dir / f"r{n:02d}.mp3"
        run([sys.executable, "-m", "edge_tts", "--voice", voice, f"--rate={rate}",
             "--text", s["say"], "--write-media", str(mp3)])

        seg = build_dir / f"r{n:02d}.mp4"
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", str(png), "-i", str(mp3),
             "-af", f"apad=pad_dur={PAD}", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
             "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
             "-shortest", str(seg)])
        segs.append(seg)
        total += duration(seg)
        print(f"장면 {n}/{len(scenes)}  {duration(seg):.1f}s  {s['say']}")

    lst = build_dir / "concat.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in segs), encoding="utf-8")
    reel = out_dir / "reel.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
         "-movflags", "+faststart", str(reel)])
    shutil.copy2(build_dir / "r01.png", out_dir / "cover.png")
    if data.get("caption"):
        (out_dir / "caption.txt").write_text(data["caption"], encoding="utf-8")
    if not 3 <= total <= 90:
        raise SystemExit(f"릴스 길이가 {total:.1f}초입니다 (3~90초여야 함)")
    print(f"릴스 -> {reel}  ({total:.1f}초)")
