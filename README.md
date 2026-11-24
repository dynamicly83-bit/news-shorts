# 뉴스 쇼츠 자동 제작

`jobs/<작업이름>/episode.json` 이 올라오면 GitHub Actions 가 자동으로
1. HeyGen 으로 "뉴스 해설자" 목소리를 만들고
2. Pixabay 에서 사진을 받아
3. 확정된 하이퍼프레임 디자인으로 1080×1920 영상을 렌더해
4. Releases 에 MP4 를 올리고 `jobs/<작업이름>/result.json` 에 링크를 적어요.

필요한 비밀 값 (Settings → Secrets and variables → Actions):
- `HEYGEN_API_KEY`, `PIXABAY_API_KEY`, `NEWS_VOICE_ID`

사진 출처: Pixabay (Pixabay Content License). 기사 사진은 쓰지 않아요.
