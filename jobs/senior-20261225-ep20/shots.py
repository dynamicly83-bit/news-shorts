"""20화 컷 목록 → hf.json(일반 생성, 전속 배우 없음) / longform.draft.json
id 는 "장면.대사". 그림 없는 대사는 렌더러가 앞 컷을 다른 카메라 움직임으로 이어 씀.
GRAPHIC 은 글자가 보여야 하는 서류 화면으로 graphics.py 가 직접 그림(생성하지 않음)."""
import json, re
CHARS = {
 "WIFEOLD": "a 63-year-old Korean woman with short permed gray hair, thin face with deep smile lines, faded navy cardigan, calm steady eyes",
 "WIFEMID": "a 47-year-old Korean woman with black hair tied back in a low bun, plain beige sweater, tired gentle face",
 "WIFEYOUNG": "a 35-year-old Korean woman in the 1990s, black hair in a ponytail, simple checkered shirt, bright hopeful face",
 "HUSBOLD": "a 67-year-old Korean man with thin white hair combed back, brown jacket, saggy cheeks, proud stubborn face",
 "HUSBMID": "a 50-year-old Korean man with thick black hair, tanned square face, work jumper",
 "HUSBYOUNG": "a 38-year-old Korean man in the 1990s, short black hair, tanned strong face, work clothes",
 "MIRAOLD": "a 56-year-old Korean woman with neat short brown-dyed hair, pearl earrings, elegant ivory suit, composed cold face",
 "MIRAYOUNG": "a 37-year-old Korean woman in 2003, shoulder-length straight hair, neat blouse and black skirt, polite smile",
 "DAUGHTER": "a 31-year-old Korean woman with shoulder-length black hair, gray office coat, expressive worried eyes",
 "SONMAN": "a 28-year-old Korean man with short black hair, dark hoodie, quiet serious face",
 "BOYTEEN": "a 12-year-old Korean boy in the mid 2000s, short hair, striped t-shirt",
 "YOONLAW": "a 43-year-old Korean woman lawyer with a neat bob haircut, thin glasses, plain dark suit, warm intelligent eyes",
 "OPPLAW": "a 52-year-old Korean male lawyer, slicked hair, expensive dark suit, confident face",
 "JUDGEW": "a 54-year-old Korean woman judge with short hair in a black judicial robe, composed face",
}
CT = "a plain modern Korean family courtroom with light wood desks"
VILLA = "a small old Korean villa apartment"
SHOTS = {
 # 0 콜드 오프닝 (1.1, 1.2 는 후킹용 영상)
 "1.1": "WIFEOLD standing in the doorway of "+VILLA+", holding a thick brown official envelope with both hands, looking straight into the camera with an eerily calm unreadable face, dramatic side light",
 "1.2": "Dark bedroom floor, an open dark purple wrapping cloth with five thick bundles of old yellowed documents tied with string, an old woman's hand dropping a brand-new brown envelope on top, dramatic spotlight, dust in the air",
 "1.3": "Close-up of a mail carrier's hands giving a thick brown official envelope to an elderly woman's hands at an apartment door, spring morning",
 "1.5": "WIFEOLD washing dishes at a small kitchen sink seen from behind, a brown envelope lying on the dining table in the foreground",
 "1.6": "Close-up of a young woman's hands tearing open a brown envelope at a kitchen table",
 "1.7": "DAUGHTER at a kitchen table holding papers, angry and tearful",
 "1.8": "WIFEOLD drying her hands with a towel in the kitchen, calm faint bitter smile",
 "1.9": "DAUGHTER leaning forward over the kitchen table, frustrated, eyes red",
 "1.10": "WIFEOLD opening an old wooden Korean wardrobe in a dim bedroom, seen from the side",
 "1.11": "Close-up of an elderly woman's wrinkled hands holding the tight knot of a dark purple wrapping cloth bundle on a wooden floor, soft window light",
 "1.12": "Five bundles of old yellowed documents tied with string on an open dark purple cloth, top view, text unreadable",
 "1.13": "DAUGHTER kneeling on the bedroom floor staring at stacks of old papers in disbelief",
 "1.14": "Close-up of WIFEOLD looking down at old papers, quiet resolve",
 "1.16": "HUSBOLD sitting comfortably on a leather sofa in a bright modern living room, sipping tea, unaware",
 "1.17": "Close-up of old yellowed papers being wrapped in a dark purple cloth by wrinkled hands, warm lamp light",
 "1.18": "Wide view of an empty Korean courtroom, a dark purple cloth bundle alone on the desk, dramatic light from a window",
 # 1 영숙주방
 "2.1": "Faded 1988 wedding photo style, a young Korean bride and groom standing in a modest wedding hall, warm film colors",
 "2.2": "1980s Korean sewing factory, rows of sewing machines, a young woman working with concentration, warm film tones",
 "2.3": "1994 roadside in a Korean town, a small newly opened kitchen cabinet shop, a young couple seen from behind looking up at the store front, blank sign board, warm film look",
 "2.4": "HUSBYOUNG on a ladder fixing a blank white sign board above a small shop, sunny day",
 "2.6": "HUSBYOUNG laughing on a ladder looking down, holding a hammer, sunny 1994 street",
 "2.7": "WIFEYOUNG looking up and laughing in front of a small shop, sunny 1994 street",
 "2.8": "WIFEYOUNG writing in an account ledger at a small desk among kitchen cabinet samples",
 "2.9": "WIFEYOUNG riding a crowded 1990s Korean city bus, holding a stack of lunch boxes wrapped in cloth on her lap",
 "2.10": "WIFEYOUNG carrying a baby on her back while a little girl holds her skirt, inside a small cabinet shop, 1990s",
 "2.11": "WIFEYOUNG wiping a cabinet door with a cloth, a baby sleeping on a blanket beside her, soft light",
 "2.13": "Early 2000s Korean new apartment complex under construction with cranes, a small truck loaded with kitchen cabinets driving in",
 "2.14": "2003 small upstairs office with a desk, a calculator and ledgers, an empty chair, morning light",
 "2.15": "MIRAYOUNG sitting down at an office desk with a calculator, polite, side view",
 "2.16": "MIRAYOUNG bowing slightly with a polite smile in a small office",
 "2.17": "WIFEMID smiling warmly and handing a lunch box to a younger woman in a small office",
 "2.18": "Close-up of hands packing three metal lunch boxes with Korean side dishes on a kitchen counter at dawn",
 # 2 다 식은 도시락
 "3.1": "Winter night 2005, a wall clock and an untouched dinner table for one in a small Korean home, dim light",
 "3.3": "WIFEMID walking on a dark cold winter street holding a thermal lunch box, breath visible",
 "3.4": "A dark closed small shop at night, only the second floor office window glowing warm yellow",
 "3.5": "Silhouettes of a man and a woman sitting close side by side behind window blinds, seen from outside at night, warm backlight, non-romantic distance but suspicious",
 "3.7": "WIFEMID standing still in the cold street looking up at a lit window, her face half lit, stunned",
 "3.8": "A thermal lunch box left alone on dark concrete stairs at night",
 "3.9": "The same thermal lunch box still closed on concrete stairs in cold morning light, frost",
 "3.10": "WIFEMID and MIRAYOUNG sitting face to face across an office desk, tense",
 "3.12": "MIRAYOUNG close-up, polite but cold smile, chin slightly raised, office",
 "3.13": "HUSBMID shouting at a low Korean dinner table, bowls shaking",
 "3.15": "WIFEMID at the dinner table looking straight back, hurt but firm",
 "3.16": "HUSBMID pointing his finger with a scornful face, warm kitchen light",
 "3.17": "WIFEMID sitting alone at the dinner table after everyone left, frozen",
 "3.18": "HUSBMID seen from behind walking out of an apartment door with a travel bag, March morning light",
 "3.19": "A 15-year-old Korean girl and BOYTEEN standing in a hallway watching the front door, seen from behind",
 "3.20": "BOYTEEN peeking through a half-open door with anxious eyes",
 "3.21": "HUSBMID turning his head at the doorway without meeting the boy's eyes",
 "3.22": "An empty entrance of a Korean home with one missing pair of shoes, long shadow, lonely",
 # 3 첫 번째 소장
 "4.1": "Autumn 2006, an official envelope lying on a doormat with fallen leaves",
 "4.2": "WIFEMID in a white hygienic cap and apron stirring a huge steaming pot in a school cafeteria kitchen",
 "4.3": "Close-up of a bank book and unpaid bills on a table, a woman's hand holding a calculator, text unreadable",
 "4.7": "WIFEMID reading a document under a yellow lamp at night, hand covering her mouth",
 "4.8": "WIFEMID sitting alone at the defendant's desk in "+CT+", seen from behind, small",
 "4.9": "HUSBMID in a suit speaking in "+CT+", hand on his chest, exaggerated suffering",
 "4.10": "WIFEMID standing in "+CT+", trembling but firm, holding a paper",
 "4.11": "A judge's hands closing a case file on a wooden bench, text blurred",
 "4.13": "WIFEMID walking alone out of a courthouse in autumn rain without an umbrella",
 "4.14": "Close-up of a woman's hands placing folded papers into a dark purple wrapping cloth",
 "4.16": "One thin bundle and one more bundle of documents on a dark purple cloth, snow outside the window",
 "4.18": "Three bundles of documents on a dark purple cloth, summer sunlight on the wooden floor",
 "4.19": "Four bundles of documents on a dark purple cloth, autumn light on the wooden floor",
 "4.20": "Close-up of a stack of official papers with a paper clip, an old finger pointing at a line, text blurred",
 "4.24": "Early 2010s, a mother in work clothes hugging her son in Korean military uniform at a bus terminal, daughter beside them",
 # 4 다섯 번째 소장
 "5.1": "An early summer night, a very thick brown envelope on a small kitchen table beside reading glasses",
 "5.3": "An operating room door of a Korean hospital with a red light on, empty corridor",
 "5.5": "An empty chair beside a hospital bed, evening light, lonely",
 "5.7": "A thick stack of hospital papers fanned out on a kitchen table, text unreadable, yellow lamp",
 "5.8": "WIFEOLD with reading glasses under a yellow kitchen lamp, shocked, holding a paper",
 "5.11": "Close-up of wrinkled fingers turning hospital papers one by one, yellow lamp light",
 "5.12": "Extreme close-up of an elderly finger stopped on a blurred line of a paper, dramatic shadow",
 "5.13": "WIFEOLD sitting completely still at the kitchen table at night, wall clock behind her, face slowly sinking",
 "5.14": "SONMAN standing in the kitchen doorway at night in a t-shirt, lit by the open refrigerator",
 "5.15": "WIFEOLD taking off her reading glasses, tired eyes, kitchen lamp",
 "5.18": "SONMAN sitting down across from his elderly mother at a small kitchen table at night, papers between them",
 "5.20": "SONMAN close-up speaking with frustration and pity, night kitchen",
 "5.21": "WIFEOLD close-up, wounded, trying to keep composure",
 "5.23": "WIFEOLD tapping a document with her finger while speaking firmly to her son, night kitchen",
 "5.25": "SONMAN lowering his head in silence at the kitchen table",
 "5.26": "Close-up of wrinkled hands carefully folding one sheet of paper",
 "5.27": "Close-up of a folded paper being tucked deep inside a dark purple cloth bundle",
 "5.29": "Blue dawn light outside a kitchen window, a purple bundle on the table",
 # 5 상견례
 "6.1": "DAUGHTER in a bright dress introducing her fiance, a 30-year-old Korean man in a suit, to her elderly mother at home, happy",
 "6.2": "WIFEOLD on the phone by a window, hesitant",
 "6.4": "HUSBOLD in a suit arriving at a traditional Korean restaurant entrance",
 "6.5": "WIFEOLD and HUSBOLD sitting side by side stiffly at a long formal Korean restaurant table, a gap between them",
 "6.6": "Formal family meeting in a Korean restaurant private room, an elegant middle-aged Korean woman seen over the shoulder asking a question",
 "6.8": "WIFEOLD about to speak, HUSBOLD beside her raising his hand to speak first, restaurant",
 "6.9": "HUSBOLD speaking with a fake pitiful face at a restaurant table, tapping his temple",
 "6.11": "Chopsticks frozen in the air over a table full of Korean dishes, everyone's hands still",
 "6.12": "WIFEOLD at the restaurant table, lips pressed tight, hand clenching her skirt under the table",
 "6.14": "DAUGHTER at the restaurant table staring at her father, pale with shock and anger",
 "6.15": "HUSBOLD putting down a water glass calmly, restaurant",
 "6.16": "Night parking lot in heavy rain, DAUGHTER holding on to the sleeve of an old man in a suit, both soaked, car headlights behind them",
 "6.18": "HUSBOLD in the rain turning his face away beside a car, cold",
 "6.19": "Close-up of a young woman's hand taking off an engagement ring at night",
 "6.21": "DAUGHTER sitting on the edge of a bed in the dark, holding a small ring box",
 "6.23": "DAUGHTER standing in a dark hallway in front of a closed door, forehead almost touching the door",
 "6.25": "DAUGHTER close-up in the dark hallway, tears but fierce eyes",
 "6.26": "An elderly woman curled up under a blanket in the dark, seen from behind, dim moonlight",
 # 6 따질 의미가 없다
 "7.1": "Exterior of a modern Korean courthouse in autumn, wide shot, no people",
 "7.2": "WIFEOLD and HUSBOLD sitting on the same long bench in a courthouse corridor with a wide gap between them",
 "7.4": "HUSBOLD on a courthouse bench speaking tiredly without looking at her",
 "7.5": "WIFEOLD on a courthouse bench looking straight ahead, dignified",
 "7.7": "WIFEOLD turning to face him, eyes sharp, courthouse corridor",
 "7.8": "HUSBOLD turning his head away, avoiding eyes, courthouse corridor",
 "7.11": "WIFEOLD alone at a desk in "+CT+", the opposite side has a lawyer and an old man",
 "7.12": "WIFEOLD half standing, holding out a hand to explain in "+CT,
 "7.13": "JUDGEW speaking gently from the bench in "+CT,
 "7.14": "Close-up of a hand taking an envelope from a snowy mailbox",
 "7.17": "WIFEOLD sitting on the bare living room floor reading a document, snow falling outside the window",
 "7.20": "WIFEOLD closing her eyes, leaning against the wall, exhausted, winter light",
 "7.23": "DAUGHTER standing at the entrance still in shoes and coat, out of breath, holding a phone",
 "7.25": "WIFEOLD sitting on the floor slowly looking up, expression draining",
 "7.26": "DAUGHTER holding out a folded official document with a trembling hand",
 "7.29": "WIFEOLD close-up, eyes wide then hardening, a single tear, dramatic low light",
 # 7 보자기를 풀다
 "8.1": "WIFEOLD lying sick under a blanket, a damp towel on her forehead, gray daylight",
 "8.2": "WIFEOLD in a white hygienic cap stirring a huge steaming soup pot in a school kitchen",
 "8.3": "A big metal ladle fallen on a wet kitchen floor, soup splashed, an elderly woman's boots",
 "8.4": "A 55-year-old Korean kitchen coworker in white cap whispering kindly to WIFEOLD at the back door of a school kitchen",
 "8.6": "WIFEOLD sitting on a city bus holding a dark purple cloth bundle tightly on her lap, winter sunlight through the window",
 "8.7": "YOONLAW greeting kindly across a desk in a small modest legal consultation office",
 "8.8": "WIFEOLD sitting in a consultation office with a purple bundle on her lap, humble",
 "8.10": "Close-up of wrinkled hands untying a dark purple bundle on an office desk, a lawyer watching",
 "8.11": "Six bundles of old documents spread across an office desk on a dark purple cloth, top view, text unreadable",
 "8.12": "YOONLAW looking at piles of documents, astonished",
 "8.14": "YOONLAW reading old documents carefully, piles around her, wall clock behind",
 "8.16": "Close-up of a woman lawyer's hand stopping on a single folded paper, her eyes in soft focus behind",
 "8.18": "YOONLAW looking up from a paper with a changed, sharp gaze",
 "8.19": "WIFEOLD answering quietly in the office, hands folded",
 "8.21": "YOONLAW leaning forward speaking earnestly across the desk, winter sunlight",
 "8.22": "WIFEOLD close-up, eyes filling with tears of being understood, winter sunlight",
 "8.25": "WIFEOLD with a faint confident smile, holding the purple cloth",
 # 8 의심하는 여자
 "9.1": "HUSBOLD and SONMAN sitting across from each other at a cafe window table in summer",
 "9.3": "HUSBOLD leaning in and speaking in a low voice at a cafe",
 "9.4": "Close-up of an old man's hand pushing a white envelope across a cafe table",
 "9.5": "SONMAN close-up asking seriously at a cafe",
 "9.6": "HUSBOLD startled, raising his voice at a cafe table",
 "9.8": "Close-up of a young man's hand pushing a white envelope back across a cafe table",
 "9.9": "WIFEOLD answering a phone in an alley under a street lamp at dusk",
 "9.11": "MIRAOLD on the phone by luxurious curtains in a spacious living room, seen half from behind, cold smile",
 "9.12": "WIFEOLD on the phone under a street lamp, unshaken",
 "9.15": "WIFEOLD on the phone under a street lamp, sharp calm eyes, slight smile",
 "9.17": "MIRAOLD lowering her phone, face stiff, luxurious living room",
 "9.18": "WIFEOLD trimming green onions on the kitchen floor, SONMAN sitting down quietly beside her",
 "9.19": "SONMAN close-up with lowered eyes, apologetic, kitchen",
 "9.22": "WIFEOLD patting her son's back with one hand, kitchen floor, green onions",
 "9.23": "Close-up of a young man's hands tying a dark purple cloth bundle",
 # 9 증거가 없습니다
 "10.1": "Spring, cherry blossoms in front of a modern Korean courthouse, no people",
 "10.2": "WIFEOLD and YOONLAW sitting side by side at the plaintiff's desk in "+CT+", a purple bundle on the desk",
 "10.3": "OPPLAW standing and speaking confidently in "+CT,
 "10.5": "OPPLAW flipping through papers with a relaxed smirk in "+CT,
 "10.7": "DAUGHTER and SONMAN in the courtroom gallery, tense, DAUGHTER covering her mouth",
 "10.9": "WIFEOLD at the plaintiff's desk with lowered head, long shadow, "+CT,
 "10.10": "MIRAOLD standing in the center of "+CT+", elegant and composed",
 "10.12": "OPPLAW asking a question with an open hand gesture in "+CT,
 "10.13": "MIRAOLD answering calmly in "+CT+", hands folded, a ring on her finger",
 "10.15": "MIRAOLD close-up shaking her head with an innocent face",
 "10.16": "MIRAOLD dabbing the corner of her dry eye with a handkerchief in court",
 "10.17": "HUSBOLD nodding slowly at the defendant's desk in "+CT,
 "10.18": "Close-up of wrinkled hands gripping the knot of a dark purple bundle on a lap",
 "10.19": "JUDGEW looking toward the plaintiff's side in "+CT,
 "10.20": "YOONLAW standing up from the plaintiff's desk, determined, low angle, "+CT,
 # 10 종이 한 장
 "11.1": "YOONLAW standing face to face with MIRAOLD in "+CT+", wide shot, tension",
 "11.2": "MIRAOLD close-up, confident cold eyes, court",
 "11.3": "YOONLAW close-up, calm piercing eyes, court",
 "11.6": "MIRAOLD slightly uneasy, touching her pearl earring, court",
 "11.7": "Close-up of a hand taking a yellowed old document out of a purple cloth bundle on a courtroom desk",
 "11.9": "YOONLAW holding up an old yellowed paper in "+CT,
 "11.10": "Close-up of a woman lawyer's hands slowly unfolding a single folded sheet of paper in a silent courtroom, dramatic light",
 "11.12": "YOONLAW pointing toward the defendant's desk with a paper in her other hand, "+CT,
 "11.13": "HUSBOLD slowly raising his head, confused then alarmed, court",
 "11.15": "MIRAOLD close-up, color draining from her face, lips parted, court",
 "11.18": "Wide silent courtroom, everyone frozen, one sheet of paper held in the center",
 "11.19": "YOONLAW speaking coolly in "+CT,
 "11.20": "MIRAOLD stammering, hand shaking, court",
 "11.23": "HUSBOLD half standing, flustered, waving his hand, court",
 "11.24": "OPPLAW grabbing the old man's sleeve to stop him, panicked, court",
 "11.25": "HUSBOLD holding a sheet of paper with trembling hands, reading, court",
 "11.27": "WIFEOLD at the plaintiff's desk raising her head, light falling on her face, court",
 "11.28": "JUDGEW looking warmly but seriously at someone, court",
 "11.32": "WIFEOLD standing up slowly at the plaintiff's desk in "+CT,
 "11.33": "WIFEOLD standing and speaking quietly in court, honest eyes",
 "11.34": "Flashback in blue tone, an elderly woman under a kitchen lamp anxiously searching through hospital papers at night",
 "11.35": "WIFEOLD close-up in court, tears welling but voice steady",
 "11.36": "WIFEOLD close-up looking straight ahead, dignified tears, court",
 "11.37": "SONMAN in the courtroom gallery bowing his head, crying silently",
 # 11 끝난 날부터
 "12.2": "OPPLAW standing, trying to keep composure in "+CT,
 "12.3": "YOONLAW arguing passionately in "+CT,
 "12.6": "HUSBOLD sitting blankly at the defendant's desk, realization on his face",
 "12.7": "WIFEOLD looking up at a high courtroom window with sunlight",
 "12.8": "Late autumn, yellow ginkgo leaves in front of a Korean courthouse after rain",
 "12.9": "JUDGEW reading a decision from the bench in "+CT,
 "12.11": "HUSBOLD with his head down at the defendant's desk, court",
 "12.12": "MIRAOLD biting her lip at the defendant's desk, court",
 "12.13": "WIFEOLD side profile listening to the decision, court",
 "12.16": "WIFEOLD close-up, eyes closed, a tear falling, relief",
 "12.19": "DAUGHTER sobbing in the courtroom gallery, SONMAN hugging her shoulder",
 "12.21": "MIRAOLD walking away alone down a courthouse corridor, HUSBOLD left behind in the background",
 "12.22": "HUSBOLD and WIFEOLD standing face to face in a courthouse corridor, distance between them",
 "12.24": "WIFEOLD answering plainly with clear eyes, courthouse corridor",
 "12.25": "HUSBOLD speaking weakly, eyes down, courthouse corridor",
 "12.26": "WIFEOLD holding a purple bundle, looking at him calmly, courthouse corridor",
 "12.28": "HUSBOLD bowing his head deeply, DAUGHTER standing far behind in the corridor out of focus",
 "12.29": "WIFEOLD asking softly, a trace of pity, courthouse corridor",
 "12.31": "WIFEOLD turning away with a light step, courthouse corridor",
 "12.32": "An elderly woman walking down wide courthouse steps with her adult daughter and son, seen from behind, yellow leaves",
 # 12 마무리
 "13.1": "WIFEOLD at a bank counter in spring, receiving a new blank bankbook with both hands, bright",
 "13.3": "Close-up of an elderly woman's hand holding a ballpoint pen over a blank bankbook cover on a table, spring light",
 "13.6": "DAUGHTER smiling and asking at a bright kitchen table",
 "13.7": "WIFEOLD laughing brightly at a kitchen table, spring sunlight",
 "13.8": "An elderly mother and two adult children cutting old papers into small pieces together on a living room floor, laughing",
 "13.10": "SONMAN holding up a dark purple cloth, living room",
 "13.11": "WIFEOLD taking the purple cloth back with a smile",
 "13.12": "A clean dark purple cloth hanging on a rooftop clothesline under a clear blue sky, Korean low-rise neighborhood behind",
 "13.13": "Close-up of wrinkled hands packing three lunch boxes with Korean side dishes on a sunny kitchen table",
 "13.15": "Close-up of glossy black soybean side dish being spooned generously into a lunch box",
 "13.16": "Close-up of three lunch boxes being wrapped in a dark purple cloth, warm sunlight",
 "13.17": "WIFEOLD sitting by a sunny window, peaceful side profile",
 "13.19": "A brown envelope and a pair of reading glasses on a clean table, soft light",
 "13.21": "A friendly legal consultation desk with two chairs and a plant, no people, soft light",
 "13.22": "Shredded old papers in a paper bag beside a window, soft light",
 "13.24": "WIFEOLD and two kitchen coworkers walking happily along a Korean beach, seen from behind, wide shot",
 "13.26": "A purple cloth lunch bundle on a bench facing the calm sea at sunset, no people",
}
# 비용을 줄이려고 뺀 컷 (앞 컷을 다른 움직임으로 이어 씀)
for k in "1.5 1.8 2.2 2.6 2.10 2.13 2.17 3.10 3.15 3.20 3.21 4.3 4.11 5.3 5.7 5.21 5.25 5.29 6.2 6.4 6.8 6.15 6.21 7.4 7.25 8.1 8.3 8.7 8.14 8.19 9.6 9.17 9.22 10.5 10.9 10.12 10.16 10.19 11.3 11.9 11.19 11.27 11.33 12.2 12.6 12.12 12.24 12.31 13.3 13.6 13.10 13.11 13.21 13.22".split(): SHOTS.pop(k)
GRAPHIC = ["4.5", "4.6", "4.23", "7.15", "7.28", "11.14", "11.16", "11.17", "11.22", "12.4", "13.4"]
VID = {
 "1.1": ("the elderly woman slowly lowers her eyes to the brown envelope, then looks up into the camera with a calm chilling stare, slow camera push-in", "dolly_in"),
 "1.2": ("the hand drops the new envelope onto the pile, dust rises, the papers settle, slow camera push-in", "dolly_in"),
 "1.11": ("the wrinkled hands untie the knot and the purple cloth falls open revealing old papers, natural motion, slow push-in", "dolly_in"),
 "6.16": ("heavy rain pours, the young woman pulls the old man's sleeve and pleads crying, he does not turn around, slow push-in", "dolly_in"),
 "11.10": ("the hands slowly unfold the folded sheet of paper completely, slow camera push-in", "dolly_in"),
 "13.12": ("the purple cloth flutters gently in the wind on the clothesline, clouds drift, slow push-in", "dolly_in"),
}
SP = {"영숙": "youngsook", "기철": "kicheol", "미라": "mira", "수진": "sujin", "준호": "junho", "윤변호사": "lawyer", "상대변호사": "opplawyer", "재판장": "judge"}
# 장면별 배경음악 (렌더러가 2초씩 겹쳐 이어 끊기지 않음)
BGM = [f + ".mp3" for f in ("dark_fog dreamer sad_trio gymnopedie1 lightless_dawn sad_trio lightless_dawn gymnopedie1 "
                            "interloper dark_fog long_note_four inspired heartwarming").split()]
def V(n, g, a): return {"name": n, "gender": g, "age": a, "provider": "elevenlabs"}
VOICES = {
 "narrator": {"name": "해설", "desc": "슬기 고정 해설", "fixed": "narrator", "gender": "female", "age": 52, "provider": "elevenlabs"},
 "youngsook": V("영숙(64)", "female", 64), "kicheol": V("기철(67)", "male", 67), "mira": V("미라(56)", "female", 56),
 "sujin": V("수진(32)", "female", 32), "junho": V("준호(29)", "male", 29), "lawyer": V("윤변호사(43)", "female", 43),
 "opplawyer": V("상대변호사(52)", "male", 52), "judge": V("재판장(54)", "female", 54)}
def lines():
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
    for sc, b in zip(scenes, BGM): sc["bgm"] = b
    ids = {f"{si}.{li}" for si, s in enumerate(scenes, 1) for li in range(1, len(s["lines"]) + 1)}
    bad = [k for k in list(SHOTS) + GRAPHIC + list(VID) if k not in ids]; assert not bad, bad
    assert not set(SHOTS) & set(GRAPHIC); assert set(VID) <= set(SHOTS)
    style = "Photorealistic cinematic film still from a Korean TV drama, real Korean people, natural skin texture, 35mm lens, shallow depth of field, soft natural cinematic lighting, South Korea, no text, no letters, no subtitles, no logos, no watermark"
    items = []
    for k, p in SHOTS.items():
        it = {"id": k, "prompt": p}
        if k in VID: it["video"] = {"prompt": VID[k][0], "model": "/lightricks/ltx-2.5/image-to-video/fast", "camera": VID[k][1]}
        items.append(it)
    json.dump({"image_model": "soul/cinema", "resolution": "1080p", "style": style, "chars": CHARS, "items": items},
              open("hf.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lf = {"name": "senior-20261225-ep20",
          "title": "\"남편이 여섯 번째 이혼 소장을 보냈습니다\" 아내가 장롱에서 꺼낸 보자기",
          "size": [1920, 1080], "notice": "실화를 바탕으로 재구성하였습니다. 인물·지명 등은 실제 인물과는 상관없습니다.",
          "motif": "실화 재구성", "voices": VOICES, "images": "higgsfield", "render": 1, "scenes": scenes}
    json.dump(lf, open("longform.draft.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(SHOTS), "컷 + 직접", len(GRAPHIC), "/", sum(len(s["lines"]) for s in scenes), "문장")
    # 같은 그림이 4줄 넘게 이어지는 곳
    run = 0
    for si, s in enumerate(scenes, 1):
        for li in range(1, len(s["lines"]) + 1):
            k = f"{si}.{li}"; run = 0 if k in SHOTS or k in GRAPHIC else run + 1
            if run >= 3: print("길게 이어짐", k)
