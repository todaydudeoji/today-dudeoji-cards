# 오늘의 두더지 (@today_dudeoji) 카드뉴스 저장소

사건·사고 중심 뉴스를 브리핑 카드(남색 바탕·AI 그림)로, 생활 정보를 릴스로 알려 주는 인스타 계정. 원고 JSON → 렌더링 → GitHub Actions 가 인스타 Graph API 로 게시한다.
사용자와는 항상 한국어로 이야기한다. 토큰·크레딧 비용에 민감하니 이미지는 꼭 필요할 때만 연다.

## 하루 게시량 (2026-12-22 개편 기준)
- 뉴스 브리핑 5개(06:00 아침 TOP9 · 10:00 · 13:00 · 17:00 · 20:30 각 TOP6, 자동) · 릴스 1개(07:30, 수동)
- 뉴스는 사건·사고 절반 이상 + 그 시간 큰 뉴스. 규칙은 `뉴스_규칙.md`
- 늘리자고 하면 먼저 알릴 것: 하루 10개를 올렸을 때 인스타가 활동 제한 오류(2207051)를 냈고,
  GitHub 예약 실행이 30분 설정인데도 실제로는 2~2.5시간 간격이라 게시가 밀렸다

## 원고 → 게시
- 원고 형식과 작성 요령: `원고_프롬프트.md`. 기존 원고 예시: `posts/`
- 카드뉴스: `cards`(cover · body · checklist · follow · image). 릴스: `scenes`(say = 읽을 문장, text = 화면 큰 글씨), edge-tts 음성
- 예약: `queue/YYYY-MM-DD_HHMM_제목.json` 으로 올리면 Actions 가 렌더링해 `queue/<같은 이름>/` 을 만들고, 그 한국 시각이 지난 뒤 첫 실행 때 게시한다.
  직접 렌더링: `python render.py posts/제목.json --queue YYYY-MM-DD_HHMM`
- **queue 에 올려 main 에 push 하는 순간 게시 예약이다.** 시각·내용을 사용자에게 확인받은 뒤에만 push 한다
- 게시 시각 바꾸기 = queue 폴더 이름 바꾸기, 취소 = 폴더 삭제. 게시가 끝나면 `published/` 로 옮겨진다
- 시험은 main 이 아닌 브랜치에서 (렌더링만 하고 게시는 안 함)

## 뉴스 브리핑 (자동)
- 클라우드 루틴 하나가 06:04 · 10:04 · 13:04 · 17:04 · 21:04(=20:30 슬롯, 게시 21:10쯤)에 `뉴스_규칙.md` 를 읽고 `queue/D_<슬롯>_<이름>_MMDD.json` 을 push → Actions 가 그림·렌더링 후 바로 게시
- 디자인: `"theme": "brief"` (`brief.py`, `template/brief.css`). 그림: 항목의 `art` 를 Cloudflare Workers AI 무료 한도로(`gen_images.py`),
  실패하면 `scene` 만화 장면(`scenes_svg.py` → `assets/scenes_svg/`)으로 대신. 유료 이미지 서비스는 쓰지 않는다(사용자 결정)
- 실존 인물 얼굴은 그리지 않는다. 사건·사고는 뒷모습·현장 사물로만
- 뉴스는 웹 검색보다 RSS(curl)로 모은다

## 게시 오류가 났을 때
- 인스타가 2207051("Application request limit reached")을 내도 실제로는 게시된 경우가 많다.
  다시 올리지 말고 인스타 미디어 목록부터 확인한다(`publish.py` 에 같은 캡션 중복 방지가 있다)
- 실패 로그는 GitHub Actions 실행 기록에서 본다
