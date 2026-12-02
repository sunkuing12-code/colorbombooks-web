# -*- coding: utf-8 -*-
"""
컬러봄북스 (ColorBom Books) / 애니멀랜드 — 보미·루루·나보·레오 4종
한국어(KO) 및 영문(EN) 16종 디지털 PDF 생성기 (v2 — 문구·브랜드명·활용가이드 전면 정비)
- 규격: 190mm x 260mm (일반 공책·노트 크기), 300DPI 캔버스 렌더링, 사방 안전 여백 18mm, 총 16페이지
- 수정 사항:
  1) '연필깎이' 및 색연필 한정 문구 전면 제거 -> '그림 용품(수채 색연필·물감·마카 등)' + '태블릿/스마트폰 채색' 반영
  2) 영문 브랜드 오타 'Collabom Books' -> 'ColorBom Books' 전체 통일
  3) 출력·디지털 채색 모두 선명하도록 175 DPI / quality 84 최적화
  4) colorbombooks-pdf 백엔드의 4종 PDF({key}-16p.pdf)까지 자동 동기화
"""

import os
import shutil
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

DPI = 300
OUT_DPI = 175
MM_TO_INCH = 1.0 / 25.4
PAGE_W = int(round(190 * MM_TO_INCH * DPI))  # 2244 px (190mm)
PAGE_H = int(round(260 * MM_TO_INCH * DPI))  # 3071 px (260mm)
SAFE_MARGIN = int(round(18 * MM_TO_INCH * DPI))  # 212 px (18mm)

CREAM_BG = (253, 246, 236)       # #FDF6EC
WHITE_PAPER = (255, 253, 249)    # #FFFDF9
COCOA_DARK = (46, 31, 20)        # #2E1F14
COCOA_MID = (88, 63, 46)         # #583F2E
COCOA_LIGHT = (128, 104, 86)     # #806856
LINE_BORDER = (210, 190, 164)    # #D2BEA4
RULED_LINE = (216, 200, 178)     # #D8C8B2

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
PDF_OUT_DIR = ASSETS_DIR / "pdfs"
LOGO_PATH = ASSETS_DIR / "collabom-logo.png"
BACKEND_PDF_DIR = ROOT_DIR.parent / "colorbombooks-pdf" / "assets" / "pdfs"


def load_fonts():
    malgun_path = r"C:\Windows\Fonts\malgun.ttf"
    malgun_bd_path = r"C:\Windows\Fonts\malgunbd.ttf"
    batang_path = r"C:\Windows\Fonts\batang.ttc"

    sans_file = malgun_path
    sans_bd_file = malgun_bd_path if os.path.exists(malgun_bd_path) else malgun_path
    serif_file = sans_bd_file if os.path.exists(sans_bd_file) else (batang_path if os.path.exists(batang_path) else malgun_path)

    return {
        "cover_sub": ImageFont.truetype(sans_bd_file, 44),
        "cover_title": ImageFont.truetype(serif_file, 82),
        "cover_note": ImageFont.truetype(sans_bd_file, 50),
        "toc_header": ImageFont.truetype(serif_file, 80),
        "toc_sub": ImageFont.truetype(sans_bd_file, 40),
        "toc_item": ImageFont.truetype(sans_bd_file, 50),
        "toc_page": ImageFont.truetype(sans_bd_file, 44),
        "page_header": ImageFont.truetype(sans_bd_file, 46),
        "page_badge": ImageFont.truetype(sans_bd_file, 36),
        "story_text": ImageFont.truetype(sans_bd_file, 38),
        "story_body": ImageFont.truetype(sans_bd_file, 42),
        "diary_label": ImageFont.truetype(sans_bd_file, 40),
        "diary_mood": ImageFont.truetype(sans_bd_file, 36),
        "diary_hint": ImageFont.truetype(sans_file, 33),
        "page_num": ImageFont.truetype(sans_bd_file, 40),
        "colophon": ImageFont.truetype(sans_bd_file, 35),
        "spec_title": ImageFont.truetype(sans_bd_file, 42),
        "spec_body": ImageFont.truetype(sans_file, 34),
    }


CHARACTER_SPECS = [
    {
        "key": "bomi",
        "char_short_ko": "보미",
        "char_short_en": "Bomi",
        "char_name_ko": "팬더 보미",
        "char_name_en": "Panda Bomi",
        "title_full_ko": "컬러봄북스 / 애니멀랜드 - 보미",
        "title_full_en": "ColorBom Books / Animal Land - Bomi",
        "subtitle_ko": "다크서클도 괜찮아, 시원한 물놀이와 달콤한 아이스크림의 하루",
        "subtitle_en": "Dark Circles Are Okay — Cool Water Play & Sweet Ice Cream Dreams",
        "accent": (99, 122, 101),
        "cover_img": ASSETS_DIR / "series" / "bomi" / "s3-color.png",
        "chapters": [
            {
                "num": 1,
                "title_ko": "1. 관람석의 보미",
                "title_en": "1. Bomi at the Viewing Stands",
                "story_ko": [
                    "관람석 맞은편 나무 그늘에 앉아 따스한 햇살을 받으며 꾸벅꾸벅 낮잠을 자는 보미예요.",
                    "조용히 감긴 눈꺼풀 위로 시원한 물소리가 들려오며 오늘의 다정한 꿈이 시작됩니다."
                ],
                "story_en": [
                    "Sitting in the gentle shade opposite the viewing stands, Bomi naps beneath the warm afternoon sun.",
                    "Over her softly closed eyelids, the sound of cool splashing water drifts in and begins her tender dream."
                ],
                "line": ASSETS_DIR / "series" / "bomi" / "s1-line.png",
                "color": ASSETS_DIR / "series" / "bomi" / "s1-color.png",
            },
            {
                "num": 2,
                "title_ko": "2. 보미의 워터밤",
                "title_en": "2. Bomi's Water Bomb Festival",
                "story_ko": [
                    "꿈속에서 펼쳐진 신나는 워터밤 축제! 사방에서 시원한 물줄기가 분수처럼 솟아올라요.",
                    "다크서클이 턱밑까지 내려와도 아랑곳하지 않고 물장구를 치는 보미의 얼굴이 해맑게 빛납니다."
                ],
                "story_en": [
                    "In her dream, an exciting Water Bomb festival bursts to life with cool jets of water sparkling all around.",
                    "Even with dark circles drooping low, Bomi splashes with pure joy and her face beams brightly."
                ],
                "line": ASSETS_DIR / "series" / "bomi" / "s2-line.png",
                "color": ASSETS_DIR / "series" / "bomi" / "s2-color.png",
            },
            {
                "num": 3,
                "title_ko": "3. 아이스크림 매점",
                "title_en": "3. The Sweet Ice Cream Shop",
                "story_ko": [
                    "신나게 물놀이를 마치고 보송보송해진 걸음으로 멈춰 선 달콤한 아이스크림 매점 앞이에요.",
                    "알록달록한 간식 향기가 솔솔 풍기는 이곳은 보미의 작은 행복이 머무는 아지트랍니다."
                ],
                "story_en": [
                    "After playing in the water, Bomi stops in front of the pastel ice cream shop filled with sweet aromas.",
                    "Decorated with colorful treats, this cozy corner is where Bomi's little everyday happiness lingers."
                ],
                "line": ASSETS_DIR / "series" / "bomi" / "s3-line.png",
                "color": ASSETS_DIR / "series" / "bomi" / "s3-color.png",
            },
            {
                "num": 4,
                "title_ko": "4. 달콤한 아이스크림",
                "title_en": "4. A Sweet Bite of Ice Cream",
                "story_ko": [
                    "기다리던 아이스크림을 크게 한입 베어 물자, 사르르 녹는 시원함이 입안 가득 퍼져 나가요.",
                    "피로까지 단번에 잊게 해주는 달콤함에 보미의 두 눈이 분홍빛 하트로 반짝입니다."
                ],
                "story_en": [
                    "As she takes a big bite of her ice cream, cool creamy sweetness melts softly across her tongue.",
                    "Every trace of tiredness disappears at once, and Bomi's eyes sparkle brightly like pink hearts."
                ],
                "line": ASSETS_DIR / "series" / "bomi" / "s4-line.png",
                "color": ASSETS_DIR / "series" / "bomi" / "s4-color.png",
            },
            {
                "num": 5,
                "title_ko": "5. 편안한 마음",
                "title_en": "5. A Peaceful Evening Heart",
                "story_ko": [
                    "어느덧 노을이 내려앉고 은은한 정원 조명 아래에서 보미는 천천히 숨을 고릅니다.",
                    "시원했던 물방울과 달콤했던 아이스크림의 여운을 떠올리며 오늘 하루의 행복을 되새겨요."
                ],
                "story_en": [
                    "Beneath the soft evening garden lights, Bomi takes a slow, peaceful breath as twilight settles in.",
                    "She quietly savors the memory of cool water drops and sweet ice cream that made her day shine."
                ],
                "line": ASSETS_DIR / "series" / "bomi" / "s5-line.png",
                "color": ASSETS_DIR / "series" / "bomi" / "s5-color.png",
            },
            {
                "num": 6,
                "title_ko": "6. 아늑한 잠자리",
                "title_en": "6. Cozy Bedtime & Tomorrow's Dream",
                "story_ko": [
                    "포근한 이불을 덮고 아늑한 잠자리에 누운 보미의 입가에 잔잔한 미소가 번집니다.",
                    "다크서클이 내려와도 내일 또 즐겁게 물놀이를 할 수 있다는 설레는 꿈속으로 천천히 빠져들어요."
                ],
                "story_en": [
                    "Tucked under a warm blanket in her cozy bed, a gentle smile rests on Bomi's sleepy face.",
                    "She drifts into a fluttering dream, knowing that even with dark circles, she can splash happily again tomorrow."
                ],
                "line": ASSETS_DIR / "series" / "bomi" / "s6-line.png",
                "color": ASSETS_DIR / "series" / "bomi" / "s6-color.png",
            },
        ],
    },
    {
        "key": "lulu",
        "char_short_ko": "루루",
        "char_short_en": "Lulu",
        "char_name_ko": "기린 루루",
        "char_name_en": "Giraffe Lulu",
        "title_full_ko": "컬러봄북스 / 애니멀랜드 - 루루",
        "title_full_en": "ColorBom Books / Animal Land - Lulu",
        "subtitle_ko": "목을 살짝 구부려도 마냥 행복한 회전목마와 기린 츄러스의 하루",
        "subtitle_en": "Happy on the Carousel Even with a Bent Neck — Lulu's Sweet Day",
        "accent": (197, 130, 120),
        "cover_img": ASSETS_DIR / "series" / "lulu" / "s4-color.png",
        "chapters": [
            {
                "num": 1,
                "title_ko": "1. 사파리 관람차 하트 인사",
                "title_en": "1. Safari Tram Heart Greeting",
                "story_ko": [
                    "사파리 관람차를 향해 긴 목을 다정하게 내밀며 반가운 하트 인사를 건네는 루루예요.",
                    "관람차에 탄 사람들도 루루의 따뜻한 눈빛에 환하게 손을 흔들며 사랑스러운 마음이 오갑니다."
                ],
                "story_en": [
                    "Leaning her long neck gently toward the safari tram, Lulu greets the visitors with floating hearts.",
                    "Passengers aboard wave back with warm smiles as affectionate feelings connect their hearts."
                ],
                "line": ASSETS_DIR / "series" / "lulu" / "s1-line.png",
                "color": ASSETS_DIR / "series" / "lulu" / "s1-color.png",
            },
            {
                "num": 2,
                "title_ko": "2. 회전목마의 꿈",
                "title_en": "2. Dreaming of the Carousel",
                "story_ko": [
                    "다정한 인사를 나누던 그 순간, 멀리서 들려오는 오르골 멜로디에 루루의 마음이 설레기 시작해요.",
                    "반짝이는 회전목마에 올라타 봄바람처럼 우아하게 회전하는 꿈을 꾸며 발걸음을 옮깁니다."
                ],
                "story_en": [
                    "In that warm moment, a gentle music-box melody drifts from afar and makes Lulu's heart flutter.",
                    "She dreams of stepping onto the glowing carousel and riding as gracefully as a spring breeze."
                ],
                "line": ASSETS_DIR / "series" / "lulu" / "s2-line.png",
                "color": ASSETS_DIR / "series" / "lulu" / "s2-color.png",
            },
            {
                "num": 3,
                "title_ko": "3. 행복한 회전목마",
                "title_en": "3. Riding the Carousel with Joy",
                "story_ko": [
                    "키가 크고 목이 길어 회전목마 지붕 아래에서 머리를 살짝 구부린 채 타야 하지만 괜찮아요.",
                    "조금 숙인 그 자세마저도 꿈꾸던 회전목마 위에 있다는 사실만으로 루루는 세상을 다 가진 듯 행복합니다."
                ],
                "story_en": [
                    "Because of her tall neck, Lulu has to bend her head gently beneath the carousel roof as it spins.",
                    "Yet even that slightly bowed posture feels like pure happiness simply because her carousel dream came true."
                ],
                "line": ASSETS_DIR / "series" / "lulu" / "s3-line.png",
                "color": ASSETS_DIR / "series" / "lulu" / "s3-color.png",
            },
            {
                "num": 4,
                "title_ko": "4. 매점과 최애 기린 츄러스",
                "title_en": "4. Sweet Shop & Giraffe-Shaped Churros",
                "story_ko": [
                    "회전목마에서 내려 고소한 계피 향기를 따라 도착한 매점 앞에 루루의 최애 간식이 기다리고 있어요.",
                    "루루를 쏙 빼닮은 귀여운 기린 모양 츄러스는 보기만 해도 미소가 지어지는 달콤한 선물입니다."
                ],
                "story_en": [
                    "Following the warm scent of cinnamon to the snack shop, Lulu finds her favorite giraffe-shaped churros waiting for her.",
                    "Shaped just like Lulu herself, the crispy golden treat brings an instant smile to her face."
                ],
                "line": ASSETS_DIR / "series" / "lulu" / "s4-line.png",
                "color": ASSETS_DIR / "series" / "lulu" / "s4-color.png",
            },
            {
                "num": 5,
                "title_ko": "5. 달콤한 기린 츄러스",
                "title_en": "5. Savory-Sweet Churros & Heart Eyes",
                "story_ko": [
                    "따끈한 기린 츄러스를 바삭하게 한입 베어 물자, 고소하고 달콤한 설탕 향이 입안 가득 퍼져요.",
                    "기분 좋은 달콤함에 루루의 두 눈이 반짝이는 하트로 물들며 하루의 피로가 사르르 녹아내립니다."
                ],
                "story_en": [
                    "Taking a crispy bite of her warm giraffe-shaped churros, savory cinnamon sugar fills her mouth with bliss.",
                    "Delighted by the sweet flavor, Lulu's eyes sparkle into bright hearts as her whole body relaxes."
                ],
                "line": ASSETS_DIR / "series" / "lulu" / "s5-line.png",
                "color": ASSETS_DIR / "series" / "lulu" / "s5-color.png",
            },
            {
                "num": 6,
                "title_ko": "6. 사파리의 다정한 밤",
                "title_en": "6. Gentle Safari Night & Carousel Promise",
                "story_ko": [
                    "관람이 끝난 조용한 사파리의 밤, 언젠가는 목을 구부리지 않고도 마음껏 타는 상상을 해봅니다.",
                    "내일도 다시 찾아올 회전목마의 음악 소리를 기다리며 루루는 별빛 아래에서 다정한 꿈을 꿔요."
                ],
                "story_en": [
                    "In the quiet safari after closing time, Lulu imagines riding freely under an open sky without bending her neck.",
                    "Knowing the carousel music will return again tomorrow, she drifts into a peaceful dream beneath the stars."
                ],
                "line": ASSETS_DIR / "series" / "lulu" / "s6-line.png",
                "color": ASSETS_DIR / "series" / "lulu" / "s6-color.png",
            },
        ],
    },
    {
        "key": "nabo",
        "char_short_ko": "나보",
        "char_short_en": "Nabo",
        "char_name_ko": "나무늘보 나보",
        "char_name_en": "Sloth Nabo",
        "title_full_ko": "컬러봄북스 / 애니멀랜드 - 나보",
        "title_full_en": "ColorBom Books / Animal Land - Nabo",
        "subtitle_ko": "느릿함 속에 숨겨둔 청룡열차 맨 앞자리 오픈런과 시원한 콜라의 하루",
        "subtitle_en": "An Open-Run Dash for the Front Row & Refreshing Cola Daydreams",
        "accent": (180, 131, 86),
        "cover_img": ASSETS_DIR / "series" / "nabo" / "s4-color.png",
        "chapters": [
            {
                "num": 1,
                "title_ko": "1. 나무 위 평온한 낮잠",
                "title_en": "1. A Peaceful Nap on the Tree Branch",
                "story_ko": [
                    "관람석 맞은편 튼튼한 나뭇가지에 폭 안기듯 매달려 평화롭게 낮잠을 자는 나보예요.",
                    "따뜻한 햇살과 살랑이는 바람 속에서 느릿해 보이지만 마음속에는 누구보다 짜릿한 꿈이 자라고 있답니다."
                ],
                "story_en": [
                    "Clinging snugly to a sturdy branch opposite the viewing stands, Nabo enjoys a peaceful afternoon nap.",
                    "Bathed in warm sunlight, he looks unhurried on the outside while an exciting dream stirs within his heart."
                ],
                "line": ASSETS_DIR / "series" / "nabo" / "s1-line.png",
                "color": ASSETS_DIR / "series" / "nabo" / "s1-color.png",
            },
            {
                "num": 2,
                "title_ko": "2. 맨 앞자리 오픈런 질주",
                "title_en": "2. Open-Run Dash for the Very Front Row",
                "story_ko": [
                    "드디어 기다리던 개장 시간! 청룡열차 맨 앞자리를 사수하기 위해 나보가 전속력으로 오픈런을 시작해요.",
                    "평소에는 세상에서 가장 느긋하던 발걸음에 뜨거운 열정과 설렘이 가득 실려 바람을 가릅니다."
                ],
                "story_en": [
                    "The gates finally open! Determined to claim the very front row of the roller coaster, Nabo dashes ahead in a bold open run.",
                    "His usually slow footsteps are suddenly filled with fiery passion and thrilling excitement."
                ],
                "line": ASSETS_DIR / "series" / "nabo" / "s2-line.png",
                "color": ASSETS_DIR / "series" / "nabo" / "s2-color.png",
            },
            {
                "num": 3,
                "title_ko": "3. 청룡열차 맨 앞자리",
                "title_en": "3. Thrill of the Roller Coaster Front Seat",
                "story_ko": [
                    "꿈에 그리던 청룡열차 맨 앞자리에 앉아 하늘 높이 솟구쳤다가 거꾸로 매달리는 짜릿한 순간이에요!",
                    "모두가 눈을 질끈 감을 때도 나보는 두 팔을 활짝 벌린 채 세상에서 가장 행복한 웃음을 터뜨립니다."
                ],
                "story_en": [
                    "Seated proudly in the front row, Nabo soars high into the sky and loops upside down in a breathtaking rush.",
                    "Even at the dizzying peak of the loop, he raises his arms wide and wears the happiest smile in the world."
                ],
                "line": ASSETS_DIR / "series" / "nabo" / "s3-line.png",
                "color": ASSETS_DIR / "series" / "nabo" / "s3-color.png",
            },
            {
                "num": 4,
                "title_ko": "4. 매점의 시원한 콜라",
                "title_en": "4. Ice-Cold Cola at the Snack Shop",
                "story_ko": [
                    "심장이 두근거리는 신나는 질주를 마치고 매점에 들러 얼음이 가득 든 시원한 콜라를 주문했어요.",
                    "땀방울을 식혀주는 청량한 얼음 소리가 나보의 오후를 더욱 상쾌하게 만들어 줍니다."
                ],
                "story_en": [
                    "After his exhilarating ride, Nabo stops by the snack shop and orders a tall cup of ice-cold cola.",
                    "The clinking sound of ice cubes cools down his racing heart and refreshes his sunny afternoon."
                ],
                "line": ASSETS_DIR / "series" / "nabo" / "s4-line.png",
                "color": ASSETS_DIR / "series" / "nabo" / "s4-color.png",
            },
            {
                "num": 5,
                "title_ko": "5. 톡 쏘는 콜라 한 모금",
                "title_en": "5. A Fizzy Sip of Cola & Heart Eyes",
                "story_ko": [
                    "빨대로 시원한 콜라를 한 모금 들이켜자, 톡 쏘는 탄산이 입안 가득 상쾌하게 터져 올라요.",
                    "짜릿한 스릴 뒤에 찾아온 달콤하고 시원한 맛에 나보의 두 눈이 하트로 반짝이며 행복이 차오릅니다."
                ],
                "story_en": [
                    "With one big sip through the straw, fizzy bubbles burst refreshingly across his mouth.",
                    "Savoring the cool sweetness after a thrilling ride, Nabo's eyes sparkle into hearts as happiness brims over."
                ],
                "line": ASSETS_DIR / "series" / "nabo" / "s5-line.png",
                "color": ASSETS_DIR / "series" / "nabo" / "s5-color.png",
            },
            {
                "num": 6,
                "title_ko": "6. 나무 위 내일의 상상",
                "title_en": "6. Nighttime Daydream on His Favorite Branch",
                "story_ko": [
                    "관람이 끝난 밤, 다시 익숙한 나뭇가지에 편안하게 매달린 나보는 오늘의 바람 소리를 떠올려요.",
                    "짜릿했던 청룡열차와 톡 쏘는 콜라의 맛을 내일도 다시 즐길 상상을 하며 기분 좋게 잠이 듭니다."
                ],
                "story_en": [
                    "Back on his familiar tree branch after closing time, Nabo fondly recalls the rushing wind from earlier today.",
                    "Imagining that he will enjoy the roller coaster thrill and fizzy cola all over again tomorrow, he falls fast asleep."
                ],
                "line": ASSETS_DIR / "series" / "nabo" / "s6-line.png",
                "color": ASSETS_DIR / "series" / "nabo" / "s6-color.png",
            },
        ],
    },
    {
        "key": "leo",
        "char_short_ko": "레오",
        "char_short_en": "Leo",
        "char_name_ko": "사자 레오",
        "char_name_en": "Lion Leo",
        "title_full_ko": "컬러봄북스 / 애니멀랜드 - 레오",
        "title_full_en": "ColorBom Books / Animal Land - Leo",
        "subtitle_ko": "멋진 갈기의 설렘과 유령의 집 대소동을 넘어 달콤한 솜사탕으로 완성된 하루",
        "subtitle_en": "Fluffy Mane, Haunted House Thrills & Cotton Candy Courage",
        "accent": (116, 94, 77),
        "cover_img": ASSETS_DIR / "series" / "leo" / "s4-color.png",
        "chapters": [
            {
                "num": 1,
                "title_ko": "1. 달콤한 갈기와 속삭임",
                "title_en": "1. Fluffy Mane & Admiring Whispers",
                "story_ko": [
                    "구름처럼 풍성하고 멋진 갈기를 뽐내며 따스한 햇살 아래 앉아 있는 사자 레오예요.",
                    "지나가는 사람들이 멋지고 용감해 보인다고 속삭이는 소리에 어깨가 으쓱해지며 달콤한 꿈이 시작됩니다."
                ],
                "story_en": [
                    "Leo sits beneath the warm sun, proudly showing off his cloud-soft, golden mane.",
                    "Hearing visitors whisper about how brave and cool he looks, his heart swells and a lively dream begins."
                ],
                "line": ASSETS_DIR / "series" / "leo" / "s1-line.png",
                "color": ASSETS_DIR / "series" / "leo" / "s1-color.png",
            },
            {
                "num": 2,
                "title_ko": "2. 유령의 집 랜턴과 입장",
                "title_en": "2. Lantern Light Inside the Haunted House",
                "story_ko": [
                    "용기를 내어 작은 랜턴 하나를 들고 유령의 집 문턱을 졸린 눈으로 들어선 순간이에요!",
                    "어둑한 복도에서 오싹한 기운이 스치자마자 레오의 풍성한 갈기털이 전기에 감전된 듯 쭈뼛쭈뼛 솟아오릅니다."
                ],
                "story_en": [
                    "Carrying a glowing lantern, sleepy Leo steps into the shadowy hallway of the haunted house.",
                    "The very instant a spooky chill brushes past him, his fluffy mane bristles straight up as if zapped by electricity."
                ],
                "line": ASSETS_DIR / "series" / "leo" / "s2-line.png",
                "color": ASSETS_DIR / "series" / "leo" / "s2-color.png",
            },
            {
                "num": 3,
                "title_ko": "3. 혼비백산 유령의 집 탈출",
                "title_en": "3. Scared-Silly Leap Out of the Mansion",
                "story_ko": [
                    "깜짝 놀란 레오가 혼비백산하여 유령의 집 정문을 박차고 밖으로 한달음에 뛰쳐나왔어요!",
                    "“나 살려라!” 외치며 두 발이 땅에 닿지도 않을 만큼 허공을 날아 도망치는 모습마저 미워할 수 없이 귀여워요."
                ],
                "story_en": [
                    "Startled out of his wits, Leo bursts through the haunted mansion doors in one giant leap!",
                    "Shouting “Save me!”, he practically flies across the path with his paws high off the ground in an adorably frantic escape."
                ],
                "line": ASSETS_DIR / "series" / "leo" / "s3-line.png",
                "color": ASSETS_DIR / "series" / "leo" / "s3-color.png",
            },
            {
                "num": 4,
                "title_ko": "4. 매점과 최애 솜사탕",
                "title_en": "4. Finding Comfort at the Cotton Candy Shop",
                "story_ko": [
                    "쿵쾅거리는 가슴을 쓸어내리며 걸음을 멈춘 곳은 달콤한 설탕 향기가 가득한 매점 앞이에요.",
                    "놀란 마음을 달래줄 레오의 최애 간식, 폭신폭신한 구름 모양 솜사탕을 두 손으로 소중히 받아 듭니다."
                ],
                "story_en": [
                    "Catching his breath and calming his pounding heart, Leo arrives at the sweet-scented snack shop.",
                    "To soothe his spooked nerves, he eagerly reaches for his favorite treat—a cloud-fluffy pastel cotton candy."
                ],
                "line": ASSETS_DIR / "series" / "leo" / "s4-line.png",
                "color": ASSETS_DIR / "series" / "leo" / "s4-color.png",
            },
            {
                "num": 5,
                "title_ko": "5. 사르르 녹는 달콤 솜사탕",
                "title_en": "5. Melting Cotton Candy & Sparkling Heart Eyes",
                "story_ko": [
                    "커다란 솜사탕을 크게 한입 베어 물자, 아까의 무서움이 달콤함 속에 눈 녹듯 사르르 사라져요.",
                    "입안 가득 퍼지는 부드러운 단맛에 레오의 두 눈이 귀여운 하트로 반짝이며 다시 미소를 되찾습니다."
                ],
                "story_en": [
                    "With one big bite of cotton candy, all his earlier fright melts away into soft sugary sweetness.",
                    "Comforted by the gentle flavor, Leo's eyes sparkle into bright hearts and his warm smile returns."
                ],
                "line": ASSETS_DIR / "series" / "leo" / "s5-line.png",
                "color": ASSETS_DIR / "series" / "leo" / "s5-color.png",
            },
            {
                "num": 6,
                "title_ko": "6. 용기 있는 다짐과 달콤한 꿈",
                "title_en": "6. A Brave Promise & Cotton Candy Dreams",
                "story_ko": [
                    "관람이 끝난 고요한 초원 위에서 레오는 다음번엔 유령의 집을 꼭 씩씩하게 통과하리라 다짐해 봅니다.",
                    "포근한 갈기를 베개 삼아 누운 레오는 솜사탕처럼 달콤하고 용기 가득한 꿈을 다시 꿔봅니다."
                ],
                "story_en": [
                    "Resting on the quiet meadow after closing time, Leo promises himself that next time he will walk through the haunted house bravely.",
                    "Resting his cheek against his soft mane, he drifts back into a dream as sweet and fluffy as cotton candy."
                ],
                "line": ASSETS_DIR / "series" / "leo" / "s6-line.png",
                "color": ASSETS_DIR / "series" / "leo" / "s6-color.png",
            },
        ],
    },
]


def verify_character_isolation(spec):
    assert spec["cover_img"].exists(), f"Missing cover: {spec['cover_img']}"
    assert len(spec["chapters"]) == 6, f"Expected 6 chapters in {spec['key']}"
    for idx, ch in enumerate(spec["chapters"], start=1):
        assert ch["num"] == idx
        assert ch["line"].exists(), f"Missing line art: {ch['line']}"
        assert ch["color"].exists(), f"Missing color art: {ch['color']}"


def paste_aspect_fit(base_img, art_path, box_x, box_y, box_w, box_h, border=True):
    draw = ImageDraw.Draw(base_img)
    if border:
        draw.rounded_rectangle(
            [box_x, box_y, box_x + box_w, box_y + box_h],
            radius=28,
            fill=(255, 255, 255),
            outline=LINE_BORDER,
            width=4,
        )

    pad = 24 if border else 0
    avail_w = max(10, box_w - pad * 2)
    avail_h = max(10, box_h - pad * 2)

    with Image.open(art_path) as raw:
        art = raw.convert("RGBA")
        bg = Image.new("RGBA", art.size, (255, 255, 255, 255))
        merged = Image.alpha_composite(bg, art).convert("RGB")
        fitted = ImageOps.contain(merged, (avail_w, avail_h), method=Image.Resampling.LANCZOS)

        ox = box_x + (box_w - fitted.width) // 2
        oy = box_y + (box_h - fitted.height) // 2
        base_img.paste(fitted, (ox, oy))


def draw_centered_text(draw, y, text, font, fill=COCOA_DARK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    tx = (PAGE_W - tw) // 2
    draw.text((tx, y), text, font=font, fill=fill)


def draw_wrapped_centered_lines(draw, start_y, lines, font, fill=COCOA_DARK, width_chars=44, line_gap=54):
    cur_y = start_y
    for paragraph in lines:
        wrapped = textwrap.wrap(paragraph, width=width_chars)
        for wline in wrapped:
            draw_centered_text(draw, cur_y, wline, font, fill)
            cur_y += line_gap
    return cur_y


def draw_page_number(draw, page_num, fonts):
    txt = f"—  {page_num:02d}  —"
    draw_centered_text(draw, PAGE_H - SAFE_MARGIN - 55, txt, fonts["page_num"], COCOA_LIGHT)


def make_page_1_cover(spec, fonts, mode="diary", lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM_BG)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN

    draw.rounded_rectangle(
        [m, m, PAGE_W - m, PAGE_H - m],
        radius=36,
        fill=WHITE_PAPER,
        outline=LINE_BORDER,
        width=6,
    )
    draw.rounded_rectangle(
        [m + 24, m + 24, PAGE_W - m - 24, PAGE_H - m - 24],
        radius=28,
        outline=spec["accent"],
        width=3,
    )

    top_sub = (
        "컬러봄북스  ·  애니멀랜드 시리즈"
        if lang == "ko"
        else "COLORBOM BOOKS  ·  ANIMAL LAND SERIES"
    )
    title_txt = spec["title_full_ko"] if lang == "ko" else spec["title_full_en"]
    sub_txt = spec["subtitle_ko"] if lang == "ko" else spec["subtitle_en"]

    draw_centered_text(draw, m + 115, top_sub, fonts["cover_sub"], spec["accent"])
    draw_centered_text(draw, m + 210, title_txt, fonts["cover_title"], COCOA_DARK)
    draw_centered_text(draw, m + 335, sub_txt, fonts["story_text"], COCOA_MID)

    art_w = PAGE_W - (m + 140) * 2
    art_h = 1620
    art_x = (PAGE_W - art_w) // 2
    art_y = m + 450
    paste_aspect_fit(page, spec["cover_img"], art_x, art_y, art_w, art_h, border=True)

    pill_w = 1040
    pill_h = 112
    pill_x = (PAGE_W - pill_w) // 2
    pill_y = art_y + art_h + 80
    draw.rounded_rectangle(
        [pill_x, pill_y, pill_x + pill_w, pill_y + pill_h],
        radius=56,
        fill=spec["accent"],
    )
    if lang == "ko":
        badge_label = "컬러링 다이어리북 (다이어리 노트)" if mode == "diary" else "컬러링 스토리북 (감성 이야기책)"
    else:
        badge_label = "COLORING DIARY BOOK" if mode == "diary" else "COLORING STORYBOOK"

    draw_centered_text(draw, pill_y + 26, badge_label, fonts["cover_note"], (255, 255, 255))

    bottom_info = (
        f"190mm × 260mm (일반 공책·노트 크기)  ·  300 DPI  ·  총 16페이지  ·  {spec['char_name_ko']}"
        if lang == "ko"
        else f"190mm × 260mm (Standard Notebook Size)  ·  300 DPI  ·  16 Pages  ·  {spec['char_name_en']}"
    )
    draw_centered_text(draw, PAGE_H - m - 110, bottom_info, fonts["colophon"], COCOA_MID)
    return page


def make_page_2_cream_flyleaf(spec, fonts, mode="diary", lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM_BG)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN
    draw.rounded_rectangle(
        [m + 40, m + 40, PAGE_W - m - 40, PAGE_H - m - 40],
        radius=24,
        outline=LINE_BORDER,
        width=3,
    )
    if lang == "ko":
        lines = [
            f"《{spec['title_full_ko']}》",
            "좋아하는 그림 용품이나 태블릿·스마트폰으로 어디서나 편안하게 색칠할 수 있어요.",
            "나만의 다정한 색깔과 오늘의 이야기를 천천히 채워 보세요."
        ]
    else:
        lines = [
            f"《{spec['title_full_en']}》",
            "Color comfortably anywhere with your favorite drawing supplies or on a tablet and phone.",
            "Fill each page gently with your own warm colors and daily stories."
        ]
    draw_wrapped_centered_lines(
        draw, PAGE_H // 2 - 130, lines, fonts["story_body"], COCOA_MID, width_chars=46 if lang == "ko" else 56, line_gap=74
    )
    draw_page_number(draw, 2, fonts)
    return page


def make_page_3_toc(spec, fonts, mode="diary", lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM_BG)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN

    draw.rounded_rectangle(
        [m, m, PAGE_W - m, PAGE_H - m - 90],
        radius=32,
        fill=WHITE_PAPER,
        outline=LINE_BORDER,
        width=4,
    )

    toc_hdr = "목차" if lang == "ko" else "CONTENTS"
    draw_centered_text(draw, m + 150, toc_hdr, fonts["toc_header"], COCOA_DARK)

    if lang == "ko":
        ed_label = "컬러링 다이어리북 (190mm × 260mm 노트 크기)" if mode == "diary" else "컬러링 스토리북 (190mm × 260mm 노트 크기)"
        sub_hdr = f"{spec['title_full_ko']}  ·  {ed_label}"
    else:
        ed_label = "Coloring Diary Book (190mm × 260mm Notebook Size)" if mode == "diary" else "Coloring Storybook (190mm × 260mm Notebook Size)"
        sub_hdr = f"{spec['title_full_en']}  ·  {ed_label}"

    draw_centered_text(draw, m + 270, sub_hdr, fonts["toc_sub"], COCOA_MID)
    draw.line([m + 140, m + 360, PAGE_W - m - 140, m + 360], fill=LINE_BORDER, width=3)

    start_y = m + 450
    row_h = 310
    left_x = m + 140
    right_x = PAGE_W - m - 140

    for idx, ch in enumerate(spec["chapters"]):
        cy = start_y + idx * row_h
        even_p = 4 + idx * 2
        odd_p = 5 + idx * 2

        draw.rounded_rectangle(
            [left_x, cy, right_x, cy + 235],
            radius=22,
            fill=CREAM_BG,
            outline=LINE_BORDER,
            width=3,
        )

        paste_aspect_fit(page, ch["color"], left_x + 25, cy + 22, 190, 190, border=True)
        ch_title = ch["title_ko"] if lang == "ko" else ch["title_en"]
        draw.text((left_x + 245, cy + 42), ch_title, font=fonts["toc_item"], fill=COCOA_DARK)

        if lang == "ko":
            sub_info = (
                f"짝수 {even_p:02d}p 흑백 선화 도안   |   홀수 {odd_p:02d}p 원화·이야기 & 다이어리 줄노트"
                if mode == "diary"
                else f"짝수 {even_p:02d}p 흑백 선화 도안   |   홀수 {odd_p:02d}p 원화 & 감성 스토리"
            )
        else:
            sub_info = (
                f"Even {even_p:02d}p Line-Art   |   Odd {odd_p:02d}p Artwork, Story & Diary Note"
                if mode == "diary"
                else f"Even {even_p:02d}p Line-Art   |   Odd {odd_p:02d}p Artwork & Full Story"
            )
        draw.text((left_x + 245, cy + 132), sub_info, font=fonts["colophon"], fill=COCOA_MID)

        p_label = f"{even_p:02d}p – {odd_p:02d}p"
        bbox = draw.textbbox((0, 0), p_label, font=fonts["toc_page"])
        pw = bbox[2] - bbox[0]
        draw.text((right_x - pw - 35, cy + 85), p_label, font=fonts["toc_page"], fill=spec["accent"])

    draw_page_number(draw, 3, fonts)
    return page


def make_even_coloring_page(spec, ch, page_num, fonts, lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), WHITE_PAPER)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN

    ch_title = ch["title_ko"] if lang == "ko" else ch["title_en"]
    char_short = spec["char_short_ko"] if lang == "ko" else spec["char_short_en"]

    draw.text((m, m + 18), f"{char_short}  ·  {ch_title}", font=fonts["page_header"], fill=COCOA_DARK)
    badge_txt = (
        f"왼쪽 짝수 페이지 ({page_num:02d}p)  ·  자유 채색용 선화 도안"
        if lang == "ko"
        else f"Left Even Page ({page_num:02d}p)  ·  Line-Art Coloring Page"
    )
    bbox = draw.textbbox((0, 0), badge_txt, font=fonts["page_badge"])
    bw = bbox[2] - bbox[0]
    draw.text((PAGE_W - m - bw, m + 28), badge_txt, font=fonts["page_badge"], fill=COCOA_MID)

    draw.line([m, m + 98, PAGE_W - m, m + 98], fill=LINE_BORDER, width=3)

    box_x = m
    box_y = m + 135
    box_w = PAGE_W - m * 2
    box_h = PAGE_H - m * 2 - 240
    paste_aspect_fit(page, ch["line"], box_x, box_y, box_w, box_h, border=True)

    draw_page_number(draw, page_num, fonts)
    return page


def make_odd_reference_diary_page(spec, ch, page_num, fonts, lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM_BG)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN

    ch_title = ch["title_ko"] if lang == "ko" else ch["title_en"]
    hdr_suffix = "채색 참고 원화 · 이야기 · 다이어리" if lang == "ko" else "Reference Art · Story · Diary Note"
    draw.text((m, m + 18), f"{ch_title}  ({hdr_suffix})", font=fonts["page_header"], fill=COCOA_DARK)
    draw.line([m, m + 98, PAGE_W - m, m + 98], fill=LINE_BORDER, width=3)

    ref_h = 980
    ref_w = PAGE_W - m * 2
    paste_aspect_fit(page, ch["color"], m, m + 125, ref_w, ref_h, border=True)

    story_box_y = m + 125 + ref_h + 25
    story_box_h = 270
    draw.rounded_rectangle(
        [m, story_box_y, PAGE_W - m, story_box_y + story_box_h],
        radius=24,
        fill=WHITE_PAPER,
        outline=LINE_BORDER,
        width=3,
    )
    stories = ch["story_ko"] if lang == "ko" else ch["story_en"]
    w_chars = 46 if lang == "ko" else 68
    draw_wrapped_centered_lines(
        draw, story_box_y + 34, stories, fonts["story_text"], COCOA_DARK, width_chars=w_chars, line_gap=52
    )

    diary_y = story_box_y + story_box_h + 25
    diary_h = PAGE_H - m - 90 - diary_y
    draw.rounded_rectangle(
        [m, diary_y, PAGE_W - m, diary_y + diary_h],
        radius=28,
        fill=WHITE_PAPER,
        outline=LINE_BORDER,
        width=4,
    )

    bar_y = diary_y + 38
    date_txt = "날짜 :  202__년   ___월   ___일" if lang == "ko" else "DATE :   ____ / __ / __"
    mood_txt = (
        "오늘의 기분 :   ○ 평온   ○ 기쁨   ○ 설렘   ○ 휴식   ○ 행복"
        if lang == "ko"
        else "MOOD :   ○ Calm   ○ Joy   ○ Excited   ○ Rest   ○ Happy"
    )
    draw.text((m + 50, bar_y), date_txt, font=fonts["diary_label"], fill=COCOA_DARK)
    mbbox = draw.textbbox((0, 0), mood_txt, font=fonts["diary_mood"])
    mw = mbbox[2] - mbbox[0]
    draw.text((PAGE_W - m - mw - 50, bar_y + 4), mood_txt, font=fonts["diary_mood"], fill=COCOA_MID)

    draw.line([m + 45, bar_y + 68, PAGE_W - m - 45, bar_y + 68], fill=LINE_BORDER, width=3)

    hint_txt = (
        "(종이 출력 또는 태블릿·스마트폰 앱으로 색칠하고, 오늘의 마음과 이야기를 자유롭게 기록해 보세요!)"
        if lang == "ko"
        else "(Color on paper or in a tablet/phone app, and freely record your daily thoughts here!)"
    )
    draw.text((m + 55, bar_y + 92), hint_txt, font=fonts["diary_hint"], fill=COCOA_LIGHT)

    first_line_y = bar_y + 195
    line_spacing = 128
    for i in range(7):
        ly = first_line_y + i * line_spacing
        if ly < diary_y + diary_h - 40:
            draw.line([m + 55, ly, PAGE_W - m - 55, ly], fill=RULED_LINE, width=3)

    draw_page_number(draw, page_num, fonts)
    return page


def make_odd_storybook_page(spec, ch, page_num, fonts, lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM_BG)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN

    ch_title = ch["title_ko"] if lang == "ko" else ch["title_en"]
    char_short = spec["char_short_ko"] if lang == "ko" else spec["char_short_en"]
    hdr_suffix = "채색 참고 원화 & 이야기" if lang == "ko" else "Reference Artwork & Story"

    draw.text((m, m + 18), f"{char_short}  ·  {ch_title} ({hdr_suffix})", font=fonts["page_header"], fill=COCOA_DARK)
    draw.line([m, m + 98, PAGE_W - m, m + 98], fill=LINE_BORDER, width=3)

    ref_h = 1700
    ref_w = PAGE_W - m * 2
    paste_aspect_fit(page, ch["color"], m, m + 135, ref_w, ref_h, border=True)

    story_box_y = m + 135 + ref_h + 45
    story_box_h = PAGE_H - m - 105 - story_box_y
    draw.rounded_rectangle(
        [m, story_box_y, PAGE_W - m, story_box_y + story_box_h],
        radius=28,
        fill=WHITE_PAPER,
        outline=LINE_BORDER,
        width=4,
    )

    stories = ch["story_ko"] if lang == "ko" else ch["story_en"]
    w_chars = 42 if lang == "ko" else 64
    draw_wrapped_centered_lines(
        draw, story_box_y + 75, stories, fonts["story_body"], COCOA_DARK, width_chars=w_chars, line_gap=66
    )

    draw_page_number(draw, page_num, fonts)
    return page


def make_page_16_back_cover(spec, fonts, mode="diary", lang="ko"):
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM_BG)
    draw = ImageDraw.Draw(page)
    m = SAFE_MARGIN

    draw.rounded_rectangle(
        [m + 30, m + 30, PAGE_W - m - 30, PAGE_H - m - 30],
        radius=28,
        fill=WHITE_PAPER,
        outline=LINE_BORDER,
        width=4,
    )

    title_txt = spec["title_full_ko"] if lang == "ko" else spec["title_full_en"]
    spec_hdr = (
        f"{title_txt} — 전체 구성 및 그림 용품·활용 안내"
        if lang == "ko"
        else f"{title_txt} — Book Specifications & Coloring Guide"
    )
    draw_centered_text(draw, m + 130, spec_hdr, fonts["spec_title"], COCOA_DARK)
    draw.line([m + 120, m + 210, PAGE_W - m - 120, m + 210], fill=LINE_BORDER, width=3)

    if lang == "ko":
        info_lines = [
            "• 판형 사이즈: 190mm × 260mm (일반 공책·노트 크기로 색칠하기 넉넉한 세로형 규격)",
            "• 해상도 및 여백: 300DPI 고해상도 인쇄 기준 · 사방 안전 여백 15mm 이상 확보",
            "• 총 16페이지 구성: 1p 앞표지 / 2p 속지 / 3p 목차(1~6장) / 4p~15p 본문 / 16p 전체 구성 안내",
            "• 본문(4p~15p): 왼쪽 짝수 페이지(흑백 선화 도안 6장) + 오른쪽 홀수 페이지(원화 & 이야기·다이어리)",
            "• 추천 그림 용품: 수채 색연필, 고체 물감, 마카, 도톰한 드로잉지(120g~300g) 등 취향껏 자유롭게 채색",
            "• 프린터가 없을 때: 아이패드·갤럭시탭(굿노트·삼성노트)이나 스마트폰 앱으로 불러와 바로 색칠 가능",
            "• 저작권 안내: 본 PDF는 구매자 개인 감상·채색용이며 무단 복제·재배포·상업적 재판매를 금합니다.",
        ]
        closing_msg = "오늘 당신의 색깔과 기록이 다정한 쉼표가 되길 바랍니다."
        footer_line = f"컬러봄북스 / 애니멀랜드  ·  {spec['char_name_ko']}  ·  colorbombooks.com"
    else:
        info_lines = [
            "• Trim Size: 190mm × 260mm (Standard vertical notebook size with generous coloring space)",
            "• Print Quality & Margins: 300DPI print standard · 15mm+ safe margins on all four sides",
            "• 16-Page Layout: 1p Cover / 2p Flyleaf / 3p Contents (Ch.1–6) / 4p–15p Main Spreads / 16p Guide",
            "• Main Spreads (4p–15p): Left Even (6 B&W Line-Art) + Right Odd (Artwork, Unified Story & Diary)",
            "• Drawing Supplies: Watercolor pencils, solid watercolors, markers, or thick 120g–300g paper",
            "• No Printer Needed: Import this PDF into GoodNotes, Samsung Notes, Procreate, or ibisPaint to color",
            "• Copyright: For personal enjoyment only. Unauthorized redistribution or resale is prohibited.",
        ]
        closing_msg = "May your colors and daily notes become a gentle pause today."
        footer_line = f"ColorBom Books / Animal Land  ·  {spec['char_name_en']}  ·  colorbombooks.com"

    cur_y = m + 275
    for line in info_lines:
        draw.text((m + 110, cur_y), line, font=fonts["spec_body"], fill=COCOA_MID)
        cur_y += 92

    draw.rounded_rectangle(
        [m + 120, cur_y + 40, PAGE_W - m - 120, cur_y + 215],
        radius=22,
        fill=CREAM_BG,
        outline=LINE_BORDER,
        width=3,
    )
    draw_centered_text(draw, cur_y + 102, closing_msg, fonts["story_body"], COCOA_DARK)

    if LOGO_PATH.exists():
        with Image.open(LOGO_PATH) as raw_logo:
            lw, lh = raw_logo.size
            cropped = raw_logo.crop((int(lw * 0.14), int(lh * 0.22), int(lw * 0.88), int(lh * 0.68))).convert("RGB")
            small_logo = ImageOps.contain(cropped, (500, 240), method=Image.Resampling.LANCZOS)
            lx = (PAGE_W - small_logo.width) // 2
            ly = PAGE_H - m - 420
            page.paste(small_logo, (lx, ly))

    draw_centered_text(draw, PAGE_H - m - 150, footer_line, fonts["colophon"], COCOA_MID)
    draw_page_number(draw, 16, fonts)
    return page


def generate_pdf_for_spec(spec, fonts, mode="diary", lang="ko", save_preview_dir=None):
    pages = [
        make_page_1_cover(spec, fonts, mode=mode, lang=lang),
        make_page_2_cream_flyleaf(spec, fonts, mode=mode, lang=lang),
        make_page_3_toc(spec, fonts, mode=mode, lang=lang),
    ]
    for idx, ch in enumerate(spec["chapters"]):
        even_p = 4 + idx * 2
        odd_p = 5 + idx * 2
        pages.append(make_even_coloring_page(spec, ch, even_p, fonts, lang=lang))
        if mode == "diary":
            pages.append(make_odd_reference_diary_page(spec, ch, odd_p, fonts, lang=lang))
        else:
            pages.append(make_odd_storybook_page(spec, ch, odd_p, fonts, lang=lang))
    pages.append(make_page_16_back_cover(spec, fonts, mode=mode, lang=lang))

    assert len(pages) == 16, f"Expected 16 pages, got {len(pages)}"

    if save_preview_dir is not None:
        save_preview_dir.mkdir(parents=True, exist_ok=True)
        for p_idx in (0, 1, 3, 4, 15):
            pages[p_idx].resize((900, 1232), Image.Resampling.LANCZOS).save(
                save_preview_dir / f"check_{spec['key']}_{mode}_{lang}_p{p_idx + 1:02d}.jpg",
                quality=82,
            )

    out_filename = f"{spec['key']}-{mode}-{lang}.pdf"
    out_path = PDF_OUT_DIR / out_filename

    target_w = int(round(190 * MM_TO_INCH * OUT_DPI))
    target_h = int(round(260 * MM_TO_INCH * OUT_DPI))
    opt_pages = [
        p.resize((target_w, target_h), resample=Image.Resampling.LANCZOS)
        for p in pages
    ]
    opt_pages[0].save(
        out_path,
        "PDF",
        resolution=float(OUT_DPI),
        quality=84,
        optimize=True,
        save_all=True,
        append_images=opt_pages[1:],
    )
    print(f"[OK] {out_filename} ({out_path.stat().st_size:,} bytes)")
    return out_path


def main():
    PDF_OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts = load_fonts()
    preview_dir = Path(r"C:\Users\wnsck\.gemini\antigravity\brain\309af7a6-571e-4e40-ba03-8cb73e80be83\scratch\pdf_check")

    for spec in CHARACTER_SPECS:
        verify_character_isolation(spec)
        for mode in ("book", "diary"):
            for lang in ("ko", "en"):
                pdir = preview_dir if (spec["key"] == "bomi" and ((mode == "diary" and lang == "ko") or (mode == "book" and lang == "en"))) else None
                out_path = generate_pdf_for_spec(spec, fonts, mode=mode, lang=lang, save_preview_dir=pdir)
                if mode == "book" and lang == "ko" and BACKEND_PDF_DIR.exists():
                    dest = BACKEND_PDF_DIR / f"{spec['key']}-16p.pdf"
                    shutil.copy2(out_path, dest)
                    print(f"  -> Synced backend: {dest.name}")

    print("ALL 16 PDFs REGENERATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
