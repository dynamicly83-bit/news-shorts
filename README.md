# 뉴스 쇼츠 자동 제작

`jobs/<작업이름>/episode.json` 이 올라오면 GitHub Actions 가 자동으로
1. HeyGen 으로 "뉴스 해설자" 목소리를 만들고
2. Pixabay 에서 사진을 받아
3. 확정된 하이퍼프레임 디자인으로 1080×1920 영상을 렌더해
4. Releases 에 MP4 를 올리고 `jobs/<작업이름>/result.json` 에 링크를 적어요.

필요한 비밀 값 (Settings → Secrets and variables → Actions):
- `HEYGEN_API_KEY`, `PIXABAY_API_KEY`, `NEWS_VOICE_ID`

사진 출처: Pixabay (Pixabay Content License). 기사 사진은 쓰지 않아요.

## 인스타그램 릴스 게시

시트 L열을 "게시 승인"으로 바꾼 행만 게시해요. 예약 작업이 그 행의 `jobs/<작업이름>/instagram.json` 을 올리면
`인스타 릴스 게시` 워크플로가 릴스로 올리고 `jobs/<작업이름>/instagram-result.json` 에 게시 링크를 적어요.

instagram.json (모두 선택): `{"caption": "직접 쓴 본문", "hashtags": ["#뉴스"], "share_to_feed": true, "credits": ["영상: 채널명 (CC BY)"]}`
비우면(`{}`) 제목 + 대본 + 출처 + 사진 출처 + 기본 해시태그로 본문을 자동으로 만들어요.

필요한 비밀 값:
- `IG_ACCESS_TOKEN` — 인스타 장기 토큰 (60일 유효, `인스타 토큰 연장` 워크플로가 매달 두 번 연장)
- `IG_USER_ID` — 인스타 계정 ID
- `GH_PAT` (선택) — 연장된 토큰을 비밀 값에 다시 저장할 때 쓰는 토큰 (이 저장소 Secrets 읽기·쓰기 권한)
