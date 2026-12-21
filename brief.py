"""브리핑 테마 카드 ("theme": "brief") — 남색 바탕 · 찢어진 종이 구분선 · 붉은 붓 숫자 · 오른쪽 AI 그림.

원고 맨 위에:
  "theme": "brief",
  "brief": { "kicker": "MONEY BRIEFING", "title": ["오늘의 이슈 [[TOP6]]"], "date": "2026-12-21" }
  (date 를 비우면 오늘 날짜. 모든 카드 위쪽 머리말에 같이 찍힌다)

카드 종류:
  cover  : 큰 AI 그림 + 큰 제목 (tag · title · sub · art)
  issues : 항목 2~3개를 위아래로 (items: [{num, title, sub, art}])
  checklist · follow : 브리핑 색으로 다시 칠한 기존 카드
"""
import datetime as dt
import html

from render import fmt, lines

WEEK = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
WEEK_KO = "월화수목금토일"


def _date(meta):
    d = (meta.get("brief") or {}).get("date")
    day = dt.date.fromisoformat(d) if d else dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()  # 한국 날짜
    return day


def header(meta):
    b = meta.get("brief") or {}
    day = _date(meta)
    return f"""<div class="bhead">
  <div class="kicker"><span class="logo"></span>{fmt(b.get('kicker') or 'TODAY BRIEFING')}<i></i></div>
  <div class="btitle">{lines(b.get('title') or '오늘의 [[두더지]]')}</div>
  <div class="bdate paper">{day.year}년 {day.month}월 {day.day}일 {WEEK_KO[day.weekday()]}요일</div>
  <div class="cal"><b>{day.day}</b><span>{WEEK[day.weekday()]}</span></div>
</div>"""


def _bg(c):
    img = c.get("img") or (f"assets/scenes_svg/{c['scene']}.svg" if c.get("scene") else "")
    return f" style=\"background-image:url('../../{html.escape(img)}')\"" if img else ""


def card_html(c, i, total, meta):
    t = c.get("type")
    handle = fmt(meta.get("handle") or "@today_dudeoji")
    foot = f'<div class="bfoot"><span>{handle}</span><span class="pg">{i} / {total}</span></div>'
    if t == "cover":
        return f"""<div class="card brief bcover">
  <div class="art"{_bg(c)}></div>
  {header(meta)}
  <div class="torn top"></div>
  <div class="cpanel">
    <div class="ctag brush">{fmt(c.get('tag'))}</div>
    <h1>{lines(c.get('title'))}</h1>
    <div class="csub paper">{lines(c.get('sub'))}</div>
  </div>
  <div class="bfoot"><span>{handle}</span><span class="swipe">넘겨보기 →</span></div>
</div>"""
    if t == "issues":
        rows = []
        for it in c.get("items") or []:
            rows.append(f"""<div class="row">
    <div class="art"{_bg(it)}></div>
    <div class="txt">
      <div class="num"><span>{fmt(it.get('num'))}</span></div>
      <div class="body">
        <div class="t">{lines(it.get('title'))}</div>
        <div class="s paper">{lines(it.get('sub'))}</div>
      </div>
    </div>
  </div>""")
        sep = '\n  <div class="torn"></div>\n  '
        return f"""<div class="card brief bissues n{len(rows)}">
  {header(meta)}
  <div class="torn"></div>
  <div class="rows">
  {sep.join(rows)}
  </div>
  {foot}
</div>"""
    if t == "checklist":
        checks = "".join(f'<li><span class="box"></span><span>{fmt(x)}</span></li>' for x in c.get("items") or [])
        return f"""<div class="card brief bcheck">
  {header(meta)}
  <div class="torn"></div>
  <div class="cin">
    <div class="ctag brush">{fmt(c.get('label'))}</div>
    <h2>{lines(c.get('heading'))}</h2>
    <ul class="checks paper">{checks}</ul>
    <div class="note">{fmt(c.get('note'))}</div>
  </div>
  {foot}
</div>"""
    if t == "follow":
        top = fmt(c.get("top") or "[[내 돈·생활 이슈]], 두더지가 캐드려요")
        return f"""<div class="card brief bfollow">
  <div class="art"></div>
  <div class="ftop">{top}</div>
  <div class="fbottom">{handle}</div>
</div>"""
    raise SystemExit(f"브리핑 테마에서 지원하지 않는 카드 type: {t}")
