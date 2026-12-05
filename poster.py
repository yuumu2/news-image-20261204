"""Render the Friday full-day edition with Pillow."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


STORIES = (('Hormuz fighting reaches summer-high intensity as Iran hits ships',
  'Fighting in the Strait of Hormuz reached its highest intensity since summer. Iran has struck at least 15 '
  'commercial ships in recent weeks and downed several US drones, while Tehran threatened to leave no energy '
  'infrastructure in the region untouched, the New York Times reported. US Central Command said it has '
  'turned 163 commercial vessels away from Iranian ports under an "ironclad blockade", and Treasury '
  "Secretary Scott Bessent said US economic pressure had halted Iran's oil trade. Oil prices fell on Friday "
  'as investors weighed mounting global supply against the attacks on Gulf shipping.',
  'World Watch digest for Dec 4, 2026 (NYT / US Central Command / US Treasury)',
  'Middle East',
  'conflict',
  'REPORTED',
  'Strait of Hormuz',
  26.6,
  56.3),
 ('US employers unexpectedly cut 6,000 jobs in November; unemployment dips to 4.0%',
  'The November jobs report, released Friday Dec 4 at 8:30 a.m. ET, showed US employers cut 6,000 jobs on '
  "net — against a forecast of 92,000 new jobs and October's gain of 144,000 — while the unemployment rate "
  'slipped to 4.0% from 4.1%, the Bureau of Labor Statistics reported.',
  'BLS Employment Situation, Nov 2026 (Dec 4, 2026); CNBC, Dec 4, 2026',
  'North America',
  'economy',
  'OFFICIAL',
  'Washington DC',
  38.9,
  -77.0),
 ('Bitcoin falls below $50,000 for the first time since August 2024',
  'Bitcoin slipped below $50,000 on December 4, a level not visited since August 2024 and about 60% under '
  'its October 2025 all-time high near $126,000. The drop followed a US government warning that AI companies '
  'had made discoveries affecting some of the encryption in use today; US spot Bitcoin ETFs saw $715.6 '
  "million of outflows, including $420.4 million from BlackRock's fund, and Friday's intraday low was "
  '$50,078.',
  'CryptoNews / CoinCourier / Pluang market reports, Dec 4, 2026',
  'global markets',
  'finance/technology',
  'REPORTED',
  'New York',
  40.7,
  -74.0),
 ('Record El Niño expected to peak in December and January',
  'The World Meteorological Organization says the record El Niño is expected to peak in December and '
  'January, with its impacts lasting into 2027.',
  'WMO via World Watch digest for Dec 4, 2026',
  'global',
  'climate',
  'OFFICIAL',
  'Pacific Ocean',
  -0.5,
  -150.0),
 ('Ebola outbreak in Congo could spread to 11 countries, models warn',
  'Models published in Nature Health warn that the Ebola outbreak in the Democratic Republic of Congo could '
  'spread to 11 countries in the region, especially fragile ones such as South Sudan, Burundi and the '
  'Central African Republic.',
  'Nature Health via World Watch digest for Dec 4, 2026',
  'Africa',
  'health',
  'REPORTED',
  'Kinshasa',
  -4.3,
  15.3),
 ('Trump holds off new Iran strikes while Israel forms a government',
  "Attention turned to whether President Trump's call to hold off on new Iran strikes until a new Israeli "
  'government is formed will hold, as Israeli officials reportedly press Washington to renew major '
  'operations and Gadi Eisenkot has until Sunday to present a coalition.',
  'World Watch digest for Dec 4, 2026',
  'Middle East / North America',
  'politics',
  'REPORTED',
  'Jerusalem',
  31.8,
  35.2),
 ('Woolworths misled shoppers over discounts, Australian court finds',
  'Australian supermarket chain Woolworths misled consumers after it advertised discounts that were based on '
  'artificially high regular prices, a court found, Reuters reported from Sydney on Friday.',
  'Reuters, SYDNEY, Dec 4',
  'Oceania',
  'business/consumer',
  'REPORTED',
  'Sydney',
  -33.9,
  151.2),
 ("Tourism boss O'Sullivan to lead Brisbane 2032 Olympics organising committee",
  "Veteran tourism and sports executive John O'Sullivan has been appointed chief executive of the 2032 "
  'Brisbane Olympics organising committee, Reuters reported from Melbourne on Friday.',
  'Reuters, MELBOURNE, Dec 4',
  'Oceania',
  'sport',
  'REPORTED',
  'Brisbane',
  -27.5,
  153.0),
 ('KKR-backed InCred seeks $1bn valuation in India IPO',
  'KKR-backed Indian firm InCred Holdings set a price band of 123–130 rupees for its 14.94 billion rupee '
  '($160.66 million) IPO, seeking a valuation of about $1 billion, Reuters reported on Dec 4.',
  'Reuters, Dec 4',
  'Asia',
  'finance',
  'REPORTED',
  'Mumbai',
  19.1,
  72.9),
 ("Russia warns Japanese journalists as detained reporter's custody nears its limit",
  'Russia warned Japanese journalists against overstepping their status, accusing detained journalist Imai '
  'of violating his reporting permit, The Japan News reported at 02:00 JST on Friday Dec 4. Ambassador Akira '
  "Muto met Deputy Foreign Minister Andrey Rudenko on Wednesday; Imai's detention period is set to expire on "
  'Dec 12.',
  'The Japan News (Yomiuri), 04 Dec 2026, 02:00 JST',
  'Asia / Europe',
  'politics/media',
  'REPORTED',
  'Moscow',
  55.8,
  37.6),
 ('Houthis claim four operations against targets in Saudi Arabia',
  "Yemen's Houthis said they had carried out four military operations targeting an international airport, "
  'energy infrastructure and military facilities in Saudi Arabia, claiming damage and casualties, Xinhua '
  'reported at 00:19 on Dec 4 (Sanaa dateline Dec 3).',
  'Xinhua, 2026-12-04 00:19',
  'Middle East',
  'conflict',
  'CLAIM',
  'Riyadh',
  24.7,
  46.7),
 ("Shanghai's inbound arrivals pass 10 million for the year",
  'Sustained "China Travel" fever has lifted Shanghai past 10 million annual inbound arrivals, Xinhua '
  'reported on Dec 4.',
  'Xinhua, SHANGHAI, Dec 4',
  'Asia',
  'travel',
  'REPORTED',
  'Shanghai',
  31.2,
  121.5),
 ("UN chief alarmed as heavy rain and flooding compound Gaza's suffering",
  'UN Secretary-General Antonio Guterres is alarmed by the devastating impact of heavy rains, strong winds '
  'and flooding in Gaza, which compound the suffering of Palestinians, his spokesman said — carried in '
  "Xinhua's Daily World Briefing for Dec 4.",
  'Xinhua Daily World Briefing, Dec 4 (UN spokesman)',
  'Middle East',
  'humanitarian',
  'OFFICIAL',
  'Gaza',
  31.5,
  34.5),
 ("Brisbane teenager to be freed after magistrate calls imprisonment 'pointless and cruel'",
  'A magistrate described the imprisonment of an intellectually disabled teenager in Brisbane as "pointless '
  'and cruel"; the teenager, in the state\'s care, will be released from prison, ABC News reported on Friday '
  'Dec 4 (posted 06:37 local).',
  'ABC News, Fri 4 Dec 2026',
  'Oceania',
  'society/courts',
  'REPORTED',
  'Brisbane, nudged',
  -28.5,
  152.0),
 ('Trump denies planning to sack defence chief Hegseth',
  'US President Donald Trump dismissed a report that he is set to fire his under-fire Defence Secretary Pete '
  'Hegseth, saying he remains "very happy" with him, The Straits Times reported in its Dec 4 roundup.',
  'The Straits Times, Dec 4, 2026',
  'North America',
  'politics',
  'REPORTED',
  'Washington DC',
  38.9,
  -77.0))

SUPPORT = (
    "Iran has struck at least 15 commercial ships.",
    "Payrolls fell against a forecast of 92,000 new jobs.",
    "US spot Bitcoin ETFs saw $715.6 million of outflows.",
    "The WMO expects impacts to last into 2027.",
    "Models flag South Sudan, Burundi and the CAR.",
    "Israeli officials reportedly press US to resume strikes.",
)
FIGURES = (
    ("163", "Vessels turned away by US"),
    ("15+", "Commercial ships struck by Iran"),
    ("-6,000", "US November payroll change"),
    ("4.0%", "US unemployment"),
    ("$50,078", "Quoted Bitcoin intraday low*"),
    ("$715.6m", "US spot Bitcoin ETF outflows"),
    ("11", "Countries at risk of Ebola spread"),
    ("10 million", "Shanghai inbound arrivals"),
    ("$1bn", "InCred IPO target valuation"),
)
TIMELINE = (
    ("00:19 BEIJING", "11  Houthis claim four operations"),
    ("02:00 JST TOKYO", "10  Russia warns Japanese journalists"),
    ("MORNING SYDNEY / MELBOURNE", "07 / 08  Woolworths ruling and Brisbane 2032 hire"),
    ("06:37 BRISBANE", "14  Teenager to be freed from prison"),
    ("DAY GENEVA", "04  WMO forecasts record El Niño peak"),
    ("08:30 ET WASHINGTON", "02  US payrolls -6,000, jobless rate 4.0%"),
    ("DAY NEW YORK", "03  Bitcoin reported below $50,000*"),
    ("DAY WASHINGTON / JERUSALEM", "06  Trump holds off on new Iran strikes"),
)
EXCLUDED = (
    ("THU 3 DEC (US)", "Nvidia CEO Jensen Huang’s US Senate hearing"),
    ("THU 3 DEC", "India’s delimitation bills passed"),
    ("TUE 2 – WED 3 DEC", "Sheikh Hasina’s delayed Bangladesh return"),
    ("WED 2 – THU 3 DEC", "Kyiv opera house and shopping-centre strikes"),
    ("THU 3 DEC", "Europa Clipper’s Earth flyby"),
    ("THU 3 DEC", "Nepal declares 3,915 missing flood victims dead"),
    ("THU 3 DEC (SYDNEY)", "5.3-magnitude Queensland earthquake"),
    ("THU 3 DEC (US)", "Bitcoin’s first leg down to $50,793"),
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
        line([(1,14),(27,14),(21,22),(7,22),(1,14)])
        line([(7,14),(7,8),(18,8),(18,14)])
        line([(13,8),(13,3),(22,3)])
    elif number == 2:
        line([(2,2),(2,22),(27,22)])
        line([(6,6),(12,11),(18,10),(25,18),(25,12)])
    elif number == 3:
        label(draw, (x+6,y), "₿", 25, TEAL)
    elif number == 4:
        line([(0,9),(6,5),(13,9),(20,5),(27,9)])
        line([(0,18),(6,14),(13,18),(20,14),(27,18)])
    elif number == 5:
        line([(9,2),(18,2),(18,8),(25,8),(25,16),(18,16),(18,22),
              (9,22),(9,16),(2,16),(2,8),(9,8),(9,2)])
    else:
        line([(8,3),(8,21)])
        line([(19,3),(19,21)])


def reliability_chip(draw, right, y, tag):
    width = int(font(12).getlength(tag)) + 12
    left = right - width
    draw.rounded_rectangle((left, y-3, right, y+12), radius=4, fill=CHIPS[tag])
    label(draw, (left+6, y), tag, 12)
    return left


def story_card(draw, number, x, y, width, height, lead):
    headline, _, source, region, field, tag, *_ = STORIES[number-1]
    draw.rectangle((x,y,x+width,y+height), fill=WHITE)
    draw.rectangle((x,y,x+width,y+2), fill=TEAL if tag != "CLAIM" else RED)
    badge(draw, x+17, y+15, number, 10)
    chip_left = reliability_chip(draw, x+width-9, y+10, tag)
    label(draw, (x+31,y+9), f"{region.upper()} · {field.upper()}", 13, MUTED,
          width=chip_left-x-(67 if lead else 36))
    if lead:
        icon(draw, chip_left-32, y+2, number)
    end = paragraph(draw, (x+9,y+(26 if lead else 25)), headline, width-18, 20 if lead else 18, 3 if lead else 2)
    if lead:
        paragraph(draw, (x+9,end+1), SUPPORT[number-1], width-18, 15, 1, MUTED, "Medium")
        paragraph(draw, (x+9,y+height-25), source, width-18, 13, 2, MUTED, "Medium")
    else:
        label(draw, (x+9,y+height-13), source, 13, MUTED, "Medium", width-18)


def world_map(draw):
    def project(lon, lat):
        return 34 + (lon+180)*1.19, 765 + (84-lat)*0.89

    land = Image.new("1", (1024,1024))
    mask = ImageDraw.Draw(land)
    for coast in COASTS:
        mask.polygon([project(lon,lat) for lon,lat in coast], fill=1)
    for y in range(765, 890, 4):
        for x in range(34, 465, 4):
            if land.getpixel((x,y)):
                draw.ellipse((x,y,x+1,y+1), fill="#68948a")
    offsets = (
        (25,-15), (-24,-8), (21,-13), (-13,8), (-8,15),
        (-35,-22), (28,10), (21,-21), (15,15), (-2,-14),
        (9,21), (12,-14), (-23,4), (-15,14), (9,19),
    )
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
    draw.rectangle((0,0,1023,128), fill=INK)
    label(draw,(24,10),"One Day in 15 Stories",23,LIME)
    label(draw,(840,12),"FULL-DAY EDITION",19,LIME)
    label(draw,(22,31),"Friday 4 December 2026",76,WHITE,width=980)
    label(draw,(25,106),"15 STORIES  /  7 REGIONS  /  9 FIELDS",17,LIME)
    label(draw,(25,133),"Fighting intensified in Hormuz, US payrolls fell and the WMO forecast a record El Niño peak.",
          21,width=974)
    for index,(value,caption) in enumerate(FIGURES):
        x = 24 + index*109
        draw.rectangle((x,157,x+104,216),fill=LIME)
        label(draw,(x+5,159),value,24,width=94)
        paragraph(draw,(x+5,184),caption,94,13,3)
    for index in range(6):
        row, column = divmod(index,3)
        story_card(draw,index+1,24+column*328,222+row*137,320,132,True)
    brief_widths = ((320, 320, 320), (390, 285, 285), (310, 384, 266))
    for row, widths in enumerate(brief_widths):
        x = 24
        for column, width in enumerate(widths):
            story_card(draw,7+row*3+column,x,496+row*80,width,75,False)
            x += width+8

    draw.rectangle((24,736,1000,904),fill="#e6eee4")
    label(draw,(35,743),"WHERE IT HAPPENED",19,TEAL)
    label(draw,(477,743),"TIMELINE / LOCAL DATELINES",19,TEAL)
    world_map(draw)
    for index,(stamp,event) in enumerate(TIMELINE):
        y = 766 + index*15
        label(draw,(477,y),stamp,13,TEAL)
        label(draw,(675,y),event,14,width=316)
    label(draw,(35,888),"OFFICIAL · primary source   /   REPORTED · newsroom   /   CLAIM · unverified",
          13,TEAL,width=432)
    label(draw,(477,888),"*The pool’s quoted low of $50,078 is above the $50,000 threshold.",14,TEAL)

    draw.rectangle((24,907,1000,1006),fill=INK)
    label(draw,(36,910),"DATE CHECK",19,LIME)
    label(draw,(167,913),"Earlier events seen in Friday’s roundups",15,WHITE)
    for index,(date,event) in enumerate(EXCLUDED):
        row,column = divmod(index,4)
        x,y = 36+column*241, 929+row*37
        label(draw,(x,y),date,12,LIME)
        paragraph(draw,(x,y+12),event,230,13,2,WHITE)

    label(draw,(24,1009),"ONE DAY IN 15 STORIES",13,TEAL)
    label(draw,(781,1009),"FRIDAY 4 DEC 2026  /  FULL DAY",13,TEAL)
    canvas.save(path, format="JPEG", quality=94, subsampling=0, optimize=True)


if __name__ == "__main__":
    render(Path.cwd() / "entry_image.jpg")
