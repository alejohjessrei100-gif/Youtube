"""Builds plan.json for "What If the Asteroid Missed?" (MIX look: real cutouts + googly eyes + paper cards).
Times come from words.json via T(phrase), which searches forward, so calls stay in narration order."""
import json, sys
sys.path.insert(0, '.')
from wt import T, W

DUR = 252.19
Y, G, B, O, R = [255, 205, 60], [150, 225, 130], [130, 210, 255], [255, 150, 90], [235, 70, 70]
INK, WH = [22, 22, 28], [255, 255, 255]
BGS, PAGES, ITEMS, TRACKS, SFX, SHAKES = [], [], [], [], [], []
DARK = [[0, 0.0]]

def bg(t0, key, style='push', xf=0, **kw): BGS.append(dict(t0=round(t0, 2), key=key, style=style, xf=xf, **kw))
def page(t0, t1, mode, **kw):
    d = dict(t0=round(t0, 2), t1=round(t1, 2), mode=mode); d.setdefault('fade', 0.2); d.update(kw); PAGES.append(d)
def it(k, t0, t1, x, y, **kw):
    d = dict(k=k, t0=round(t0, 2), t1=round(t1, 2), x=x, y=y); d.update(kw); ITEMS.append(d); return d
def L(text, t0, t1, x, y, col=Y, size=54, icon=None, **kw):
    if any(abs(o['t0'] - round(t0, 2)) < 0.45 for o in ITEMS[-3:]): kw.setdefault('nopop', True)
    d = it('label', t0, t1, x, y, text=text, bg=col, fg=WH if col == R else INK, size=size, rot=kw.pop('rot', 0), **kw)
    if icon: d['icon'] = icon
    return d
def BIG(text, t0, t1, x, y, fill=Y, size=110, stamp=False, **kw): return it('big', t0, t1, x, y, text=text, fill=fill, size=size, stamp=stamp, **kw)
def CNT(t0, t1, x, y, to, frm=0, suffix='', fill=Y, size=120, dur=0.9, **kw):
    return it('counter', t0, t1, x, y, **{'from': frm, 'to': to, 'dur': dur, 'suffix': suffix, 'fill': fill, 'size': size}, **kw)
def tr(c, t0, t1, keys, **kw):
    d = dict(c=c, t0=round(t0, 2), t1=round(t1, 2), keys=[[round(k[0], 2)] + list(k[1:]) for k in keys]); d.setdefault('fade_in', 0.2); d.setdefault('fade_out', 0.2)
    d.update(kw); TRACKS.append(d); return d
def sfx(t, f, gain=0.8, **kw): SFX.append(dict(kind='file', file=f, t=round(t, 2), gain=gain, **kw))
def shake(t, amp=14, dur=0.35): SHAKES.append([round(t, 2), amp, dur])

# keyed cutout sizes -> height/width so creatures stand on a ground line
SZ = {'asteroid': (722, 647), 'big_bird': (921, 774), 'crocodile': (916, 233), 'duckbill': (935, 433), 'duckbill_farm': (945, 549),
      'duckbill_herd': (952, 244), 'early_humans': (903, 878), 'mammal': (782, 580), 'mammal_burrow': (954, 760), 'primate_branch': (656, 866),
      'raptor_descendant': (929, 538), 'sauropod': (957, 773), 'sauropod_dwarf': (909, 456), 'sauropod_water': (956, 828), 'trex_feathered': (942, 495),
      'trex_feathered_snow': (896, 512), 'trex_juvenile': (900, 383), 'trex_panting': (914, 855), 'trex_roar': (910, 810), 'trex_side': (934, 442),
      'triceratops': (979, 466), 'triceratops_mud': (947, 575)}
def gy(c, w, ground=960):
    a, b = SZ[c[:-2] if c.endswith('_f') else c]; return round(ground - w * b / a / 2)
WALK, RUN = [5, 1.4, 1.2], [9, 2.6, 2.0]

# Timeline Record
ROWS = [['66M BC', 'ASTEROID MISSES', 'STILL BOSS'], ['56M BC', 'GLOBAL FEVER', 'UNBOTHERED'], ['34M BC', 'BIG FREEZE', 'GIANTS SHRINK'],
        ['20M BC', 'GRASS TAKES OVER', 'DUCK-BILLS WIN'], ['2026', 'HUMANS', 'FARM DUCK-BILLS']]
def record(t0, t1, n, x=1330, y=600, reveal=0.3):
    it('table', t0, t1, x, y, title='TIMELINE RECORD', cols=['YEAR', 'EVENT', 'DINOSAURS'], rows=ROWS[:n], empty=5 - n, hl=n - 1,
       reveal=reveal, w=820, row_h=62)
def verdict(t0, t1, n, word, color=R):
    page(t0, t1, 'wood')
    it('stamp', t0 + 0.15, t1, 470, 560, text=word, size=82, stamp=True, srot=-6, color=color, sfx='stamp')
    record(t0 + 0.1, t1, n)
def jump(t0, t1, text, icon=None, sub=None):
    page(t0, t1, 'sunburst')
    BIG(text, t0 + 0.1, t1, 960, 470 if sub else 540, fill=WH, size=130, stamp=True)
    if sub: L(sub, t0 + 0.4, t1, 960, 680, col=Y, size=60)
    if icon: it('icon', t0 + 0.2, t1, 960, 230, name=icon, size=130)
    sfx(t0 + 0.05, 'ding_service', 0.8)

# ===================================================== COLD OPEN: open loops
t_cow = T("it isnt a cow"); t_den = T('at denvers'); t_six = T('six meters'); t_ppl = T('isnt for people'); t_rex = T('and t rex')
t_way = T('just not'); t_all = T('all of it'); t_light = T('a light rises'); t_10 = T('10 kilometers'); t_ev = T('bigger than mount')
t_hist = T('in our history'); t_ends = T('and ends'); t_this = T('in this one'); t_same = T('same earth'); t_one = T('one change')
t_lock = T('before we start'); t_farm = T('whats on the farm'); t_morn = T('the morning after')
bg(0, 'farm_dawn', 'push', z0=1.02, z1=1.14)
it('icon', 0.4, t_den - 0.05, 1180, 520, name='qmark', size=170)
L('EVERY FARM IN AMERICA', 0.2, t_den - 0.05, 620, 260, col=Y, size=54)
it('stamp', t_cow + 0.2, t_den - 0.05, 620, 430, text='NOT A COW', size=80, stamp=True, srot=-6, color=R, sfx='stamp')
bg(t_den - 0.05, 'denver_fence', 'push')
L('DENVER AIRPORT', t_den + 0.1, t_ppl - 0.05, 520, 230, col=B, size=54)
CNT(t_six, t_rex - 0.05, 1350, 420, 6, suffix=' M FENCE', size=110, dur=0.7)
it('stamp', t_ppl + 0.1, t_rex - 0.05, 1350, 640, text='NOT FOR PEOPLE', size=70, stamp=True, srot=5, color=R, sfx='stamp')
bg(t_rex - 0.05, 'fog_forest', 'push', z0=1.05, z1=1.15)
tr('trex_feathered_f', t_rex - 0.05, t_all - 0.05, [[t_rex - 0.05, 1150, gy('trex_feathered', 700, 900), 700], [t_all, 1050, gy('trex_feathered', 760, 900), 760]], wob=WALK)
DARK += [[round(t_rex - 0.05, 2), 0.0], [round(t_rex + 0.2, 2), 0.35], [round(t_all - 0.2, 2), 0.35], [round(t_all, 2), 0.0]]
L('T. REX: STILL ALIVE', t_rex + 0.2, t_all - 0.05, 560, 250, col=G, size=54)
L('...NOT HOW YOU PICTURE IT', t_way, t_all - 0.05, 560, 380, col=Y, size=44)
sfx(t_rex, 'ominous', 0.6, dur=2.5)
page(t_all - 0.05, t_light - 0.05, 'space')
BIG('ONE NIGHT', t_all + 0.15, t_light - 0.05, 960, 470, fill=WH, size=150, stamp=True)
L('66,000,000 YEARS AGO', t_all + 0.6, t_light - 0.05, 960, 660, col=Y, size=60)
bg(t_light - 0.05, 'cretaceous_night', 'push', z0=1.0, z1=1.1)
tr('asteroid', t_light - 0.05, t_hist - 0.05, [[t_light - 0.05, 1750, 160, 120], [t_hist, 1150, 330, 330]])
bg(t_10 - 0.05, 'cretaceous_night', 'punch')
BIG('10 KM OF ROCK', t_10, t_hist - 0.05, 560, 300, fill=O, size=100, stamp=True)
L('BIGGER THAN MOUNT EVEREST', t_ev, t_hist - 0.05, 560, 470, col=Y, size=48)
sfx(t_light, 'suspense', 0.6, dur=2.5)
page(t_hist - 0.05, t_this - 0.05, 'blur', amount=18, dim=0.3)
it('regionmap', t_hist, t_this - 0.05, 760, 560, bbox=[12, 32, -105, -78], place='OUR HISTORY · CHICXULUB', w=820,
   pins=[{'lat': 21.3, 'lon': -89.5, 'label': 'IMPACT', 't': 0.4}])
it('stamp', t_ends + 0.2, t_this - 0.05, 1590, 830, text='DINOSAURS:\nGONE', size=54, stamp=True, srot=-6, color=R, sfx='stamp')
bg(t_this - 0.05, 'cretaceous_night', 'still')
tr('asteroid', t_this - 0.05, t_same - 0.05, [[t_this - 0.05, 900, 420, 360], [t_same, 2300, -250, 120]])
tr('triceratops', t_this - 0.05, t_same - 0.05, [[t_this - 0.05, 700, gy('triceratops', 600, 1010), 600]], emote=[[t_this, t_same, 'wide']])
shake(t_this + 0.6, 10, 0.4); sfx(t_this + 0.5, 'reveal', 0.6)
L('IT MISSES', t_this + 0.5, t_same - 0.05, 1350, 300, col=G, size=70, icon='check')
bg(t_same - 0.05, 'cretaceous_night', 'punch')
BIG('SAME EARTH', t_same + 0.05, t_lock - 0.05, 960, 400, fill=WH, size=130)
BIG('ONE CHANGE', t_one, t_lock - 0.05, 960, 600, fill=Y, size=130, stamp=True)
page(t_lock - 0.05, t_morn - 0.05, 'cream')
it('bubble', t_lock + 0.2, t_morn - 0.05, 960, 520, text='MY GUESS: ______')
L("WHAT'S ON THE FARM?", t_farm, t_morn - 0.05, 960, 800, col=Y, size=64)
L('COMMENT NOW', t_lock + 0.6, t_morn - 0.05, 960, 260, col=R, size=48)

# ===================================================== CHAPTER 1: THE MISS
t_12 = T('12 meters'); t_bite = T('and a bite'); t_car = T('car door'); t_under = T('underneath it'); t_rat = T('size of a rat'); t_stuck = T('theyve been stuck')
t_india = T('in india'); t_fr = T('bigger than france'); t_sci = T('some scientists'); t_hard = T('well take'); t_lose = T('they lose'); t_plan = T('dont lose the planet')
t_small = T('a small mammal'); t_sees = T('it sees'); t_back = T('it goes back'); t_mist = T('asteroid mist'); t_boss = T('dinosaurs stay boss'); t_10m = T('10 million years later')
bg(t_morn - 0.05, 'cretaceous', 'push')
tr('trex_side', t_morn - 0.05, t_12 - 0.05, [[t_morn - 0.05, 1500, gy('trex_side', 950), 950], [t_12, 1150, gy('trex_side', 950), 950]], wob=WALK)
L('THE MORNING AFTER', t_morn + 0.1, t_12 - 0.05, 520, 230, col=Y)
L('T. REX: STILL HERE', t_morn + 0.9, t_12 - 0.05, 520, 360, col=G, icon='check')
page(t_12 - 0.05, t_bite - 0.05, 'blueprint', kind='scale', cut='rex_side', width=1300, y=520, label='12 METERS', title='T. REX')
page(t_bite - 0.05, t_under - 0.05, 'cream', title='BITE')
it('prop', t_bite, t_under - 0.05, 1350, 640, name='car', size=520)
tr('trex_side_f', t_bite - 0.05, t_under - 0.05, [[t_bite - 0.05, 520, 600, 820], [t_car - 0.1, 600, 600, 860], [t_car + 0.15, 760, 610, 880]])
shake(t_car, 18, 0.4); sfx(t_car, 'punch', 1.0); sfx(t_car + 0.05, 'impact', 0.6)
BIG('CRUSH!', t_car + 0.05, t_under - 0.05, 1350, 330, fill=R, size=130, stamp=True, rot=-6)
bg(t_under - 0.05, 'cretaceous', 'punch')
tr('mammal', t_under - 0.05, t_india - 0.05, [[t_under - 0.05, 1250, gy('mammal', 700, 980), 700], [t_india, 1220, gy('mammal', 740, 980), 740]], emote=[[t_rat, t_india, 'wide']])
L('MAMMALS', t_under + 0.4, t_india - 0.05, 520, 230, col=Y, size=70)
L('RAT-SIZED', t_rat, t_india - 0.05, 520, 380, col=O)
bg(t_stuck - 0.05, 'cretaceous', 'pull')
CNT(t_stuck + 0.2, t_india - 0.05, 520, 580, 100, suffix='M YEARS', size=100)
page(t_india - 0.05, t_sci - 0.05, 'blur', amount=18, dim=0.3)
bg(t_india - 0.05, 'lava_india', 'push')
it('regionmap', t_india, t_fr - 0.05, 960, 560, bbox=[5, 30, 64, 92], place='DECCAN TRAPS · INDIA', w=820,
   zones=[{'lat': 19, 'lon': 76, 'km': 600, 'color': [255, 90, 40]}], pins=[{'lat': 19, 'lon': 76, 'label': 'VOLCANOES', 't': 0.4}])
L('LAVA BIGGER THAN FRANCE', t_fr, t_sci - 0.05, 960, 940, col=O, size=58)
page(t_sci - 0.05, t_lose - 0.05, 'cream')
L('ALREADY STRUGGLING?', t_sci + 0.3, t_lose - 0.05, 960, 330, col=Y, size=64)
it('icon', t_sci + 0.5, t_lose - 0.05, 960, 560, name='qmark', size=150)
it('stamp', t_hard, t_lose - 0.05, 960, 800, text='WE TAKE THE HARDER CASE', size=60, stamp=True, srot=-4, color=R, sfx='stamp')
bg(t_lose - 0.05, 'cretaceous', 'still')
tr('triceratops', t_lose - 0.05, t_small - 0.05, [[t_lose - 0.05, 700, gy('triceratops', 820), 820], [t_small, 820, gy('triceratops', 820), 820]], wob=WALK)
L('LOSE SOME SPECIES', t_lose + 0.1, t_small - 0.05, 1400, 230, col=O)
L('KEEP THE PLANET', t_plan, t_small - 0.05, 1400, 370, col=G, icon='check')
bg(t_small - 0.05, 'cretaceous', 'punch')
tr('mammal_burrow', t_small - 0.05, t_mist - 0.05, [[t_small - 0.05, 960, 1180, 600], [t_small + 0.4, 960, 780, 600], [t_back, 960, 780, 600], [t_back + 0.5, 960, 1250, 600]],
   emote=[[t_sees, t_back, 'wide']])
tr('triceratops', t_sees - 0.05, t_mist - 0.05, [[t_sees - 0.05, 1560, 400, 1200]], fade_in=0.1)
L('CHECKS OUTSIDE', t_small + 0.3, t_sees - 0.05, 960, 200, col=Y)
sfx(t_back + 0.1, 'boing', 0.8)
verdict(t_mist - 0.05, t_10m - 0.05, 1, 'DINOSAURS\nSTAY BOSS', color=[40, 150, 70])

# ===================================================== CHAPTER 2: THE FEVER (rapid-fire)
t_carb = T('carbon floods'); t_five = T('five degrees'); t_dump = T('t rex probably'); t_mouth = T('mouth open'); t_tri = T('triceratops likely')
t_mud = T('finds mud'); t_sau = T('a sauropod stands'); t_six_h = T('six hours'); t_nob = T('nobody asks'); t_croc = T('crocodiles move')
t_act = T('that one actually'); t_fev = T('a global fever'); t_next = T('the next threat'); t_34 = T('34 million')
jump(t_10m - 0.05, t_carb - 0.05, '+10 MILLION YEARS', icon='sun')
bg(t_carb - 0.05, 'hot_swamp', 'push')
L('CARBON FLOODS THE SKY', t_carb + 0.1, t_dump - 0.05, 960, 260, col=O, size=58)
CNT(t_five, t_dump - 0.05, 960, 540, 5, suffix=' °C HOTTER', fill=R, size=130, dur=0.6)
bg(t_dump - 0.05, 'hot_swamp', 'punch')
tr('trex_panting', t_dump - 0.05, t_tri - 0.05, [[t_dump - 0.05, 1250, gy('trex_panting', 760, 1000), 760], [t_tri, 1230, gy('trex_panting', 800, 1000), 800]], emote=[[t_dump, t_tri, 'closed']])
L('DUMPS HEAT LIKE A BIRD', t_dump + 0.3, t_tri - 0.05, 560, 230, col=Y, size=46)
L('PANTING', t_mouth + 0.3, t_tri - 0.05, 560, 370, col=O, size=60)
bg(t_tri - 0.05, 'mud_wallow', 'push')
tr('triceratops_mud', t_tri - 0.05, t_sau - 0.05, [[t_tri - 0.05, 1150, 720, 980]])
L('LIKE AN ELEPHANT', t_tri + 0.3, t_sau - 0.05, 520, 220, col=Y)
L('FINDS MUD. STAYS.', t_mud, t_sau - 0.05, 520, 360, col=O)
bg(t_sau - 0.05, 'river_jungle', 'push')
tr('sauropod_water', t_sau - 0.05, t_croc - 0.05, [[t_sau - 0.05, 1200, 600, 820]])
it('watch', t_six_h - 0.3, t_croc - 0.05, 440, 330)
CNT(t_six_h, t_croc - 0.05, 440, 560, 6, suffix=' HOURS', size=100, dur=0.8)
L('NOBODY ASKS WHY', t_nob, t_croc - 0.05, 440, 760, col=B, size=46)
bg(t_croc - 0.05, 'arctic_eocene', 'push')
tr('crocodile', t_croc - 0.05, t_fev - 0.05, [[t_croc - 0.05, 1350, 880, 900], [t_fev, 1250, 880, 900]])
L('CROCODILES IN THE ARCTIC', t_croc + 0.2, t_fev - 0.05, 700, 230, col=B, size=54)
L('THIS REALLY HAPPENED', t_act, t_fev - 0.05, 700, 370, col=G, icon='check', size=48)
verdict(t_fev - 0.05, t_next - 0.05, 2, 'UNBOTHERED', color=[40, 150, 70])
page(t_next - 0.05, t_34 - 0.05, 'blur', amount=20, dim=0.45)
bg(t_next - 0.05, 'freeze', 'still')
BIG('THE NEXT THREAT\nIS SLOW', t_next + 0.1, t_34 - 0.05, 960, 520, fill=B, size=110, stamp=True)
sfx(t_next, 'ominous', 0.6, dur=2.5)

# ===================================================== CHAPTER 3: THE BIG FREEZE (upset)
t_real = T('thats real'); t_shr = T('forests shrink'); t_food = T('food gets'); t_need = T('a sauropod needs'); t_huge = T('in a shrinking')
t_know = T('and dinosaurs already know'); t_isl = T('on islands'); t_cow = T('weight of a cow'); t_foss = T('real fossils'); t_fix = T('t rex has a fix')
t_every = T('every t rex'); t_long = T('long legged'); t_guess = T('so heres our best'); t_cold = T('the cold just'); t_line = T('the t rex line')
t_smal = T('it gets smaller'); t_feath = T('covered in feathers'); t_giant = T('the giants shrink'); t_sofar = T('so far every')
jump(t_34 - 0.05, t_real - 0.05, '34 MILLION BC', icon='snow', sub='ANTARCTICA FREEZES')
bg(t_real - 0.05, 'freeze', 'push')
tr('triceratops', t_real - 0.05, t_need - 0.05, [[t_real - 0.05, 1500, gy('triceratops', 760), 760], [t_need, 1250, gy('triceratops', 760), 760]], wob=WALK, emote=[[t_shr, t_need, 'sus']])
L('REAL · BOTH TIMELINES', t_real, t_need - 0.05, 960, 230, col=G, icon='check')
L('FORESTS SHRINK', t_shr, t_need - 0.05, 960, 400, col=B)
L('FOOD GETS SCARCE', t_food, t_need - 0.05, 960, 560, col=R)
bg(t_need - 0.05, 'freeze', 'still')
tr('sauropod', t_need - 0.05, t_know - 0.05, [[t_need - 0.05, 1250, gy('sauropod', 900, 1000), 900], [t_know, 1200, gy('sauropod', 900, 1000), 900]], wob=WALK)
CNT(t_need + 0.3, t_know - 0.05, 500, 330, 300, suffix=' KG/DAY', size=100)
bg(t_huge - 0.05, 'freeze', 'punch')
L('HUGE = PROBLEM', t_huge + 0.4, t_know - 0.05, 500, 560, col=R, size=60)
bg(t_know - 0.05, 'island_coast', 'push')
L('THE FIX', t_know + 0.1, t_isl - 0.05, 960, 240, col=G, size=80)
page(t_isl - 0.05, t_cow - 0.05, 'blur', amount=18, dim=0.3)
it('regionmap', t_isl, t_cow - 0.05, 960, 560, bbox=[38, 54, 2, 30], place='ISLAND EUROPE · LATE CRETACEOUS', w=820,
   pins=[{'lat': 45.6, 'lon': 22.9, 'label': 'HATEG ISLAND', 't': 0.4}])
tr('sauropod_dwarf', t_cow - 0.05, t_fix - 0.05, [[t_cow - 0.05, 1200, gy('sauropod_dwarf', 700, 980), 700], [t_fix, 1100, gy('sauropod_dwarf', 700, 980), 700]], wob=WALK)
L('COW-SIZED SAUROPODS', t_cow, t_fix - 0.05, 520, 240, col=Y, size=50)
it('stamp', t_foss, t_fix - 0.05, 520, 420, text='REAL FOSSILS', size=70, stamp=True, srot=-5, color=[40, 150, 70], sfx='stamp')
page(t_fix - 0.05, t_guess - 0.05, 'cream', title='T. REX HAS A FIX')
tr('trex_juvenile', t_fix + 0.2, t_guess - 0.05, [[t_fix + 0.2, 250, 620, 760], [t_guess, 1250, 620, 760]], wob=RUN, streaks=True)
L('BABY T. REX', t_every + 0.3, t_guess - 0.05, 520, 830, col=Y)
L('LONG LEGS · FAST', t_long, t_guess - 0.05, 1450, 830, col=G, icon='check', size=44)
page(t_guess - 0.05, t_line - 0.05, 'blur', amount=20, dim=0.4)
bg(t_guess - 0.05, 'freeze', 'still')
L('BEST GUESS', t_guess + 0.1, t_line - 0.05, 960, 330, col=O, size=60)
BIG('IT NEVER\nGROWS UP', t_cold + 0.2, t_line - 0.05, 960, 580, fill=WH, size=120, stamp=True)
bg(t_line - 0.05, 'freeze', 'push')
tr('trex_feathered_snow', t_line - 0.05, t_giant - 0.05, [[t_line - 0.05, 1400, gy('trex_feathered_snow', 820), 820], [t_giant, 1150, gy('trex_feathered_snow', 820), 820]], wob=WALK)
it('stamp', t_line + 0.6, t_giant - 0.05, 520, 230, text="DOESN'T DIE", size=64, stamp=True, srot=-5, color=[40, 150, 70], sfx='stamp')
L('SMALLER', t_smal + 0.3, t_giant - 0.05, 520, 420, col=Y, icon='check', size=48)
L('FASTER', t_smal + 0.9, t_giant - 0.05, 520, 540, col=Y, icon='check', size=48)
L('FEATHERED', t_feath, t_giant - 0.05, 520, 660, col=Y, icon='check', size=48)
verdict(t_giant - 0.05, t_sofar - 0.05, 3, 'THE GIANTS\nSHRINK', color=[40, 150, 70])

# ===================================================== MID-VIDEO RESET
t_volc = T('volcanoes fever'); t_trees = T('but in the trees'); t_down = T('about to come down'); t_20 = T('20 million')
page(t_sofar - 0.05, t_trees - 0.05, 'cream', title='SO FAR')
record(t_sofar, t_trees - 0.05, 3, x=960, y=520, reveal=0.15)
L('VOLCANOES · FEVER · ICE', t_volc, t_trees - 0.05, 960, 900, col=G, icon='check', size=50)
bg(t_trees - 0.05, 'canopy', 'push')
tr('primate_branch', t_trees - 0.05, t_20 - 0.05, [[t_trees - 0.05, 1300, 560, 520], [t_20, 1300, 600, 560]], emote=[[t_trees + 1.0, t_20, 'sus']])
bg(t_trees + 1.8, 'canopy', 'punch')
L('SOMEONE IS WATCHING', t_trees + 0.6, t_20 - 0.05, 560, 300, col=Y, size=50)
sfx(t_trees + 0.6, 'suspense', 0.5, dur=2.0)

# ===================================================== CHAPTER 4: THE GRASS WAR
t_sand = T('grass is like'); t_sil = T('loaded with silica'); t_cows = T('in our history cows'); t_never = T('never get the chance'); t_duck = T('duck billed')
t_hund = T('hundreds of teeth'); t_repl = T('replaced for life'); t_eat = T('they were eating'); t_dung = T('fossilized dinosaur'); t_nocow = T('no cows no horses')
t_else = T('something else is eating'); t_then = T('and then something'); t_hon = T('heres the honest')
jump(t_20 - 0.05, t_sand - 0.05, '20 MILLION BC', sub='GRASS TAKES OVER')
bg(t_sand - 0.05, 'grassland', 'push')
L('GRASS = SANDPAPER', t_sand + 0.1, t_cows - 0.05, 960, 260, col=Y, size=64)
bg(t_sil - 0.05, 'grassland', 'punch')
it('scatter', t_sil, t_cows - 0.05, 960, 600, shape='tooth', n=14, w=760, h=260)
L('SILICA GRINDS TEETH DOWN', t_sil + 0.3, t_cows - 0.05, 960, 860, col=O, size=50)
page(t_cows - 0.05, t_duck - 0.05, 'cream', title='OUR HISTORY')
L('COWS & HORSES WON', t_cows + 0.3, t_duck - 0.05, 960, 400, col=Y, size=64)
it('stamp', t_never, t_duck - 0.05, 960, 640, text='NOT HERE', size=90, stamp=True, srot=-6, color=R, sfx='stamp')
bg(t_duck - 0.05, 'grassland', 'still')
tr('duckbill', t_duck - 0.05, t_eat - 0.05, [[t_duck - 0.05, 1500, gy('duckbill', 900), 900], [t_eat, 1150, gy('duckbill', 900), 900]], wob=WALK)
CNT(t_hund, t_eat - 0.05, 500, 300, 300, suffix='+ TEETH', size=110)
bg(t_repl - 0.05, 'grassland', 'punch')
L('REPLACED FOR LIFE', t_repl, t_eat - 0.05, 500, 500, col=G, icon='check')
page(t_eat - 0.05, t_nocow - 0.05, 'cream', title='FOSSIL DUNG')
it('icon', t_eat + 0.2, t_nocow - 0.05, 960, 470, name='sparkle', size=150)
L('GRASS IN DINOSAUR DUNG', t_dung - 0.3, t_nocow - 0.05, 960, 700, col=Y, size=60)
verdict(t_nocow - 0.05, t_else - 0.05, 4, 'NO COWS.\nNO HORSES.')
bg(t_else - 0.05, 'grassland', 'push')
tr('duckbill_herd', t_else - 0.05, t_then - 0.05, [[t_else - 0.05, 1500, gy('duckbill_herd', 1100, 980), 1100], [t_then, 1100, gy('duckbill_herd', 1100, 980), 1100]], wob=WALK)
it('icon', t_else + 0.4, t_then - 0.05, 560, 360, name='qmark', size=150)
bg(t_then - 0.05, 'canopy', 'punch')
tr('primate_branch', t_then - 0.05, t_hon - 0.05, [[t_then - 0.05, 1300, 480, 560], [t_hon, 1300, 680, 560]])
L('...COMING DOWN', t_then + 0.5, t_hon - 0.05, 560, 300, col=Y)

# ===================================================== CHAPTER 5: THE COLLISION
t_doubt = T('many scientists doubt'); t_tak = T('were taking'); t_quiet = T('very quiet'); t_early = T('early humans'); t_pers = T('size of a person')
t_close = T('so they stay'); t_fire = T('fire works'); t_farmng = T('start farming'); t_findd = T('so they find'); t_shut = T('youre on the shuttle')
page(t_hon - 0.05, t_tak - 0.05, 'cream', title='THE HONEST PART')
page(t_tak - 0.05, t_early - 0.05, 'blueprint')
L('BIG APES WOULD EVOLVE?', t_doubt, t_early - 0.05, 960, 330, col=Y, size=60)
it('icon', t_doubt + 0.4, t_tak - 0.05, 960, 560, name='qmark', size=140)
it('stamp', t_tak + 0.2, t_early - 0.05, 960, 560, text='WE SAY YES', size=90, stamp=True, srot=-5, color=[40, 150, 70], sfx='stamp')
L('OTHERWISE: VERY QUIET VIDEO', t_quiet - 0.3, t_early - 0.05, 960, 800, col=B, size=48)
bg(t_early - 0.05, 'grass_edge', 'push')
tr('early_humans', t_early - 0.05, t_farmng - 0.05, [[t_early - 0.05, 420, gy('early_humans', 640, 1000), 640], [t_fire, 560, gy('early_humans', 640, 1000), 640], [t_farmng, 760, gy('early_humans', 640, 1000), 640]], wob=WALK)
tr('raptor_descendant', t_early + 0.6, t_fire + 0.5, [[t_early + 0.6, 1450, gy('raptor_descendant', 600, 820), 600]], emote=[[t_early + 0.6, t_fire, 'sus']])
tr('raptor_descendant_f', t_fire + 0.5, t_farmng - 0.05, [[t_fire + 0.5, 1450, gy('raptor_descendant', 600, 820), 600], [t_farmng, 2300, gy('raptor_descendant', 600, 820), 600]], wob=RUN, fade_in=0.05)
L('FEATHERED PREDATORS', t_early + 0.8, t_close - 0.05, 1300, 380, col=R, size=46)
L('SIZE OF A PERSON', t_pers, t_close - 0.05, 1300, 500, col=Y, size=46)
bg(t_close - 0.05, 'grass_edge', 'punch')
bg(t_fire - 0.05, 'grass_edge', 'pull')
L('STAY NEAR THE TREES', t_close, t_fire - 0.05, 960, 200, col=G, size=52)
L('FIRE WORKS ON FEATHERS', t_fire + 0.2, t_farmng - 0.05, 960, 200, col=O, size=52)
sfx(t_fire + 0.5, 'boing', 0.6)
bg(t_farmng - 0.05, 'farm_dawn', 'push')
it('stamp', t_farmng + 0.4, t_shut - 0.05, 960, 380, text='NO WILD COW', size=90, stamp=True, srot=-5, color=R, sfx='stamp')
bg(t_findd - 0.05, 'farm_dawn', 'punch')
L('SO THEY FIND SOMETHING ELSE', t_findd, t_shut - 0.05, 960, 620, col=Y, size=54)
it('icon', t_findd + 0.5, t_shut - 0.05, 960, 820, name='qmark', size=120)

# ===================================================== CHAPTER 6: 2026
t_rem = T('remember the'); t_who = T('this is who'); t_bird = T('bird strikes'); t_bigger = T('some of the birds'); t_hwy = T('on the highway')
t_deer = T('dont show deer'); t_onfarm = T('and the animal on'); t_dk = T('its a duck bill'); t_meat = T('bread for meat'); t_eggs = T('for eggs')
t_mow = T('for mowing'); t_neb = T('6 a m'); t_wait = T('the school bus'); t_look = T('nobody on it')
bg(t_shut - 0.05, 'shuttle_window', 'push')
L('DENVER AIRPORT · 2026', t_shut + 0.1, t_rem - 0.05, 960, 180, col=B, size=54)
bg(t_rem - 0.05, 'denver_fence', 'push')
tr('raptor_descendant_f', t_rem - 0.05, t_bird - 0.05, [[t_rem - 0.05, 1700, gy('raptor_descendant', 520, 760), 520], [t_bird, 1250, gy('raptor_descendant', 520, 760), 520]], wob=WALK)
CNT(t_rem + 0.3, t_bird - 0.05, 520, 300, 6, suffix=' M FENCE', size=100, dur=0.5)
L("THIS IS WHO IT'S FOR", t_who, t_bird - 0.05, 520, 500, col=R, size=50)
bg(t_bird - 0.05, 'denver_fence', 'panl')
tr('big_bird', t_bird - 0.05, t_hwy - 0.05, [[t_bird - 0.05, 1700, 240, 380], [t_hwy, 500, 330, 700]])
L('BIRD STRIKE RISK', t_bird + 0.2, t_hwy - 0.05, 1350, 700, col=O, size=54)
L('SOME ARE BIGGER', t_bigger + 0.3, t_hwy - 0.05, 1350, 840, col=R, size=48)
shake(t_bigger + 0.8, 8, 0.3)
bg(t_hwy - 0.05, 'highway_sign', 'push')
L("NOT A DEER", t_deer, t_onfarm - 0.05, 560, 250, col=Y, size=60)
tr('duckbill', t_hwy + 0.3, t_onfarm - 0.05, [[t_hwy + 0.3, 1524, 335, 160]], fade_in=0.3)
it('ring', t_deer + 0.1, t_onfarm - 0.05, 1524, 335, w=330, h=330, draw=0.5)
bg(t_onfarm - 0.05, 'farm_dawn', 'push')
tr('duckbill_farm', t_onfarm - 0.05, t_neb - 0.05, [[t_onfarm - 0.05, 2300, gy('duckbill_farm', 900, 1010), 900], [t_dk, 1250, gy('duckbill_farm', 900, 1010), 900], [t_neb, 1200, gy('duckbill_farm', 900, 1010), 900]], wob=WALK)
L('THE ANIMAL ON THE FARM', t_onfarm + 0.1, t_dk - 0.05, 560, 230, col=Y, size=50)
BIG("IT'S A\nDUCK-BILL", t_dk, t_neb - 0.05, 560, 330, fill=G, size=110, stamp=True)
sfx(t_dk, 'reveal', 0.7)
bg(t_meat - 0.05, 'farm_dawn', 'punch')
L('MEAT', t_meat + 0.3, t_neb - 0.05, 400, 620, col=O, icon='check', size=50)
L('EGGS', t_eggs, t_neb - 0.05, 400, 740, col=O, icon='check', size=50)
L('LAWN MOWING', t_mow + 0.2, t_neb - 0.05, 470, 860, col=O, icon='check', size=50)
bg(t_neb - 0.05, 'nebraska_bus', 'push', z0=1.0, z1=1.08)
tr('duckbill_herd', t_neb + 1.5, DUR, [[t_neb + 1.5, 300, 780, 520], [DUR, 760, 780, 520]], wob=WALK)
L('NEBRASKA · 6 A.M.', t_neb + 0.1, t_wait + 1.0, 960, 160, col=Y, size=50)
DARK += [[round(min(t_look + 1.2, DUR - 0.6), 2), 0.0], [DUR, 1.0]]

# ===================================================== HUD: the year in this timeline
def YR(t, y): return [round(t, 2), y]
HUD = [dict(mode='era', name='THIS TIMELINE', **{'in': round(t_same, 2)}, out=round(t_look + 1.2, 2),
            keys=[YR(t_same, -66e6), YR(t_10m + 0.2, -66e6), YR(t_10m + 1.4, -56e6), YR(t_34 + 0.2, -56e6), YR(t_34 + 1.4, -34e6),
                  YR(t_20 + 0.2, -34e6), YR(t_20 + 1.4, -20e6), YR(t_early, -20e6), YR(t_early + 1.2, -300000), YR(t_shut - 0.2, -300000),
                  YR(t_shut + 1.0, 2026), YR(DUR + 1, 2026)],
            status=[[t_same, 'ASTEROID: MISSED'], [t_10m + 1.4, 'GLOBAL FEVER'], [t_34 + 1.4, 'THE BIG FREEZE'], [t_20 + 1.4, 'GRASS TAKES OVER'],
                    [t_early + 1.2, 'HUMANS ARRIVE'], [t_shut + 1.0, 'TODAY']])]
HUD[0]['keys'] = [[round(a, 2), b] for a, b in HUD[0]['keys']]

BGS.sort(key=lambda b: b['t0'])
for i, b in enumerate(BGS): b['t1'] = BGS[i + 1]['t0'] if i + 1 < len(BGS) else DUR
for b in BGS:
    if b['style'] == 'still' and 'z0' not in b: b.update(z0=1.02, z1=1.06)
DARK.sort(key=lambda d: d[0])

# ===================================================== MUSIC
MUSIC = {
    'dir': '../music', 'level_db': -12, 'duck_db': -7, 'xfade': 1.5, 'release': 0.45,
    'sections': [
        dict(t0=0, t1=t_morn, file='siberia_echoes', start=0),
        dict(t0=t_morn, t1=t_34, file='amazon_forest_walk', start=4),
        dict(t0=t_34, t1=t_20, file='atlantic_fallen', start=2),
        dict(t0=t_20, t1=t_shut, file='glades_secret_garden', start=2),
        dict(t0=t_shut, t1=DUR, file='finale_dreaming_big', start=40, fade_out=4.0),
    ],
    'keys': [[0, 2], [t_all - 0.2, 2], [t_all, -4], [t_light, 2], [t_this, 4], [t_lock, 0], [t_morn, 1], [t_car, 4], [t_under, 0],
             [t_mist, 2], [t_10m, 3], [t_carb, 0], [t_fev, 2], [t_next, -4], [t_34, 3], [t_real, 0], [t_line, 3], [t_giant, 2], [t_sofar, 0],
             [t_trees, -3], [t_20, 3], [t_sand, 0], [t_nocow, 2], [t_else, 0], [t_hon, -2], [t_early, 1], [t_fire, 3], [t_farmng, 0],
             [t_shut, 1], [t_dk, 4], [t_neb, 0], [t_look, -2], [DUR, -6]],
}
MUSIC['keys'] = sorted([[round(a, 2), b] for a, b in MUSIC['keys']])

E = lambda x, y, r, dx=0.0, dy=0.0: [x, y, r, dx, dy]
CUT = {
    'trex_side': [E(107, 52, 15, -0.45, 0.05)], 'trex_roar': [E(710, 85, 16, 0.45, -0.1)],
    'asteroid': [], 'big_bird': [E(720, 330, 12, 0.5, 0.1)], 'crocodile': [E(775, 55, 9, 0.5, 0.0)],
    'duckbill': [E(813, 53, 10, 0.5, 0.1)], 'duckbill_farm': [E(180, 113, 12, -0.5, 0.1)],
    'duckbill_herd': [E(908, 42, 6, 0.5), E(742, 37, 6, 0.5), E(583, 30, 6, 0.5)], 'early_humans': [],
    'mammal': [E(180, 178, 18, -0.2, 0.0), E(37, 162, 12, -0.3, 0.0)], 'mammal_burrow': [E(408, 287, 16, 0.0, -0.4), E(547, 287, 16, 0.0, -0.4)],
    'primate_branch': [E(437, 120, 18, 0.3, 0.1), E(513, 120, 18, 0.3, 0.1)], 'raptor_descendant': [E(112, 32, 10, -0.5, 0.0)],
    'sauropod': [E(917, 37, 9, 0.5, 0.1)], 'sauropod_dwarf': [E(80, 20, 10, -0.5, 0.1)], 'sauropod_water': [E(920, 30, 9, 0.5, 0.1)],
    'trex_feathered': [E(127, 37, 11, -0.5, 0.1)], 'trex_feathered_snow': [E(130, 37, 11, -0.3, 0.2)], 'trex_juvenile': [E(817, 37, 10, 0.5, 0.0)],
    'trex_panting': [E(717, 58, 14, 0.3, 0.1)], 'triceratops': [E(745, 262, 12, 0.4, 0.2)], 'triceratops_mud': [E(363, 287, 14, -0.3, 0.1)],
}
cutouts = {k: {'src': f'img/{k}.jpg', 'eyes': v} for k, v in CUT.items()}
for k in ['trex_side', 'trex_feathered', 'raptor_descendant']: cutouts[k + '_f'] = {'flip_of': k}
cutouts['rex_side'] = {'src': 'img/trex_side.jpg', 'eyes': CUT['trex_side']}     # used by the blueprint scale page
BGK = ['farm_dawn', 'denver_fence', 'fog_forest', 'cretaceous_night', 'lava_india', 'hot_swamp', 'river_jungle', 'mud_wallow', 'arctic_eocene',
       'freeze', 'island_coast', 'canopy', 'grassland', 'grass_edge', 'shuttle_window', 'highway_sign', 'nebraska_bus', 'cretaceous']
plan = {
    'meta': {'title': 'What If the Asteroid Missed?', 'voiceover': 'voiceover.mp3', 'workdir': 'work', 'bubbles': [0, 0],
             'title_lines': [], 'title_end': 0.1, 'auto_pops': True, 'ambience': 0.0, 'sfx_gain': 0.45},
    'backgrounds': {k: f'img/bg_{k}.jpg' for k in BGK},
    'cutouts': cutouts,
    'bg': BGS, 'dark': DARK, 'hud': HUD, 'items': ITEMS, 'pages': PAGES, 'tracks': TRACKS, 'shakes': SHAKES, 'sfx': SFX, 'music': MUSIC,
}
json.dump(plan, open('plan.json', 'w'), indent=1)
print('bg segments', len(BGS), 'pages', len(PAGES), 'items', len(ITEMS), 'tracks', len(TRACKS), 'changes/min', round((len(BGS) + len(PAGES)) / DUR * 60, 1))
