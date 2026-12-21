"""원고의 "art"(그림 설명)를 Gemini 이미지 API 로 그려 webp 로 저장한다.

- 카드에 "art" 가 있고 "img" 가 없으면 새로 그린다. 그린 뒤 원고 JSON 에 "img" 경로를 적어 두므로
  다시 렌더링해도 또 그리지 않는다(다시 그리려면 "img" 를 지우면 된다).
- "mole": true 인 카드는 두더지 캐릭터 참고 그림(assets/logo.webp)을 같이 보내 모양을 맞춘다. 표지는 기본 true.
- 그림 안에 글자는 넣지 않는다. 글씨는 템플릿이 그림 위에 얹는다.

필요한 것: Pillow(pip install pillow) 와 아래 중 하나
  - Cloudflare Workers AI (무료 한도): 환경변수 CF_ACCOUNT_ID, CF_API_TOKEN  ← 있으면 이걸 쓴다
  - Gemini (유료): 환경변수 GEMINI_API_KEY
모델 바꾸기: 환경변수 GEMINI_IMAGE_MODEL (기본 gemini-2.5-flash-image)

단독 실행: python gen_images.py posts/제목.json
"""
import base64
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# 그림 서비스: cloudflare(무료 한도, 기본) 또는 gemini(유료)
PROVIDER = os.environ.get("IMAGE_PROVIDER") or ("cloudflare" if os.environ.get("CF_API_TOKEN") else "gemini")
CF_MODEL = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell")
CF_API = "https://api.cloudflare.com/client/v4/accounts/{}/ai/run/{}"
MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"

STYLE = (
    "Warm, friendly flat editorial illustration for a Korean money & daily-life Instagram account. "
    "Soft rounded shapes, clean vector look with subtle grain, warm cream background tones, "
    "accent colors deep forest green (#22401F), mustard yellow (#F8C51C) and orange (#EE7A12). "
    "Simple, uncluttered composition with one clear focal point. "
    "ABSOLUTELY NO text, letters, numbers, logos, watermarks or speech bubbles anywhere in the image."
)
# 브리핑 테마("theme": "brief"): 실사풍 웹툰 그림
STYLE_BRIEF = (
    "High-quality semi-realistic Korean webtoon illustration, polished anime-style digital painting with clean line art "
    "and soft cel shading, attractive expressive characters, cinematic dramatic lighting, rich saturated colors, "
    "detailed painterly backgrounds, news-illustration mood, dark navy tones at the edges so it blends into a dark navy layout. "
    "All people are generic fictional Koreans: NEVER depict real, famous or identifiable persons, politicians or celebrities. "
    "For crimes, accidents or disasters: show no faces of suspects or victims (back view, silhouette or out of frame), "
    "no blood, gore, weapons in use or dead bodies; show the scene through objects instead "
    "(police tape, patrol car lights, evidence markers, empty street, news van). "
    "ABSOLUTELY NO text, letters, numbers, logos, flags with writing, watermarks or speech bubbles anywhere in the image."
)
MOLE = (
    "Include the mascot shown in the reference image: a chubby round brown mole with a small yellow "
    "miner helmet with headlamp, tiny black dot eyes, pink nose and pink blush. Keep the mascot's look "
    "exactly the same as the reference, drawn in the same flat illustration style as the rest of the scene."
)
# 카드 종류별 화면 비율과 구도 안내
LAYOUT = {
    "cover": ("4:5", "Vertical poster composition. Keep the main subject in the upper 60% of the frame; "
                     "the bottom 40% must be calm, simple background with no important details (text will be placed there)."),
    "issue": ("16:9", "Wide composition. Put the main subject in the RIGHT two-thirds of the frame; the left third should "
                      "fade into a calm dark navy background with nothing important there (text will be placed there)."),
    "bcover": ("4:5", "Vertical poster composition. Main subject in the middle of the frame; the top 18% and bottom 40% "
                      "must be calm, dark, simple background (header and title text will be placed there)."),
    "pic": ("5:4", "Horizontal composition, subject centered with some breathing room around the edges."),
}
SIZE = {"cover": (1080, 1350), "bcover": (1080, 1350), "pic": (1080, 864), "issue": (960, 540)}


def _jobs(data):
    """그릴 대상 (카드 또는 issues 항목, 종류, 파일 이름) 목록"""
    brief = data.get("theme") == "brief"
    for n, c in enumerate(data.get("cards") or [], start=1):
        if c.get("type") == "issues":
            for k, it in enumerate(c.get("items") or [], start=1):
                yield it, "issue", f"{n:02d}_{k}"
        elif c.get("type") == "cover":
            yield c, ("bcover" if brief else "cover"), f"{n:02d}"
        else:
            yield c, "pic", f"{n:02d}"


def _request_cf(prompt):
    """Cloudflare Workers AI (FLUX). 정사각형으로 받아서 _save 가 비율에 맞게 자른다. 참고 그림은 못 보낸다."""
    acc, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not acc or not tok:
        raise SystemExit("CF_ACCOUNT_ID / CF_API_TOKEN 이 없습니다 (GitHub: Settings → Secrets → Actions 에 추가)")
    body = {"prompt": prompt[:2048], "steps": 8}
    req = urllib.request.Request(CF_API.format(acc, CF_MODEL), data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok}"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                res = json.load(r)
            img = (res.get("result") or {}).get("image")
            if img:
                return base64.b64decode(img)
            raise RuntimeError(f"이미지가 없는 응답: {json.dumps(res, ensure_ascii=False)[:500]}")
        except (urllib.error.HTTPError, urllib.error.URLError, RuntimeError) as e:
            detail = e.read().decode(errors="replace")[:500] if isinstance(e, urllib.error.HTTPError) else str(e)
            print(f"  이미지 생성 실패 ({attempt + 1}/3): {detail}")
            if attempt == 2:
                raise SystemExit("이미지 생성에 3번 실패했습니다")
            time.sleep(10 * (attempt + 1))


def _request(prompt, ratio, ref_path):
    if PROVIDER == "cloudflare":
        return _request_cf(prompt)
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY 가 없습니다 (GitHub: Settings → Secrets → Actions 에 추가)")
    parts = [{"text": prompt}]
    if ref_path:
        parts.append({"inline_data": {"mime_type": "image/webp",
                                      "data": base64.b64encode(Path(ref_path).read_bytes()).decode()}})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": ratio}}}
    req = urllib.request.Request(API.format(MODEL), data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                res = json.load(r)
            for p in res["candidates"][0]["content"]["parts"]:
                data = p.get("inlineData") or p.get("inline_data")
                if data:
                    return base64.b64decode(data["data"])
            raise RuntimeError(f"이미지가 없는 응답: {json.dumps(res, ensure_ascii=False)[:500]}")
        except (urllib.error.HTTPError, urllib.error.URLError, RuntimeError, KeyError) as e:
            detail = e.read().decode(errors="replace")[:500] if isinstance(e, urllib.error.HTTPError) else str(e)
            print(f"  이미지 생성 실패 ({attempt + 1}/3): {detail}")
            if attempt == 2:
                raise SystemExit("이미지 생성에 3번 실패했습니다")
            time.sleep(10 * (attempt + 1))


def _save(png_bytes, kind, out):
    from PIL import Image, ImageOps
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    im = ImageOps.fit(im, SIZE[kind], Image.LANCZOS)  # 비율이 살짝 달라도 꽉 채워 자르기
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "WEBP", quality=86)


def ensure_images(content_path):
    """원고의 그림이 없으면 그리고, 원고 JSON 에 img 를 적는다. 새로 그린 장수를 돌려준다."""
    content_path = Path(content_path).resolve()
    data = json.loads(content_path.read_text(encoding="utf-8-sig"))
    made = 0
    style = STYLE_BRIEF if data.get("theme") == "brief" else STYLE
    for c, kind, fname in _jobs(data):
        if not c.get("art") or (c.get("img") and (ROOT / c["img"]).exists()):
            continue
        ratio, layout = LAYOUT[kind]
        mole = c.get("mole", kind == "cover")
        prompt = f"{style}\n\nScene: {c['art']}\n\n{layout}" + (f"\n\n{MOLE}" if mole else "")
        print(f"그림 {fname} 그리는 중 ({CF_MODEL if PROVIDER == 'cloudflare' else MODEL}, {ratio})...")
        out = ROOT / "assets" / "ai" / content_path.stem / f"{fname}.webp"
        try:
            _save(_request(prompt, ratio, ROOT / "assets" / "logo.webp" if mole else None), kind, out)
        except SystemExit as e:
            if c.get("scene"):  # 무료 한도 초과 등으로 실패하면 만화풍 장면 그림으로 대신
                print(f"  -> {e} / 대신 장면 그림 '{c['scene']}' 을 씁니다")
                continue
            raise
        c["img"] = out.relative_to(ROOT).as_posix()
        made += 1
    if made:
        content_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return made


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for f in sys.argv[1:]:
        print(f"{f}: 새 그림 {ensure_images(f)}장")
