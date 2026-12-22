"""18화 컷 목록 → soulid.json / longform.json.
비용 절감: 새 배우 학습 없음. 전속 배우 MOM(영숙 역), BIL(정우 역)만 Soul ID로 얼굴 고정.
정민·아버지·변호사 등 나머지는 일반 그림(장면마다 얼굴이 조금 달라도 됨, 대표 결정 2026-12-22).
id 는 "장면.대사"(= images/s{장면}_l{대사}.jpg). 그림 없는 대사는 렌더러가 앞 컷을 다른 카메라 움직임으로 이어 씀.
사용: python3 shots.py"""
import json, re

ACT = json.load(open("../senior-actors.json", encoding="utf-8"))["actors"]
CHARS = {
 "MOM": {"desc": "64-year-old Korean woman with short permed gray hair, small build, tired kind face, plain dark cardigan"},
 "BIL": {"desc": "43-year-old Korean man with side-parted black hair and thin gold-rimmed glasses, casual navy jacket"},
}
Y, W = "MOM", "BIL"
J = "a 47-year-old Korean woman with shoulder-length black hair tied back, beige knit sweater, "   # 정민 (고정 안 함)
F = "a 78-year-old thin Korean man with short white hair, "                                    # 아버지 상철 (고정 안 함)
L = "a 52-year-old Korean female lawyer in a dark suit, seen from behind or over the shoulder, face not visible, "
BLD = "an old four-story Korean commercial building in a market district, pharmacy and snack shop on the ground floor"
SHOTS = {
 # 0 콜드 오프닝
 "1.1": (None, "Black background, a single dramatic spotlight on an old ledger book and a white teacup, dark moody"),
 "1.2": (None, f"Low-angle shot of {BLD} at dusk, orange sky, melancholic"),
 "1.4": (None, "A modest Korean living room on the fourth floor at evening, three cold teacups on a low table, a funeral portrait of an elderly man with a black ribbon on a cabinet"),
 "1.5": (Y, "sitting by a window in backlight, side profile, holding a teacup, calm but firm expression"),
 "1.6": (Y, "looking straight ahead with a quiet determined face, evening living room"),
 "1.7": (None, J + "in a living room at evening, frozen in shock, holding a teacup mid-air"),
 "1.8": (Y, "speaking softly but insistently, hands folded on her lap, evening living room"),
 "1.9": (None, "Close-up of a woman's hand putting a teacup down on a wooden table, tense"),
 "1.10": (None, J + "glaring with tears welling, evening living room, emotional close-up"),
 "1.11": (W, "clenching his fist on his knee, jaw tight, sitting on a living room floor cushion"),
 "1.13": (None, "A Korean court building exterior at dusk, gray sky, cinematic"),
 "1.15": (None, "An old faded photo-like image of a tiny Korean hardware shop in a 1980s market alley"),
 # 1 철물점
 "2.1": (None, "1982 Korean traditional market alley, warm faded film colors, people blurred, nostalgic"),
 "2.2": (None, "A tiny 1980s Korean hardware store packed with tools and nails, a young couple's backs at the counter, faded colors"),
 "2.3": (None, "Close-up of a young Korean woman's hands counting nails into small paper bags on a shop floor, 1980s, warm light"),
 "2.4": (None, "A young Korean woman in her 30s in a 1980s hardware shop writing in a household account book with a pencil, smiling, faded film look"),
 "2.5": (None, "A small empty plot of land at the edge of a Korean market in the late 1980s, a couple standing far away, seen from behind"),
 "2.6": (None, "1994 construction of a four-story building in a Korean market district, scaffolding, a middle-aged couple from behind looking up"),
 "2.7": (None, f"{BLD}, 1990s, signs on each floor blurred and unreadable, bright day"),
 "2.9": (None, "An old bank passbook and a stack of repayment receipts on a table, 1990s style, warm lamp"),
 # 2 계단
 "3.1": (None, "Narrow concrete staircase inside an old Korean commercial building, 1990s, afternoon light"),
 "3.2": (None, "A Korean middle-school girl mopping the stairs of an old building, seen from behind, a little boy carrying a bucket behind her, 1990s"),
 "3.3": (None, "A Korean man in his 50s in a work vest standing on a staircase pointing at the steps, seen from the side, 1990s, warm light"),
 "3.4": (None, "Close-up of a young woman's hand writing rent amounts in a thick paper ledger, 1990s"),
 "3.6": (None, J + "answering a phone call at night in an apartment, worried, holding a flashlight"),
 "3.7": (None, "Twenty-seven old thick ledger books lined up on a bookshelf, worn spines, soft light"),
 # 3 빈자리
 "4.1": (None, "A Korean funeral hall altar with white chrysanthemums and a portrait of a woman in her 60s, winter 2018"),
 "4.2": (None, F + "sitting alone on a plastic chair in front of a pharmacy on a winter day, hands in his lap, vacant gaze"),
 "4.3": (None, "Inside a refrigerator: untouched Korean side-dish containers stacked, cold light"),
 "4.4": (None, "A small Korean home-style restaurant (baekban) inside a market, steam rising, lunchtime, warm light"),
 # 4 새어머니
 "5.1": (Y, "in a white apron ladling soup in a small busy restaurant kitchen, steam, tired but diligent"),
 "5.3": (None, "A tiny shabby rented room behind a restaurant, a folded blanket and a small rice cooker, dim"),
 "5.4": (None, "A Korean apartment living room in spring 2020, an old man sitting at the head of a table, two adult children seen from behind"),
 "5.5": (None, F + "at a kitchen table speaking firmly to his adult children, spring daylight"),
 "5.6": (None, J + "at a kitchen table looking at her father with a worried face"),
 "5.8": (None, "Close-up of two wrinkled hands stamping a seal on a marriage registration form at a Korean district office counter"),
 "5.9": (Y, "smiling shyly at a family dinner table, serving rice, awkward atmosphere"),
 "5.10": (None, "Four people at a dinner table, the old couple facing camera blurred, two adult children from behind, quiet tension"),
 # 5 열넉 달
 "6.1": (None, "A Korean university hospital emergency entrance at night in winter, ambulance lights"),
 "6.3": (None, F + "lying in a nursing hospital bed by a window with an oxygen tube, side profile"),
 "6.4": (None, J + "in a hospital corridor speaking gently, holding a paper bag"),
 "6.5": (Y, "in a hospital corridor holding her lower back, apologetic, lowering her eyes"),
 "6.7": (None, "A professional caregiver in a uniform seen from behind adjusting a blanket for an elderly patient, hospital room"),
 "6.9": (W, "on a phone call in his car, serious, offering to share costs"),
 "6.10": (None, "Close-up of a smartphone banking app showing transfer complete glow, screen text unreadable, monthly stacking"),
 "6.12": (Y, "standing at a hospital room door holding a plastic side-dish container, hand on her back"),
 "6.13": (None, "An empty hospital bed with a neatly folded blanket, morning light from the window, February 2026"),
 # 6 내용증명
 "7.2": (None, J + "at her apartment door receiving a registered mail envelope, puzzled"),
 "7.3": (None, "A formal Korean legal letter on a dining table, text blurred, four numbered points highlighted"),
 "7.8": (W, "standing up angrily in a living room, pointing, furious"),
 "7.9": (None, J + "holding the letter, calming her brother, tired eyes"),
 "7.10": (None, "Exterior of a modern Korean law office building on a gray morning"),
 # 7 일 점 오 배
 "8.1": (None, "Close-up of a pen writing '1.5 : 1 : 1' on white paper on a desk"),
 "8.2": (None, L + "speaking across a desk in a law office consultation room"),
 "8.3": (W, "in a law office, shocked and frustrated, leaning forward"),
 "8.5": (None, "A simple pie chart drawn on paper split into three slices, one larger, on a desk"),
 "8.7": (None, f"{BLD} in daylight, viewed from across the street"),
 "8.8": (None, J + "and her brother sitting side by side in a law office, both stunned, faces pale"),
 "8.10": (None, L + "shaking her head slightly, a law book open on the desk"),
 # 8 숙제
 "9.1": (None, "Three yellow sticky notes laid on a desk one by one, handwritten Korean words blurred"),
 "9.3": (None, "A caregiver agency contract and bank transfer printouts on a desk, close-up"),
 "9.5": (None, "An old bankbook opened on a desk next to a printed transaction history, close-up"),
 "9.7": (W, "looking down at a sticky note, guilty expression"),
 "9.11": (W, "looking at his sister with a guilty face in a law office"),
 "9.12": (None, J + "putting a hand on her brother's arm, determined"),
 # 9 서류
 "10.1": (None, "A living room floor at night covered with organized piles of documents and receipts, top-down view"),
 "10.4": (None, "Close-up of a Korean hospital payment certificate, text blurred, a woman's finger pointing at a name field"),
 "10.6": (None, "Twenty-seven ledgers laid in a row on a living room floor, top-down view, lamp light"),
 "10.7": (None, J + "sitting on the floor turning pages of an old ledger, then freezing, lamp light"),
 "10.9": (None, "Close-up of a handwritten ledger line with a number, Korean handwriting blurred, a pencil beside it"),
 "10.12": (None, J + "covering her mouth, remembering, uneasy expression, night"),
 "10.13": (Y, "on a building rooftop in summer looking at new waterproof coating, from a distance"),
 # 10 사천만 원
 "11.1": (None, "A Korean bank counter, a clerk's hands passing a thick transaction statement, faces not visible"),
 "11.3": (None, "A highlighter marking one line on a printed bank statement, close-up, text unreadable"),
 "11.7": (None, "Simple split-screen diagram style: two bank passbooks with an arrow between them, clean infographic look"),
 "11.8": (W, "staring at a bank statement in disbelief, glasses reflecting the paper"),
 "11.9": (None, L + "explaining calmly, holding a document, office window light"),
 "11.12": (None, J + "standing by an office window, not relieved, complicated feelings"),
 "11.14": (None, L + "closing a folder, looking out the window"),
 # 11 유학비
 "12.1": (W, "leaning on an apartment balcony railing at night, city lights, lonely"),
 "12.2": (W, "the same man about 18 years younger, 25 years old, slim, pulling a suitcase at an airport departure hall in 2008, seen from behind and side"),
 "12.4": (W, "on a balcony at night speaking quietly on the phone, guilty face"),
 "12.6": (None, "Old tax return documents and a 2008 ledger side by side on a table, close-up"),
 "12.9": (None, L + "pointing at a calculation on paper"),
 "12.10": (W, "nodding with resolve at a law office table"),
 # 12 녹음 파일
 "13.1": (None, "Exterior of a Korean family court building in summer, bright harsh light"),
 "13.4": (None, "A laptop and a small speaker on a law office desk, an audio waveform on screen"),
 "13.5": (None, "Close-up of an oxygen mask and a nursing hospital bed in dim light, memory-like blur"),
 "13.7": (None, J + "with wide shocked eyes listening, law office, close-up"),
 "13.8": (W, "gripping the back of a chair, shocked, law office"),
 "13.12": (None, L + "holding up three fingers while explaining legal requirements"),
 "13.16": (None, "A caregiver contract and payment receipts spread out on a law office table"),
 # 13 사 분
 "14.1": (None, J + "alone at a kitchen table at night wearing one earphone, phone playback bar moving"),
 "14.5": (Y, "sitting beside a hospital bed at night, holding an old man's hand, anxious, dim light"),
 "14.6": (None, F + "in a hospital bed with an oxygen cannula, eyes half closed, speaking weakly, dim night light"),
 "14.9": (Y, "by a hospital bed at night, pleading gently, tears in her eyes"),
 "14.11": (None, "The fourth-floor home of an old building at night, empty living room, moonlight"),
 "14.14": (None, "A blank sheet of paper and a pen on a hospital bedside table, untouched"),
 "14.16": (None, J + "taking out her earphone, tears rolling down, kitchen at night"),
 # 14 조정실
 "15.1": (None, "A long bench in a Korean family court hallway, autumn light, empty"),
 "15.2": (Y, "sitting alone on one side of a long mediation table, small and tense, facing camera"),
 "15.3": (None, "Documents placed one by one on a mediation table, hands only"),
 "15.5": (Y, "at a mediation table, eyes down, gripping a handkerchief"),
 "15.6": (Y, "remembering a rooftop leak, speaking softly at the mediation table"),
 "15.8": (Y, "at a mediation table admitting with a trembling voice, touching her lower back"),
 "15.9": (Y, "at a mediation table, raising her face, eyes wet, honest and afraid"),
 "15.11": (Y, "close-up, frightened eyes, holding the handkerchief to her chest"),
 "15.13": (None, J + "looking straight across the mediation table, her expression softening"),
 "15.16": (W, "beside his sister at the mediation table, conflicted"),
 "15.17": (None, "Flashback faded image: a young woman's hands counting nails in a 1980s hardware shop"),
 # 15 지분이 아니라 돈으로
 "16.1": (None, "End of a court hallway by a window, three people standing close, faces in shadow"),
 "16.3": (None, "Simple illustration of a building drawing split into three pieces on paper"),
 "16.7": (None, "Simple illustration: the three pieces of a building drawing joined back together and a cash envelope placed beside it"),
 "16.10": (W, "in a court hallway counting on his fingers, serious"),
 "16.11": (None, J + "in a court hallway smiling bitterly"),
 "16.12": (W, "giving a small reassuring smile to his sister in a hallway"),
 # 16 조정 성립
 "17.1": (None, "Close-up of three red seals being stamped one after another on a court mediation document, text blurred"),
 "17.8": (None, "Three people walking down wide court steps separately, seen from behind and far away, autumn leaves"),
 "17.10": (Y, "at the bottom of court steps, turning back to look over her shoulder, autumn leaves"),
 "17.12": (None, J + "on court steps lowering her head, autumn"),
 # 17 마무리
 "18.1": (None, "A small moving truck leaving a market street in early winter morning"),
 "18.2": (None, J + "mopping the stairs of an old building in the early morning, hair tied back"),
 "18.3": (W, "standing at the bottom of the stairs with two coffees, smiling slightly"),
 "18.5": (None, f"{BLD} in winter morning sunlight, peaceful"),
 "18.7": (None, "An old household account book and a ledger on a sunny windowsill in an empty room"),
 "18.10": (None, "A notary office desk with a pen and a will document, text blurred, calm light"),
 "18.13": (None, f"Wide shot of {BLD} at sunset, camera pulling away"),
}

def lines():
    SP = {"정민": "jeongmin", "영숙": "youngsook", "정우": "jeongwoo", "상철": "sangcheol", "윤변호사": "lawyer", "어머니": "mother", "조정위원": "mediator"}
    sc, cur = [], None
    for raw in open("script.txt", encoding="utf-8"):
        l = raw.strip()
        if not l or l.startswith("# ") or l.startswith("※"): continue
        if l.startswith("## "):
            cur = {"title": re.sub(r"^## \d+ ", "", l), "lines": []}; sc.append(cur); continue
        m = re.match(r"^([^\s:]{1,5}): (.+)$", l)
        cur["lines"].append({"speaker": SP[m.group(1)], "text": m.group(2)} if m and m.group(1) in SP else {"speaker": "narrator", "text": l})
    return sc

if __name__ == "__main__":
    scenes = lines()
    ids = {f"{si}.{li}" for si, s in enumerate(scenes, 1) for li in range(1, len(s["lines"]) + 1)}
    bad = [k for k in SHOTS if k not in ids]
    assert not bad, bad
    style = "Photorealistic cinematic film still from a Korean TV drama, real Korean people, natural skin texture, 35mm lens, shallow depth of field, soft cinematic lighting, contemporary South Korea, no text, no letters, no logos, no watermark"
    json.dump({"style": style, "aspect_ratio": "16:9", "strength": 1, "chars": CHARS, "out": "images",
               "shots": [{"id": k, "char": c, "prompt": p} for k, (c, p) in SHOTS.items()]},
              open("soulid.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 기존 전속 배우 번호를 미리 넣어 학습을 건너뜀(새 학습 비용 0)
    import os; os.makedirs("soulid_out", exist_ok=True)
    json.dump({k: {"id": ACT[k]["soul_id"], "status": "completed"} for k in CHARS},
              open("soulid_out/chars.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(SHOTS), "컷,", sum(1 for c, _ in SHOTS.values() if c), "컷이 전속 배우")
