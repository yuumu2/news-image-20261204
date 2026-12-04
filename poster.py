"""Render the Friday early edition with Pillow."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


STORIES = (('Woolworths misled shoppers over discounts, Australian court finds',
  'Reuters, SYDNEY, Dec 4',
  'Oceania',
  'business/consumer',
  'REPORTED',
  'Sydney',
  -33.9,
  151.2),
 ("Tourism boss O'Sullivan to lead Brisbane 2032 Olympics organising committee",
  'Reuters, MELBOURNE, Dec 4',
  'Oceania',
  'sport',
  'REPORTED',
  'Brisbane',
  -27.5,
  153.0),
 ('Oil steadies after a drop of more than 2%, eyes on Middle East disruption',
  'Reuters, SINGAPORE, Dec 4',
  'Asia / markets',
  'economy',
  'REPORTED',
  'Singapore',
  1.35,
  103.8),
 ('KKR-backed InCred seeks $1bn valuation in India IPO',
  'Reuters, Dec 4',
  'Asia',
  'finance',
  'REPORTED',
  'Mumbai',
  19.1,
  72.9),
 ("Russia warns Japanese journalists as detained reporter's custody nears its limit",
  'The Japan News (Yomiuri), 04 Dec 2026, 02:00 JST',
  'Asia / Europe',
  'politics/media',
  'REPORTED',
  'Moscow',
  55.8,
  37.6),
 ('Houthis claim four operations against targets in Saudi Arabia',
  'Xinhua, 2026-12-04 00:19',
  'Middle East',
  'conflict',
  'CLAIM',
  'Riyadh',
  24.7,
  46.7),
 ("Shanghai's inbound arrivals pass 10 million for the year",
  'Xinhua, SHANGHAI, Dec 4',
  'Asia',
  'travel',
  'REPORTED',
  'Shanghai',
  31.2,
  121.5),
 ("UN chief alarmed as heavy rain and flooding compound Gaza's suffering",
  'Xinhua Daily World Briefing, Dec 4 (UN spokesman, Thursday)',
  'Middle East',
  'humanitarian',
  'OFFICIAL',
  'Gaza',
  31.5,
  34.5),
 ("Brisbane teenager to be freed after magistrate calls imprisonment 'pointless and cruel'",
  'ABC News, Fri 4 Dec 2026',
  'Oceania',
  'society/courts',
  'REPORTED',
  'Brisbane, nudged',
  -28.5,
  152.0),
 ('Fox and Hillier in contention at the Australian Open golf',
  'NZ Herald, Friday, December 4, 2026',
  'Oceania',
  'sport',
  'REPORTED',
  'Melbourne',
  -37.8,
  145.0),
 ('Trump denies planning to sack defence chief Hegseth',
  'The Straits Times, Dec 4, 2026',
  'North America',
  'politics',
  'REPORTED',
  'Washington DC',
  38.9,
  -77.0))

SUPPORT = (
    "The court found advertised discounts used artificially high regular prices.",
    "Tourism and sport veteran named chief executive.",
    "US crude and fuel supplies rose.",
    "The IPO is priced at 123–130 rupees a share.",
    "Imai’s detention period is set to expire Dec 12.",
    "The group claims damage and casualties at airport, energy and military sites.",
)
FIGURES = (
    ("10 million", "Shanghai inbound arrivals"),
    ("$1bn", "InCred target valuation"),
    ("14.94bn rupees", "InCred IPO · $160.66m"),
    ("4", "Houthi-claimed operations"),
    (">2%", "Oil drop before steadying"),
)
TIMELINE = (
    ("3 DEC 16:19", "06  Houthis claim four operations"),
    ("3 DEC 17:00", "03  Oil steadies after a >2% drop"),
    ("3 DEC 17:00", "05  Russia warns Japanese journalists"),
    ("3 DEC 20:37", "09  ABC posts Brisbane teenager report"),
    ("FRI AM LOCAL", "01 / 02  Sydney / Melbourne Reuters reports"),
)
EXCLUDED = (
    ("THU 3 DEC (US)", "Jensen Huang’s US Senate hearing"),
    ("THU 3 DEC", "India’s delimitation bills passed"),
    ("TUE 2 – WED 3 DEC", "Sheikh Hasina’s delayed Bangladesh return"),
    ("WED 2 – THU 3 DEC", "Kyiv opera house & shopping-centre strikes"),
    ("THU 3 DEC", "Europa Clipper’s Earth flyby"),
    ("THU 3 DEC", "Nepal declares 3,915 missing flood victims dead"),
    ("THU 3 DEC (SYDNEY)", "5.3-magnitude Queensland earthquake"),
)
ALSO = (
    "ASIA · Xiamen symposium experts call the One-China principle an “overwhelming consensus” (Xinhua)",
    "ASIA · Ancient stories find new life where the Silk Road met the Yellow River (Xinhua)",
    "MIDDLE EAST · Four children killed in Houthi drone attack on a displaced family’s tent in Yemen (Reuters)",
)

# Simplified coastline outlines in longitude/latitude for the dot matrix.
COASTS = (
    [(-168,65),(-155,72),(-125,73),(-95,78),(-62,70),(-55,52),(-80,25),
     (-90,18),(-83,9),(-100,20),(-119,32),(-128,51),(-151,60),(-168,55)],
    [(-81,10),(-68,12),(-49,1),(-35,-6),(-45,-23),(-56,-36),(-68,-55),
     (-75,-44),(-72,-19),(-82,-5)],
    [(-54,82),(-24,80),(-23,68),(-44,59),(-58,70)],
    [(-10,36),(-10,55),(4,59),(14,71),(32,70),(45,67),(59,72),(85,76),
     (117,74),(140,72),(178,66),(161,57),(145,50),(135,38),(121,23),
     (114,20),(105,7),(101,2),(96,17),(87,22),(80,8),(73,17),(65,24),
     (57,26),(51,13),(42,13),(35,29),(26,39),(13,43),(0,36)],
    [(-17,14),(-15,29),(-5,36),(22,33),(34,31),(43,12),(50,11),(40,-13),
     (34,-24),(20,-35),(10,-29),(7,-11),(1,5),(-9,5)],
    [(112,-23),(120,-17),(132,-12),(141,-17),(145,-11),(153,-26),(150,-38),
     (139,-40),(129,-32),(115,-35)],
    [(96,5),(109,1),(117,4),(132,-3),(145,-5),(151,-9),(129,-8),(107,-8)],
    [(137,35),(142,44),(146,43),(142,35),(132,31)],
    [(166,-46),(177,-37),(179,-39),(172,-46)],
    [(47,-13),(51,-16),(47,-26),(44,-25)],
)

INK = "#192c2b"
PAPER = "#f6f0df"
WHITE = "#fffcf4"
TEAL = "#075753"
LIME = "#deeb85"
RED = "#a0382a"
MUTED = "#45625c"
CHIPS = {"REPORTED": "#dbeae1", "OFFICIAL": LIME, "CLAIM": "#ffdac5"}
FONT_ROOT = Path("/usr/share/fonts/truetype/noto")


@lru_cache(maxsize=None)
def font(size, style="Bold"):
    return ImageFont.truetype(str(FONT_ROOT / f"NotoSansDisplay-Condensed{style}.ttf"), size)


def label(draw, xy, value, size, color=INK, style="Bold", width=None):
    face = font(size, style)
    while width is not None and face.getlength(value) > width:
        size -= 1
        face = font(size, style)
    draw.text(xy, value, font=face, fill=color, anchor="lt")


def paragraph(draw, xy, value, width, size, cap, color=INK, style="Bold"):
    while True:
        lines = []
        line = ""
        for word in value.split():
            phrase = f"{line} {word}" if line else word
            if line and font(size, style).getlength(phrase) > width:
                lines.append(line)
                line = word
            else:
                line = phrase
        lines.append(line)
        if len(lines) <= cap:
            break
        size -= 1
    x, y = xy
    for line in lines:
        label(draw, (x, y), line, size, color, style)
        y += size + 1
    return y


def badge(draw, x, y, number, radius=12):
    draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=TEAL, outline=WHITE)
    draw.text((x, y), str(number), font=font(radius + 2), fill=WHITE, anchor="mm")


def icon(draw, x, y, number):
    def line(points):
        draw.line([(x+a, y+b) for a, b in points], fill=TEAL, width=2, joint="curve")

    if number == 1:
        line([(0,4),(5,4),(8,16),(24,16),(27,7),(6,7)])
        for offset in (9, 21):
            draw.ellipse((x+offset,y+19,x+offset+3,y+22), fill=TEAL)
    elif number == 2:
        line([(7,2),(21,2),(19,11),(14,16),(9,11),(7,2),(2,4),(5,11),(9,11)])
        line([(21,2),(26,4),(23,11),(19,11)])
        line([(14,16),(14,22),(7,22),(21,22)])
    elif number == 3:
        line([(14,1),(23,14),(22,19),(18,23),(10,23),(6,19),(5,14),(14,1)])
    elif number == 4:
        line([(2,22),(2,2)])
        line([(2,22),(26,22)])
        line([(5,17),(12,13),(16,15),(25,5),(19,5)])
        line([(25,5),(25,11)])
    elif number == 5:
        line([(2,2),(25,2),(25,19),(2,19),(2,2)])
        line([(6,7),(20,7)])
        line([(6,12),(19,12)])
    else:
        line([(14,2),(27,22),(1,22),(14,2)])
        line([(14,9),(14,15)])
        line([(14,18),(14,19)])


def source_line(draw, x, y, width, source, tag):
    chip_width = int(font(12).getlength(tag)) + 12
    edge = x + width - chip_width
    draw.rounded_rectangle((edge, y-3, x+width, y+13), radius=4, fill=CHIPS[tag])
    label(draw, (edge+6, y), tag, 12)
    label(draw, (x, y), source, 13, MUTED, "Medium", edge-x-5)


def story_card(draw, number, x, y, width, height, lead):
    headline, source, region, field, tag, *_ = STORIES[number-1]
    draw.rectangle((x,y,x+width,y+height), fill=WHITE)
    draw.rectangle((x,y,x+width,y+2), fill=TEAL if tag != "CLAIM" else RED)
    badge(draw, x+19, y+20, number)
    label(draw, (x+37,y+14), f"{region.upper()} · {field.upper()}", 13, MUTED,
          width=width-(80 if lead else 43))
    if lead:
        icon(draw, x+width-38, y+8, number)
    end = paragraph(draw, (x+10,y+34), headline, width-20, 21 if lead else 19, 3 if lead else 4)
    if lead:
        paragraph(draw, (x+10,end+2), SUPPORT[number-1], width-20, 14, 2, MUTED, "Medium")
        source_line(draw, x+10, y+height-17, width-20, source, tag)
    else:
        paragraph(draw, (x+10,y+height-37), source, width-20, 12, 2, MUTED, "Medium")
        source_line(draw, x+10, y+height-12, width-20, "", tag)


def world_map(draw):
    def project(lon, lat):
        return 34 + (lon+180)*1.19, 701 + (84-lat)*0.73

    land = Image.new("1", (1024,1024))
    mask = ImageDraw.Draw(land)
    for coast in COASTS:
        mask.polygon([project(lon,lat) for lon,lat in coast], fill=1)
    for y in range(701, 809, 4):
        for x in range(34, 465, 4):
            if land.getpixel((x,y)):
                draw.ellipse((x,y,x+1,y+1), fill="#68948a")
    offsets = ((29,8),(24,-20),(14,15),(-9,13),(2,-13),(21,1),
               (11,-12),(-18,-5),(42,-6),(-12,6),(-12,8))
    pins = []
    for story, (dx,dy) in zip(STORIES, offsets):
        lat, lon = story[-2:]
        x,y = project(lon,lat)
        pins.append((x,y,x+dx,y+dy))
    for x,y,bx,by in pins:
        draw.line((x,y,bx,by), fill=RED)
        draw.ellipse((x-2,y-2,x+2,y+2), fill=RED)
    for number, (_,_,bx,by) in enumerate(pins, 1):
        badge(draw, bx, by, number, 8)


def render(path):
    canvas = Image.new("RGB", (1024,1024), PAPER)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0,0,1023,151), fill=INK)
    label(draw,(24,13),"WORLD NEWS",19,LIME)
    label(draw,(876,13),"EARLY EDITION",19,LIME)
    label(draw,(22,32),"Friday 4 December 2026",94,WHITE,width=980)
    label(draw,(25,126),"11 STORIES  /  6 REGIONS  /  7 FIELDS",18,LIME)
    label(draw,(25,158),"Friday so far: Australian court rulings, Asian markets and Middle East reports shape the early edition.",
          22,width=974)
    for index,(value,caption) in enumerate(FIGURES):
        x = 24 + index*196
        draw.rectangle((x,185,x+190,233),fill=LIME)
        label(draw,(x+8,188),value,30,width=174)
        label(draw,(x+8,216),caption,14,width=174)
    for index in range(6):
        row, column = divmod(index,3)
        story_card(draw,index+1,24+column*328,241+row*140,320,135,True)
    for index in range(5):
        story_card(draw,index+7,24+index*196,521,190,149,False)

    draw.rectangle((24,676,1000,815),fill="#e6eee4")
    label(draw,(35,683),"WHERE IT HAPPENED",19,TEAL)
    label(draw,(491,683),"TIMELINE / UTC",19,TEAL)
    label(draw,(648,685),"Friday local reports can fall on Thursday UTC.",15,MUTED)
    world_map(draw)
    for index,(stamp,event) in enumerate(TIMELINE):
        y = 704 + index*17
        label(draw,(491,y),stamp,15,TEAL)
        label(draw,(594,y),event,16)
    label(draw,(491,796),"OFFICIAL · primary source   /   REPORTED · newsroom   /   CLAIM · unverified",
          15,TEAL,width=497)

    draw.rectangle((24,821,1000,933),fill=INK)
    label(draw,(36,831),"DATE CHECK",22,LIME)
    label(draw,(176,835),"Seen in Friday roundups and excluded from this edition",16,WHITE)
    for index,(date,event) in enumerate(EXCLUDED):
        row,column = divmod(index,4)
        x,y = 36+column*241, 854+row*38
        label(draw,(x,y),date,12,LIME)
        paragraph(draw,(x,y+13),event,230,13,2,WHITE)

    label(draw,(24,935),"ALSO ON FRIDAY",16,TEAL)
    for index,brief in enumerate(ALSO):
        paragraph(draw,(24+index*328,954),brief,316,14,3,INK,"Medium")
    draw.line((24,997,1000,997),fill=TEAL)
    label(draw,(24,1004),"ONE DAY IN 11 STORIES",13,TEAL)
    label(draw,(815,1004),"FRIDAY 4 DEC 2026  /  EARLY",13,TEAL)
    canvas.save(path, format="JPEG", quality=94, subsampling=0, optimize=True)


if __name__ == "__main__":
    render(Path.cwd() / "entry_image.jpg")
