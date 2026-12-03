"""Builds plan.json for "Spinosaurus: 5-Ecosystem Gauntlet". Every time comes from the word-level transcript (words.json)
via T(phrase), which searches forward from the previous match, so calls must stay in narration order."""
import json, sys
sys.path.insert(0, '.')
from wt import T, W

DUR = 311.88
Y, G, B, O, R, P = [255, 205, 60], [150, 225, 130], [130, 210, 255], [255, 150, 90], [235, 70, 70], [255, 200, 200]
INK, WH = [22, 22, 28], [255, 255, 255]

BGS, PAGES, ITEMS, TRACKS, SFX, SHAKES = [], [], [], [], [], []
DARK = [[0, 0.0]]

def bg(t0, key, style='push', xf=0.3, **kw):
    BGS.append(dict(t0=round(t0, 2), key=key, style=style, xf=xf, **kw))
def page(t0, t1, mode, **kw):
    d = dict(t0=round(t0, 2), t1=round(t1, 2), mode=mode); d.setdefault('fade', 0.2); d.update(kw); PAGES.append(d)
def it(k, t0, t1, x, y, **kw):
    d = dict(k=k, t0=round(t0, 2), t1=round(t1, 2), x=x, y=y); d.update(kw); ITEMS.append(d); return d
def L(text, t0, t1, x, y, col=Y, size=54, rot=0, icon=None, fg=None, **kw):
    if any(abs(o['t0'] - round(t0, 2)) < 0.45 for o in ITEMS[-3:]): kw.setdefault('nopop', True)
    d = it('label', t0, t1, x, y, text=text, bg=col, fg=fg or (WH if col == R else INK), size=size, rot=rot, **kw)
    if icon: d['icon'] = icon
    return d
def BIG(text, t0, t1, x, y, fill=Y, size=110, stamp=False, rot=0, **kw):
    return it('big', t0, t1, x, y, text=text, fill=fill, size=size, stamp=stamp, rot=rot, **kw)
def tr(c, t0, t1, keys, **kw):
    d = dict(c=c, t0=round(t0, 2), t1=round(t1, 2), keys=[[round(k[0], 2)] + list(k[1:]) for k in keys]); d.setdefault('fade_in', 0.2); d.setdefault('fade_out', 0.2)
    d.update(kw); TRACKS.append(d); return d
def sfx(t, f, gain=0.8, **kw): SFX.append(dict(kind='file', file=f, t=round(t, 2), gain=gain, **kw))

SWIM_R = dict(amp=22, rate=1.0, tail='left')    # right-facing spino_side
SWIM_L = dict(amp=22, rate=1.0, tail='right')   # left-facing cutouts

# record table rows, in zone order
ROWS = [['EVERGLADES', '24 DAYS', 'CAUGHT'], ['ATLANTIC', '4 DAYS', 'OPEN SEA'], ['SIBERIA', '6 DAYS', 'THE COLD'],
        ['TOKYO BAY', '11 DAYS', 'INDUSTRY'], ['AMAZON', 'YEARS+', 'STILL ALIVE']]
ICONS = ['spino_side'] * 5
def record(t0, t1, n, x=1290, y=560, reveal=0.35):
    it('table', t0, t1, x, y, title='SURVIVAL RECORD', cols=['ZONE', 'TIME', 'BEATEN BY'], rows=ROWS[:n], empty=5 - n, hl=n - 1,
       reveal=reveal, icons=ICONS[:n], w=760, row_h=62)

# ===================================================== COLD OPEN
t = T('This is')
bg(0, 'cretaceous', 'push', xf=0, z0=1.15, z1=1.3)
tr('spino_tq', 0, 2.7, [[0, 1100, 600, 1750], [2.7, 1040, 590, 1900]], feather=40, fade_in=0.15)
L('SPINOSAURUS\nAEGYPTIACUS', 0.35, 2.6, 520, 190, size=58, rot=-3)
it('badge', 0.5, 14.1, 1660, 1010, badge='live', **{'from': 18240, 'to': 18960, 'dur': 13})
t15 = T('15'); t_sail = T('2'); t_pad = T('paddle')
page(t15 - 0.1, t_sail - 0.05, 'blueprint', kind='scale', cut='spino_side', width=1250, y=470, label='15 METERS · 7 TONS', title='HOW BIG?')
bg(t15 - 0.1, 'amazon_river', 'still', xf=0)
bg(t_sail - 0.05, 'glades_canal', 'push', xf=0)
tr('spino_side', t_sail - 0.05, 8.75, [[t_sail - 0.05, 900, 600, 1300], [8.75, 1000, 590, 1340]], swim=SWIM_R)
it('ring', t_sail + 0.1, t_pad - 0.05, 975, 450, w=460, h=240, draw=0.5)
L('2 M SAIL', t_sail + 0.3, t_pad - 0.05, 640, 230, col=Y)
L('PADDLE TAIL', t_pad, 8.7, 420, 820, col=B)
t95 = T('95'); t_mang = T('mangrove'); t_na = T('North')
bg(t95 - 0.05, 'cretaceous', 'still', xf=0, z0=1.0, z1=1.0)
BIG('95 MILLION\nYEARS AGO', t95, t_mang - 0.1, 600, 240, size=96, stamp=True)
L('MANGROVE RIVERS', t_mang, t_na - 0.1, 600, 900, col=G)
t_today = T('Today')
page(t_na - 0.1, t_today - 0.05, 'blur', amount=18, dim=0.3)
it('regionmap', t_na - 0.05, t_today - 0.05, 960, 560, bbox=[12, 36, -18, 36], place='NORTH AFRICA · 95 MYA', w=900,
   pins=[{'lat': 31, 'lon': -4.5, 'label': 'KEM KEM', 't': 0.4}, {'lat': 28.3, 'lon': 28.9, 'label': 'BAHARIYA', 't': 0.7}])
t_five = T('five'); t_same = T('Same'); t_clock = T('same clock'); t_drop = T('dropped')
# globe with the 5 zones
page(t_today - 0.05, t_same - 0.05, 'space')
bg(t_today - 0.05, 'atlantic_surface', 'still', xf=0)
AF = [25, 15]
Z = [(25.6, -80.9, 'EVERGLADES'), (33, -74, 'ATLANTIC'), (64, 127, 'SIBERIA'), (35.5, 139.8, 'TOKYO BAY'), (-3, -60, 'AMAZON')]
it('globe', t_today - 0.05, t_same - 0.05, 960, 560, size=760, focus=[[t_today, 20, -40], [t_same, 30, 60]],
   pins=[{'lat': a, 'lon': b, 't': round(t_five + 0.25 * i, 2), 'label': n} for i, (a, b, n) in enumerate(Z)],
   arcs=[{'from': AF, 'to': [a, b], 't0': round(t_five + 0.25 * i, 2), 't1': round(t_five + 0.25 * i + 1.2, 2), 'color': Y} for i, (a, b, n) in enumerate(Z)])
BIG('5-ZONE STRESS TEST', t_five + 0.6, t_same - 0.1, 960, 130, size=80)
# card lineup + stopwatch
page(t_same - 0.05, t_drop - 0.05, 'cream', title='SAME ANIMAL · SAME CLOCK')
bg(t_same - 0.05, 'glades_aerial', 'still', xf=0)
it('card', t_same, t_drop - 0.05, 700, 600, img='spino_tq', name='SPINOSAURUS', slots=4)
it('watch', t_clock + 0.3, t_drop - 0.05, 1500, 640)
L('0D 00:00', t_clock + 0.9, t_drop - 0.05, 1500, 880, col=G, size=50)
# 5-zone flash montage
t_rad = T('five radically'); t_brk = T('breaks'); t_z1 = T('Zone 1')
flash = [('glades_aerial', 'EVERGLADES'), ('atlantic_surface', 'ATLANTIC'), ('siberia_snow', 'SIBERIA'), ('tokyo_port', 'TOKYO BAY'), ('amazon_aerial', 'AMAZON')]
step = (t_brk - t_drop) / 5
for i, (k, n) in enumerate(flash):
    a = t_drop + i * step
    bg(a, k, 'punch', xf=0)
    L(f'{i + 1} · {n}', a + 0.08, a + step - 0.05, 700, 400, col=[Y, B, WH, O, G][i], size=64, nopop=i > 0)
    sfx(a, 'camera', 0.6)
tr('spino_tq', t_drop - 0.05, t_brk - 0.05, [[t_drop - 0.05, 1500, 860, 560], [t_brk, 1450, 850, 600]], fade_in=0.1)
page(t_brk - 0.05, t_z1 - 0.05, 'sunburst')
bg(t_brk - 0.05, 'cretaceous', 'still', xf=0)
tr('spino_front', t_brk - 0.05, t_z1 - 0.05, [[t_brk - 0.05, 960, 620, 330], [t_brk + 0.3, 960, 600, 420], [t_z1, 960, 600, 440]], fade_in=0.1)
BIG('WHICH ONE\nBREAKS IT?', t_brk + 0.15, t_z1 - 0.05, 960, 200, size=84, fill=WH)

# ===================================================== ZONE 1: EVERGLADES
t_fl = T('Florida'); t_warm = T('Warm'); t_shal = T('shallow'); t_pack = T('packed'); t_pap = T('On paper')
page(t_z1 - 0.05, t_warm - 0.05, 'blur', amount=18, dim=0.3)
bg(t_z1 - 0.05, 'glades_aerial', 'drift', xf=0)
it('regionmap', t_z1, t_warm - 0.05, 960, 560, bbox=[24, 31.5, -88, -79], place='ZONE 1 · FLORIDA EVERGLADES', w=820,
   pins=[{'lat': 25.6, 'lon': -80.9, 'label': 'YOU', 't': 0.5}])
bg(t_warm - 0.05, 'glades_canal', 'push', xf=0)
L('WARM', t_warm, t_pap - 0.1, 380, 300, col=O, icon='check')
L('SHALLOW', t_shal, t_pap - 0.1, 400, 480, col=B, icon='check')
L('PACKED WITH FISH', t_pack, t_pap - 0.1, 500, 660, col=G, icon='check')
t_h1 = T('Hour 1')
page(t_pap - 0.05, t_h1 - 0.05, 'cream', title='ON PAPER')
it('stars', t_pap, t_h1 - 0.05, 960, 470, n=4, of=5, title='HABITAT MATCH', size=120)
tr('spino_side', t_pap, t_h1 - 0.05, [[t_pap, 960, 800, 700], [t_h1, 990, 800, 720]], swim=SWIM_R)
t_saw = T('sawgrass'); t_snout = T('snout'); t_pres = T('pressure'); t_murk = T('murky')
bg(t_h1 - 0.05, 'glades_swamp', 'panr', xf=0)
tr('spino_side', t_h1 - 0.05, t_snout - 0.05, [[t_h1 - 0.05, 300, 760, 1000], [t_snout, 980, 740, 1060]], swim=SWIM_R)
it('watch', t_h1, t_snout - 0.1, 360, 300)
L('HOUR 1', t_h1 + 0.4, t_snout - 0.1, 700, 300, col=Y)
L('SAWGRASS CHANNELS', t_saw, t_snout - 0.1, 1150, 420, col=G, size=48)
bg(t_snout - 0.05, 'glades_underwater', 'push', xf=0.25)
tr('spino_tq', t_snout - 0.05, t_murk - 0.05, [[t_snout - 0.05, 1250, 560, 1700], [t_murk, 1180, 560, 1780]], feather=40)
it('ring', t_pres, t_murk - 0.1, 545, 590, w=430, h=200, draw=0.5)
L('PRESSURE\nSENSORS', t_pres + 0.3, t_murk - 0.1, 420, 300, col=Y, size=52)
t_school = T('school'); t_dart = T('darts'); t_con = T('conical'); t_snap = T('snap'); t_easy = T('Easy')
bg(t_murk - 0.05, 'amazon_murky', 'drift', xf=0)
it('dash', t_murk, t_school - 0.05, 0, 0, pts=[[1480, 620], [1150, 560], [850, 640], [520, 580]], draw=1.2, wave=14, end='arrow', color=Y)
L('MURKY WATER', t_murk + 0.2, t_school - 0.1, 960, 260, col=B)
tr('spino_side_f', t_murk - 0.05, t_school - 0.05, [[t_murk - 0.05, 1500, 800, 760], [t_school, 1450, 790, 780]], swim=SWIM_L)
bg(t_school - 0.05, 'glades_underwater', 'punch', xf=0)
it('scatter', t_school, t_con - 0.05, 960, 600, w=1300, h=420, n=70, shape='fish', spread=0.8, icon_size=52, seed=3)
L('LARGEMOUTH BASS', t_dart, t_con - 0.1, 960, 230, col=G)
bg(t_con - 0.05, 'glades_canal', 'punch', xf=0)
tr('spino_front', t_con - 0.05, t_easy - 0.05, [[t_con - 0.05, 960, 640, 640], [t_snap, 960, 660, 760], [t_easy, 960, 650, 780]], feather=30)
L('CONICAL TEETH', t_con + 0.2, t_easy - 0.1, 420, 260, col=WH)
SHAKES.append([round(t_snap, 2), 14, 0.35]); sfx(t_snap, 'punch', 0.9)
t_d3 = T('Day 3')
page(t_easy - 0.05, t_d3 - 0.05, 'cream')
it('prop', t_easy, t_d3 - 0.05, 960, 620, name='fish', size=420)
BIG('EASY CALORIES', t_easy + 0.1, t_d3 - 0.05, 960, 300, fill=G, size=110, stamp=True)
t_hw = T('heavyweights'); t_am = T('American'); t_bur = T('Burmese'); t_4m = T('four meter'); t_take = T('Takes')
t_3x = T('three times'); t_back = T('backs'); t_nomod = T('No modern')
bg(t_d3 - 0.05, 'glades_swamp', 'pull', xf=0)
it('cal', t_d3, t_am - 0.05, 330, 330, word='DAY', num=3)
L('LOCAL HEAVYWEIGHTS', t_hw, t_am - 0.1, 1000, 300, col=O)
tr('spino_side', t_d3 - 0.05, t_am - 0.05, [[t_d3 - 0.05, 1100, 760, 900], [t_am, 1150, 760, 920]], swim=SWIM_R)
bg(t_am - 0.05, 'glades_canal', 'drift', xf=0)
tr('gator_cut', t_am - 0.05, t_bur - 0.05, [[t_am - 0.05, 1200, 800, 950], [t_bur, 1050, 800, 980]], swim=dict(amp=14, rate=0.9, tail='right'))
L('AMERICAN ALLIGATOR', t_am + 0.1, t_bur - 0.1, 760, 300, col=G)
page(t_bur - 0.05, t_4m - 0.05, 'cream')
it('popup', t_bur, t_4m - 0.05, 960, 520, head='INVASIVE SPECIES', body='BURMESE PYTHONS\nEVERGLADES', tone='yellow', sign='!', type=0.8, w=820)
bg(t_4m - 0.05, 'glades_canal', 'still', xf=0, z0=1.05, z1=1.1)
tr('gator_cut', t_4m - 0.05, t_back + 0.2, [[t_4m - 0.05, 1900, 840, 560], [t_take, 1450, 840, 560], [t_back, 1400, 840, 560]], swim=dict(amp=10, rate=0.9, tail='right'))
tr('gator_f', t_back + 0.2, t_nomod - 0.05, [[t_back + 0.2, 1400, 840, 560], [t_nomod, 2000, 850, 560]], swim=dict(amp=10, rate=1.4, tail='left'), fade_in=0)
tr('spino_side', t_4m - 0.05, t_nomod - 0.05, [[t_4m - 0.05, 560, 700, 1050], [t_nomod, 620, 700, 1070]], swim=SWIM_R, emote=[[t_back, t_nomod, 'sus']])
L('4 M', t_4m + 0.4, t_back - 0.1, 1450, 1000, col=WH, size=50)
L('15 M · 3X LONGER', t_3x, t_nomod - 0.1, 560, 980, col=Y, size=50)
L('BACKS OFF', t_back, t_nomod - 0.1, 1450, 520, col=R, size=56, rot=4)
t_chal = T('challenge'); t_so = T('So'); t_nf = T('Not forever')
page(t_nomod - 0.05, t_so - 0.05, 'blueprint', kind='bars', title='TOP PREDATORS',
     bars=[{'name': 'SPINO', 'value': 15, 'unit': 'm', 'cut': 'spino_side'}, {'name': 'GATOR', 'value': 4, 'unit': 'm', 'cut': 'gator_cut', 'color': G},
           {'name': 'PYTHON', 'value': 5, 'unit': 'm', 'color': O}])
L('NO CHALLENGER', t_chal, t_so - 0.1, 1350, 980, col=Y, icon='check', size=48)
bg(t_so - 0.05, 'glades_aerial', 'push', xf=0)
it('watch', t_so, t_nf - 0.05, 560, 520)
BIG('HOW LONG?', t_so + 0.3, t_nf - 0.05, 1180, 520, size=110, fill=WH)
t15b = T('15'); t300 = T('300'); t_every = T('every'); t_within = T('Within'); t_strip = T('strips')
bg(t_nf - 0.05, 'glades_swamp', 'punch', xf=0)
BIG('NOT FOREVER', t_nf, t15b - 0.05, 960, 300, fill=R, size=120, stamp=True)
tr('spino_tq', t_nf - 0.05, t15b - 0.05, [[t_nf - 0.05, 1000, 720, 900], [t15b, 980, 720, 920]], emote=[[t_nf, t15b, 'sus']])
page(t15b - 0.05, t_within - 0.05, 'cream', title='DAILY FOOD BILL')
it('counter', t300 - 0.2, t_within - 0.05, 960, 330, **{'from': 0, 'to': 300}, dur=1.4, suffix=' KG / DAY', size=130, fill=O)
it('scatter', t300 + 0.2, t_within - 0.05, 960, 760, w=1300, h=380, n=300, shape='fish', spread=1.6, icon_size=40, seed=5)
L('EVERY. SINGLE. DAY.', t_every, t_within - 0.1, 960, 520, col=Y, size=56)
t_forc = T('Forced'); t_coast = T('coastal'); t_urb = T('urban'); t_boat = T('boat'); t_dams = T('dams'); t_state = T('state'); t_tot1 = T('Total')
bg(t_within - 0.05, 'glades_dry', 'push', xf=0)
it('cal', t_within, t_forc - 0.05, 330, 340, word='WEEK', num=3)
L('CHANNELS: EMPTY', t_strip, t_forc - 0.1, 1100, 300, col=R, icon='x')
tr('spino_tq', t_within - 0.05, t_forc - 0.05, [[t_within - 0.05, 1250, 760, 820], [t_forc, 1200, 770, 840]], emote=[[t_strip, t_forc, 'sus']])
page(t_forc - 0.05, t_boat - 0.05, 'blur', amount=16, dim=0.3)
bg(t_forc - 0.05, 'glades_canal', 'drift', xf=0)
it('regionmap', t_forc, t_boat - 0.05, 660, 560, bbox=[24.5, 27.5, -82.5, -79.5], place='TOWARD MIAMI', w=820,
   pins=[{'lat': 25.6, 'lon': -80.9, 'label': 'YOU', 't': 0.2}, {'lat': 25.77, 'lon': -80.19, 't': 1.6}],
   route=[[25.6, -80.9], [25.7, -80.6], [25.77, -80.25]], route_t=0.5, route_dur=1.6)
it('popup', t_urb, t_boat - 0.05, 1490, 720, head='CANAL ALERT', body='LARGE REPTILE\nIN DRAINAGE CANAL', tone='red', sign='!', type=0.9, w=620)
page(t_boat - 0.05, t_tot1 - 0.05, 'cream', kind='horizon', sky=[206, 232, 248], ground=[150, 200, 140], y=0.66, wave=7)
bg(t_boat - 0.05, 'glades_canal', 'still', xf=0)
it('prop', t_boat, t_tot1 - 0.05, 420, 640, name='boat', size=380)
it('prop', t_dams, t_tot1 - 0.05, 960, 600, name='sign', size=300, text='DAM')
it('prop', t_state, t_tot1 - 0.05, 1450, 640, name='person', size=230, hat='hat')
L('BOATS', t_boat + 0.1, t_tot1 - 0.1, 420, 400, col=B, size=48)
L('DAMS', t_dams + 0.1, t_tot1 - 0.1, 960, 340, col=O, size=48)
L('WILDLIFE OFFICERS', t_state + 0.2, t_tot1 - 0.1, 1450, 340, col=G, size=44)
t24 = T('24'); t_caught = T('Caught'); t_z2 = T('Zone 2')
page(t_tot1 - 0.05, t_z2 - 0.05, 'wood', title='ZONE 1 RESULT')
bg(t_tot1 - 0.05, 'glades_dry', 'still', xf=0)
L('TOTAL SURVIVAL TIME', t_tot1, t_z2 - 0.1, 470, 300, col=WH, size=46)
it('stamp', t24, t_z2 - 0.1, 470, 520, text='24 DAYS', size=110, stamp=True, srot=-5)
it('stamp', t_caught, t_z2 - 0.1, 470, 780, text='CAUGHT\nNOT KILLED', size=64, color=[200, 120, 30], stamp=True, srot=4)
record(t_tot1 + 0.3, t_z2 - 0.05, 1)

# ===================================================== ZONE 2: ATLANTIC
t_atl = T('Atlantic'); t50 = T('50'); t_deep = T('Deep'); t_cold = T('cold'); t_wide = T('wide')
page(t_z2 - 0.05, t_deep - 0.05, 'blur', amount=18, dim=0.3)
bg(t_z2 - 0.05, 'atlantic_surface', 'drift', xf=0)
it('regionmap', t_z2, t_deep - 0.05, 960, 560, bbox=[22, 42, -86, -60], place='ZONE 2 · OPEN ATLANTIC', w=860,
   pins=[{'lat': 33.0, 'lon': -76.2, 'label': 'YOU', 't': 0.5}], scale_km=500)
L('50 MILES OFF THE COAST', t50, t_deep - 0.1, 960, 960, col=B, size=46)
bg(t_deep - 0.05, 'atlantic_surface', 'punch', xf=0)
L('DEEP', t_deep, None or t_deep + 3.0, 420, 300, col=B)
L('COLD', t_cold + 0.25, t_deep + 3.0, 960, 300, col=WH)
L('WIDE OPEN', t_wide, t_deep + 3.0, 1300, 480, col=Y)
t_ent = T('enters'); t_tall = T('tall'); t_prop = T('propulsion'); t_great = T('Great'); t_terr = T('Terrible'); t_h6 = T('six')
bg(t_ent - 0.05, 'atlantic_under', 'push', xf=0.25)
tr('spino_side', t_ent - 0.05, t_great - 0.05, [[t_ent - 0.05, 700, 620, 1100], [t_great, 1100, 600, 1150]], swim=dict(amp=34, rate=1.3, tail='left'))
it('ring', t_tall, t_great - 0.1, 470, 650, w=420, h=200, draw=0.5)
L('TAIL FIN', t_tall + 0.3, t_great - 0.1, 400, 880, col=Y)
page(t_great - 0.05, t_h6 - 0.4, 'blueprint', kind='bars', title='SWIM STYLE',
     bars=[{'name': 'BURSTS', 'value': 9, 'unit': '/10', 'color': G}, {'name': 'ENDURANCE', 'value': 2, 'unit': '/10', 'color': R}])
bg(t_great - 0.05, 'atlantic_under', 'still', xf=0)
L('SHALLOW RIVERS', t_great + 0.2, t_h6 - 0.45, 520, 950, col=G, icon='check', size=44)
L('OPEN OCEAN', t_terr + 0.1, t_h6 - 0.45, 1400, 950, col=R, icon='x', size=44)
t_salt = T('Salt'); t_unl = T('Unlike'); t_lack = T('lacks'); t_sail2 = T('sail'); t_drag = T('drag'); t_burn = T('burns')
bg(t_h6 - 0.4, 'atlantic_surface', 'panl', xf=0)
it('watch', t_h6 - 0.3, t_salt - 0.05, 360, 330)
L('HOUR 6', t_h6, t_salt - 0.1, 700, 330, col=Y)
BIG('PROBLEM #1', t_h6 + 0.6, t_salt - 0.1, 1000, 700, fill=R, size=100, stamp=True)
bg(t_salt - 0.05, 'atlantic_surface', 'punch', xf=0)
it('popup', t_salt, t_unl - 0.05, 960, 520, head='WARNING', body='SALT WATER\nSTRONG CURRENT', tone='red', sign='!', type=0.6, w=760)
page(t_unl - 0.05, t_sail2 - 0.05, 'cream', title='OCEAN CHECK')
bg(t_unl - 0.05, 'atlantic_under', 'still', xf=0)
it('form', t_unl, t_sail2 - 0.05, 960, 560, title='SPECIES FORM', fields=[['SALT GLANDS', 'NONE'], ['BUILT FOR', 'RIVERS'], ['OCEAN LIFE', 'PELAGIC?']],
   checkbox=['OCEAN-READY', False], check_t=round(t_lack - t_unl + 1.5, 2), photo='spino_side', type=0.8, w=880)
bg(t_sail2 - 0.05, 'atlantic_surface', 'drift', xf=0)
tr('spino_side', t_sail2 - 0.05, t_burn - 0.05, [[t_sail2 - 0.05, 900, 700, 1100, -4], [t_drag, 940, 710, 1100, 6], [t_burn, 980, 700, 1100, -5]],
   wob=[18, 0.6, 7], swim=SWIM_R, emote=[[t_drag, t_burn, 'wide']])
it('ring', t_sail2 + 0.1, t_burn - 0.1, 1000, 575, w=440, h=230, draw=0.5)
L('SAIL = DRAG CHUTE', t_drag, t_burn - 0.1, 960, 250, col=O)
t_d2 = T('Day 2'); t_orca = T('orcas'); t_gw = T('great'); t_even = T('Even'); t_jaws = T('jaws'); t_cant = T('cannot'); t_tuna = T('tuna')
page(t_burn - 0.05, t_d2 - 0.05, 'sunburst', title='ENERGY BURN')
bg(t_burn - 0.05, 'atlantic_surface', 'still', xf=0)
it('counter', t_burn + 0.2, t_d2 - 0.05, 960, 560, **{'from': 1, 'to': 2}, dur=1.2, suffix='X', size=260, fill=Y, decimals=1)
bg(t_d2 - 0.05, 'atlantic_under', 'push', xf=0)
it('cal', t_d2, t_gw - 0.05, 330, 330, word='DAY', num=2)
tr('orca_f' if False else 'orca_cut', t_d2 - 0.05, t_gw - 0.05, [[t_d2 - 0.05, 2100, 520, 760], [t_orca, 1550, 520, 780], [t_gw, 1420, 540, 780]], swim=SWIM_L)
tr('spino_side', t_d2 - 0.05, t_gw - 0.05, [[t_d2 - 0.05, 520, 820, 760], [t_gw, 600, 820, 780]], swim=SWIM_R, emote=[[t_orca, t_gw, 'wide']])
L('ORCA POD', t_orca + 0.2, t_gw - 0.1, 1420, 870, col=WH)
bg(t_gw - 0.05, 'atlantic_deep', 'pull', xf=0)
it('icon', t_gw, t_even - 0.05, 960, 520, name='qmark', size=200)
L('GREAT WHITE?', t_gw + 0.2, t_even - 0.1, 960, 800, col=R)
bg(t_even - 0.05, 'atlantic_under', 'punch', xf=0)
tr('spino_front', t_even - 0.05, t_cant - 0.05, [[t_even - 0.05, 960, 640, 560], [t_cant, 960, 650, 660]], feather=30)
L('7-FOOT JAWS', t_jaws - 0.2, t_cant - 0.1, 450, 300, col=Y)
bg(t_cant - 0.05, 'atlantic_deep', 'still', xf=0)
tr('spino_side', t_cant - 0.05, t_tuna + 1.5, [[t_cant - 0.05, 700, 230, 560], [t_tuna + 1.5, 820, 240, 580]], swim=SWIM_R)
it('dash', t_cant + 0.1, t_tuna + 1.5, 0, 0, pts=[[720, 360], [760, 560], [800, 760]], draw=0.8, end='arrow', color=R)
it('scatter', t_cant + 0.3, t_tuna + 1.5, 1150, 860, w=900, h=260, n=24, shape='fish', spread=0.8, icon_size=60, seed=9)
L('TOO DEEP', t_cant + 0.6, t_tuna + 1.5, 1350, 520, col=R, icon='x')
L('TUNA · SQUID', t_tuna, t_tuna + 1.5, 1150, 680, col=B, size=46)
t_dehy = T('Dehydrated'); t_blue = T('blue'); t_coll = T('collapses'); t_tot2 = T('Total'); t4 = T('4'); t_beat2 = T('Beaten'); t_z3 = T('Zone 3')
bg(t_tuna + 1.5, 'atlantic_surface', 'pull', xf=0)
w_ex = next(w[0] for w in W if w[0] > t_dehy and w[2].lower().startswith('exhaust'))
w_st = next(w[0] for w in W if w[0] > t_dehy and w[2].lower().startswith('starv'))
L('DEHYDRATED', t_dehy, t_blue - 0.1, 420, 300, col=O, icon='x', size=48)
L('EXHAUSTED', w_ex, t_blue - 0.1, 960, 470, col=O, icon='x', size=48)
L('STARVING', w_st, t_blue - 0.1, 1450, 640, col=R, icon='x', size=48)
bg(t_blue - 0.05, 'atlantic_deep', 'push', xf=0.3)
BIG('A BLUE DESERT', t_blue, t_tot2 - 0.1, 960, 240, fill=B, size=100)
tr('spino_side', t_blue - 0.05, t_tot2 - 0.05, [[t_blue - 0.05, 960, 520, 820, 0], [t_coll, 960, 560, 820, 4], [t_tot2, 980, 760, 760, 22]], emote=[[t_coll, t_tot2, 'closed']])
DARK += [[round(t_blue, 2), 0.0], [round(t_tot2 - 0.1, 2), 0.45], [round(t_tot2, 2), 0.0]]
sfx(t_coll + 0.2, 'deep_hit', 0.7, dur=1.2)
page(t_tot2 - 0.05, t_z3 - 0.05, 'wood', title='ZONE 2 RESULT')
bg(t_tot2 - 0.05, 'atlantic_deep', 'still', xf=0)
L('TOTAL SURVIVAL TIME', t_tot2, t_z3 - 0.1, 470, 300, col=WH, size=46)
it('stamp', t4, t_z3 - 0.1, 470, 520, text='4 DAYS', size=120, stamp=True, srot=-5)
it('stamp', t_beat2, t_z3 - 0.1, 470, 780, text='BEATEN BY\nTHE OPEN SEA', size=60, stamp=True, srot=4)
record(t_tot2 + 0.3, t_z3 - 0.05, 2)

# ===================================================== ZONE 3: SIBERIA
t_fresh = T('Fresh'); t_pike = T('pike'); t_48 = T('first 48'); t_hunt = T('hunts'); t_then = T('Then'); t_wx = T('weather'); t_plunge = T('plunge')
page(t_z3 - 0.05, t_fresh - 0.05, 'blur', amount=18, dim=0.3)
bg(t_z3 - 0.05, 'siberia_lena', 'drift', xf=0)
it('regionmap', t_z3, t_fresh - 0.05, 960, 560, bbox=[48, 76, 95, 150], place='ZONE 3 · LENA RIVER, SIBERIA', w=860,
   pins=[{'lat': 64, 'lon': 127, 'label': 'YOU', 't': 0.5}], route=[[72.5, 126.5], [66.5, 123.5], [62, 129.7], [60, 125]], route_t=0.8, route_dur=2.0)
L('LATE AUTUMN', t_z3 + 2.6, t_fresh - 0.1, 960, 980, col=O, size=46)
bg(t_fresh - 0.05, 'siberia_lena', 'push', xf=0)
L('FRESH WATER', t_fresh, t_pike - 0.1, 420, 300, col=B, icon='check')
L('BIG RIVER CHANNELS', t_fresh + 1.2, t_pike - 0.1, 1100, 460, col=G, icon='check', size=48)
page(t_pike - 0.05, t_48 - 0.05, 'cream', title='PIKE & STURGEON')
bg(t_pike - 0.05, 'siberia_lena', 'still', xf=0)
it('stars', t_pike, t_48 - 0.05, 960, 330, n=3, of=5, title='HABITAT MATCH', size=110)
it('scatter', t_pike + 0.3, t_48 - 0.05, 960, 780, w=1200, h=300, n=40, shape='fish', spread=0.7, icon_size=56, seed=11)
bg(t_48 - 0.05, 'siberia_lena', 'panr', xf=0, z0=1.25, z1=1.35)
tr('spino_side', t_48 - 0.05, t_then - 0.05, [[t_48 - 0.05, 400, 780, 950], [t_then, 1000, 760, 980]], swim=SWIM_R)
L('48 HOURS', t_48 + 0.2, t_then - 0.1, 450, 290, col=Y)
L('HUNTING WELL', t_hunt, t_then - 0.1, 1150, 400, col=G, icon='check', size=50)
bg(t_then - 0.05, 'siberia_snow', 'punch', xf=0)
it('popup', t_wx, t_plunge - 0.05, 960, 500, head='WEATHER ALERT: -18°C', body='LENA RIVER BASIN\nHARD FREEZE TONIGHT', tone='blue', sign='!', type=0.9, w=860)
it('icon', t_wx + 0.4, t_plunge - 0.05, 400, 820, name='snow', size=150)
t_evo = T('evolved'); t_blub = T('blubber'); t_giant = T('giant'); t_rad = T('radiator'); t_d4 = T('day 4'); t_slush = T('slush')
bg(t_plunge - 0.05, 'siberia_snow', 'push', xf=0)
it('counter', t_plunge, t_evo - 0.05, 960, 420, **{'from': 5, 'to': -18}, dur=1.6, suffix='°C', size=220, fill=B)
L('BELOW FREEZING', t_plunge + 0.8, t_evo - 0.1, 960, 760, col=B)
page(t_evo - 0.05, t_giant - 0.05, 'cream', title='BUILT FOR A GREENHOUSE')
bg(t_evo - 0.05, 'cretaceous', 'still', xf=0)
it('photo', t_evo, t_giant - 0.05, 700, 560, src='cretaceous', w=760, caption='CRETACEOUS: HOT')
it('icon', t_evo + 0.3, t_giant - 0.05, 1450, 380, name='sun', size=160)
L('NO BLUBBER', t_blub, t_giant - 0.1, 1450, 720, col=R, icon='x')
page(t_giant - 0.05, t_d4 - 0.05, 'blueprint', title='HEAT LOSS')
bg(t_giant - 0.05, 'siberia_snow', 'still', xf=0)
tr('spino_side', t_giant - 0.05, t_d4 - 0.05, [[t_giant - 0.05, 960, 640, 1200], [t_d4, 960, 640, 1220]], fade_in=0.15)
it('ring', t_giant + 0.4, t_d4 - 0.1, 1030, 505, w=470, h=250, draw=0.6)
it('dash', t_giant + 1.0, t_d4 - 0.1, 0, 0, pts=[[1030, 390], [1010, 280], [1050, 190]], draw=0.8, wave=12, end='arrow', color=O)
L('SAIL = RADIATOR', t_rad - 0.4, t_d4 - 0.1, 460, 250, col=O)
t_meta = T('metabolism'); t_musc = T('muscles'); t_amb = T('ambush'); t_tot3 = T('Total'); t6 = T('6'); t_beat3 = T('Beaten'); t_z4 = T('Zone 4')
bg(t_d4 - 0.05, 'siberia_ice', 'push', xf=0)
it('cal', t_d4, t_meta - 0.05, 330, 330, word='DAY', num=4)
L('SLUSH ICE', t_slush + 0.1, t_meta - 0.1, 1100, 330, col=WH)
it('icon', t_slush + 0.5, t_meta - 0.05, 1100, 620, name='snow', size=130)
bg(t_meta - 0.05, 'siberia_ice', 'still', xf=0, z0=1.2, z1=1.25)
it('icon', t_meta, t_amb - 0.05, 420, 520, name='hourglass', size=150)
L('METABOLISM: CRAWL', t_meta + 0.2, t_amb - 0.1, 520, 300, col=O, size=48)
tr('spino_tq', t_meta - 0.05, t_tot3 - 0.05, [[t_meta - 0.05, 1250, 680, 900], [t_tot3, 1230, 700, 900, -3]], emote=[[t_musc, t_tot3, 'closed']], wob=[3, 0.3, 1])
L('MUSCLES STIFFEN', t_musc, t_tot3 - 0.1, 1250, 260, col=B)
L('TOO SLOW TO AMBUSH', t_amb - 0.2, t_tot3 - 0.1, 560, 900, col=R, icon='x', size=46)
DARK += [[round(t_meta, 2), 0.0], [round(t_tot3 - 0.1, 2), 0.35], [round(t_tot3, 2), 0.0]]
page(t_tot3 - 0.05, t_z4 - 0.05, 'wood', title='ZONE 3 RESULT')
bg(t_tot3 - 0.05, 'siberia_ice', 'still', xf=0)
L('TOTAL SURVIVAL TIME', t_tot3, t_z4 - 0.1, 470, 300, col=WH, size=46)
it('stamp', t6, t_z4 - 0.1, 470, 520, text='6 DAYS', size=120, stamp=True, srot=-5)
it('stamp', t_beat3, t_z4 - 0.1, 470, 780, text='BEATEN BY\nTHE COLD', size=64, stamp=True, srot=4, color=[60, 120, 220])
record(t_tot3 + 0.3, t_z4 - 0.05, 3)

# ===================================================== ZONE 4: TOKYO BAY
t_busy = T('busiest'); t_nut = T('Nutrient'); t_sch = T('schools'); t_zero = T('zero'); t_h12 = T('Hour 12'); t_hug = T('hugs'); t_pow = T('power')
page(t_z4 - 0.05, t_nut - 0.05, 'blur', amount=18, dim=0.3)
bg(t_z4 - 0.05, 'tokyo_bay', 'drift', xf=0)
it('regionmap', t_z4, t_nut - 0.05, 960, 540, bbox=[33.2, 37.3, 137.2, 142.4], place='ZONE 4 · TOKYO BAY', w=820,
   pins=[{'lat': 35.45, 'lon': 139.85, 'label': 'YOU', 't': 0.5}])
L('BUSIEST URBAN WATERWAY', t_busy, t_nut - 0.1, 960, 980, col=O, size=44)
bg(t_nut - 0.05, 'tokyo_bay', 'push', xf=0)
L('NUTRIENT-RICH', t_nut, t_h12 - 0.1, 420, 300, col=G, icon='check', size=48)
it('scatter', t_sch, t_h12 - 0.05, 1250, 800, w=900, h=300, n=60, shape='fish', spread=0.8, icon_size=48, seed=13)
L('SEA BASS', t_sch + 0.2, t_h12 - 0.1, 1100, 520, col=B, size=48)
L('PREDATORS: 0', t_zero, t_h12 - 0.1, 1400, 300, col=Y, icon='check', size=48)
it('stars', t_nut + 0.3, t_h12 - 0.05, 560, 560, n=4, of=5, title='HABITAT MATCH', size=80)
t_week = T('full week'); t_thr = T('thrives'); t_cont = T('container'); t_catch = T('The catch'); t_noise = T('Noise'); t_sonar = T('Sonar'); t_steel = T('steel')
bg(t_h12 - 0.05, 'tokyo_port', 'panr', xf=0)
it('watch', t_h12, t_pow - 0.05, 360, 330)
L('HOUR 12', t_h12 + 0.3, t_pow - 0.1, 700, 330, col=Y)
tr('spino_side', t_h12 - 0.05, t_week - 0.05, [[t_h12 - 0.05, 600, 900, 820], [t_week, 1200, 880, 860]], swim=SWIM_R)
L('INDUSTRIAL SEA WALLS', t_hug + 0.3, t_pow - 0.1, 1200, 560, col=WH, size=44)
L('WARM OUTFLOW = FISH', t_pow, t_week - 0.1, 1100, 560, col=O, size=48)
it('icon', t_pow + 0.3, t_week - 0.05, 560, 360, name='sun', size=130)
bg(t_week - 0.05, 'tokyo_bay', 'pull', xf=0)
it('cal', t_week, t_catch - 0.05, 330, 330, word='WEEK', num=1)
tr('spino_tq', t_week - 0.05, t_catch - 0.05, [[t_week - 0.05, 1150, 760, 820], [t_catch, 1100, 760, 840]], emote=[[t_thr, t_catch, 'sus']])
L('THRIVING', t_thr, t_catch - 0.1, 650, 620, col=G, icon='check')
page(t_catch - 0.05, t_steel + 1.5, 'sunburst')
bg(t_catch - 0.05, 'tokyo_port', 'still', xf=0)
BIG('THE CATCH', t_catch, t_steel + 1.5, 960, 300, fill=WH, size=140, stamp=True, rot=-3)
L('NOISE', t_noise, t_steel + 1.5, 450, 700, col=Y)
L('SONAR', t_sonar, t_steel + 1.5, 960, 760, col=B)
L('STEEL', t_steel, t_steel + 1.5, 1450, 700, col=WH)
t_cargo = T('cargo'); t_few = T('every few'); t_blind = T('Blinded'); t_prop2 = T('propeller'); t_son2 = T('sonar'); t_surf = T('surfaces'); t_lane = T('shipping')
t_tot4 = T('Total'); t11 = T('11'); t_beat4 = T('Beaten'); t_z5 = T('Zone 5')
bg(t_steel + 1.5, 'tokyo_bay', 'punch', xf=0)
it('prop', t_steel + 1.6, t_blind - 0.05, 960, 640, name='boat', size=760, color=[200, 60, 50])
it('counter', t_cargo, t_blind - 0.05, 960, 260, **{'from': 0, 'to': 10000}, dur=1.2, suffix=' TONS', size=110, fill=WH)
it('icon', t_few, t_blind - 0.05, 1600, 920, name='hourglass', size=130)
L('EVERY FEW MINUTES', t_few + 0.2, t_blind - 0.1, 400, 960, col=Y, size=46)
bg(t_blind - 0.05, 'amazon_murky', 'still', xf=0)
DARK += [[round(t_blind - 0.05, 2), 0.0], [round(t_blind + 0.3, 2), 0.35], [round(t_surf - 0.1, 2), 0.35], [round(t_surf, 2), 0.0]]
tr('spino_front', t_blind - 0.05, t_surf - 0.05, [[t_blind - 0.05, 1200, 640, 520], [t_surf, 1180, 640, 560]], emote=[[t_blind, t_surf, 'wide']], wob=[6, 1.6, 4])
L('BLINDED', t_blind + 0.2, t_surf - 0.1, 450, 280, col=WH)
it('popup', t_prop2, t_surf - 0.05, 560, 640, head='SONAR ALERT', body='PROPELLER NOISE\nLOW-FREQ PINGS', tone='red', sign='!', type=0.8, w=640)
SHAKES.append([round(t_son2, 2), 8, 1.0])
bg(t_surf - 0.05, 'tokyo_port', 'punch', xf=0)
tr('spino_tq', t_surf - 0.05, t_tot4 - 0.05, [[t_surf - 0.05, 1300, 900, 700], [t_lane, 1250, 820, 760], [t_tot4, 1240, 800, 760]], emote=[[t_lane, t_tot4, 'wide']])
it('prop', t_lane, t_tot4 - 0.05, 520, 760, name='boat', size=640, color=[200, 60, 50])
L('MAIN SHIPPING LANE', t_lane, t_tot4 - 0.1, 900, 300, col=R)
SHAKES.append([round(t_lane + 0.3, 2), 16, 0.5]); sfx(t_lane + 0.3, 'deep_hit', 0.7, dur=1.0)
page(t_tot4 - 0.05, t_z5 - 0.05, 'wood', title='ZONE 4 RESULT')
bg(t_tot4 - 0.05, 'tokyo_port', 'still', xf=0)
L('TOTAL SURVIVAL TIME', t_tot4, t_z5 - 0.1, 470, 300, col=WH, size=46)
it('stamp', t11, t_z5 - 0.1, 470, 520, text='11 DAYS', size=115, stamp=True, srot=-5)
it('stamp', t_beat4, t_z5 - 0.1, 470, 780, text='BEATEN BY\nHEAVY INDUSTRY', size=56, stamp=True, srot=4)
record(t_tot4 + 0.3, t_z5 - 0.05, 4)

# ===================================================== ZONE 5: AMAZON
t_amz = T('Amazon'); t_3m = T('3 million'); t_warm5 = T('warm'); t_flood = T('flooded'); t_giant5 = T('giant'); t_cat = T('catfish'); t_bull = T('bull')
page(t_z5 - 0.05, t_3m - 0.05, 'blur', amount=18, dim=0.3)
bg(t_z5 - 0.05, 'amazon_aerial', 'drift', xf=0)
it('regionmap', t_z5, t_3m - 0.05, 960, 560, bbox=[-20, 8, -82, -42], place='ZONE 5 · AMAZON BASIN', w=820,
   pins=[{'lat': -3.1, 'lon': -60.0, 'label': 'YOU', 't': 0.4}], zones=[{'lat': -5, 'lon': -62, 'km': 1300, 'color': [90, 200, 110]}])
bg(t_3m - 0.05, 'amazon_aerial', 'push', xf=0)
it('counter', t_3m, t_flood - 0.05, 960, 300, **{'from': 0, 'to': 3000000}, dur=1.6, suffix=' SQ MI', size=110, fill=G)
L('WARM', t_warm5, t_flood - 0.1, 450, 640, col=O, icon='check', size=48)
L('MUDDY', t_warm5 + 0.5, t_flood - 0.1, 960, 760, col=[200, 160, 110], icon='check', size=48)
L('CONNECTED', t_warm5 + 1.0, t_flood - 0.1, 1450, 640, col=B, icon='check', size=48)
bg(t_flood - 0.05, 'amazon_murky', 'push', xf=0)
L('FLOODED FORESTS', t_flood, t_giant5 - 0.1, 960, 260, col=G)
page(t_giant5 - 0.05, t_bull + 1.3, 'cream', title='GIANT FRESHWATER PREY')
bg(t_giant5 - 0.05, 'amazon_river', 'still', xf=0)
w_ara = next(w[0] for w in W if w[0] > t_giant5 + 0.5 and w[2].lower().startswith('aero'))
w_cai = next(w[0] for w in W if w[0] > t_cat and w[2].lower().startswith('caim'))
it('prop', w_ara, t_bull + 1.3, 450, 450, name='fish', size=380, color=[200, 110, 70]); L('ARAPAIMA', w_ara + 0.1, t_bull + 1.3, 450, 620, col=O, size=44)
it('prop', t_cat, t_bull + 1.3, 1450, 450, name='fish', size=340, color=[150, 140, 120]); L('GIANT CATFISH', t_cat + 0.1, t_bull + 1.3, 1450, 620, col=WH, size=44)
tr('gator_cut', w_cai - 0.05, t_bull + 1.3, [[w_cai - 0.05, 560, 860, 520], [t_bull + 1.3, 580, 860, 520]]); L('CAIMANS', w_cai + 0.1, t_bull + 1.3, 560, 990, col=G, size=44)
it('prop', t_bull, t_bull + 1.3, 1400, 860, name='fish', size=360, color=[120, 140, 160]); L('BULL SHARKS', t_bull + 0.1, t_bull + 1.3, 1400, 1000, col=B, size=44)
t_m1 = T('Month 1'); t_home = T('practically'); t_wt = T('water temperature'); t_sn5 = T('snout'); t_zv = T('zero'); t_vast = T('vast'); t_300b = T('300')
bg(t_bull + 1.3, 'amazon_river', 'push', xf=0)
it('cal', t_m1, t_wt - 0.05, 330, 330, word='MONTH', num=1)
tr('spino_side', t_bull + 1.3, t_wt - 0.05, [[t_bull + 1.3, 500, 820, 1000], [t_wt, 1050, 800, 1050]], swim=SWIM_R)
it('stars', t_home, t_wt - 0.05, 1200, 320, n=5, of=5, title='HABITAT MATCH', size=90)
page(t_wt - 0.05, t_sn5 - 0.05, 'cream', title='WATER TEMPERATURE')
bg(t_wt - 0.05, 'amazon_river', 'still', xf=0)
it('photo', t_wt, t_sn5 - 0.05, 560, 560, src='cretaceous', w=640, caption='CRETACEOUS AFRICA', rot=-3)
it('photo', t_wt + 0.4, t_sn5 - 0.05, 1360, 560, src='amazon_river', w=640, caption='AMAZON TODAY', rot=3)
BIG('=', t_wt + 0.9, t_sn5 - 0.05, 960, 900, fill=G, size=160, stamp=True)
bg(t_sn5 - 0.05, 'amazon_murky', 'push', xf=0)
tr('spino_tq', t_sn5 - 0.05, t_vast - 0.05, [[t_sn5 - 0.05, 1250, 560, 1700], [t_vast, 1200, 560, 1760]], feather=40)
it('ring', t_sn5 + 0.2, t_vast - 0.1, 545, 590, w=430, h=200, draw=0.5)
L('ZERO VISIBILITY', t_zv, t_vast - 0.1, 480, 280, col=B)
L('SNOUT SENSORS WIN', t_zv + 1.0, t_vast - 0.1, 600, 920, col=G, icon='check', size=46)
t_what = T('What about'); t_poach = T('Poachers'); t_7t = T('7 ton'); t_rem = T('remote'); t_cargo5 = T('cargo'); t_only = T('only real'); t_dis = T('disease'); t_mil = T('military'); t_port = T('port')
bg(t_vast - 0.05, 'amazon_aerial', 'panl', xf=0)
L('NEVER RUNS OUT OF TERRITORY', t_vast + 0.2, t_what - 0.1, 960, 260, col=G, size=46)
it('counter', t_300b - 0.1, t_what - 0.05, 960, 620, **{'from': 0, 'to': 300}, dur=1.0, suffix=' KG / DAY', size=110, fill=Y)
L('ON THE MENU', t_300b + 0.5, t_what - 0.1, 960, 820, col=Y, icon='check', size=46)
page(t_what - 0.05, t_poach - 0.05, 'sunburst')
bg(t_what - 0.05, 'amazon_river', 'still', xf=0)
BIG('MODERN\nTHREATS?', t_what, t_poach - 0.05, 960, 540, fill=WH, size=120, stamp=True)
page(t_poach - 0.05, t_rem - 0.05, 'cream', kind='horizon', sky=[206, 232, 248], ground=[120, 170, 100], y=0.66, wave=7)
bg(t_poach - 0.05, 'amazon_river', 'still', xf=0)
it('prop', t_poach, t_rem - 0.05, 520, 700, name='person', size=240, hat='cap')
L('POACHERS', t_poach + 0.2, t_rem - 0.1, 520, 300, col=O, icon='x', size=46)
tr('spino_side', t_poach - 0.05, t_rem - 0.05, [[t_poach - 0.05, 1250, 610, 900], [t_rem, 1270, 610, 920]], swim=SWIM_R)
L('7 TONS · ARMORED', t_7t, t_rem - 0.1, 1250, 330, col=Y, size=46)
bg(t_rem - 0.05, 'amazon_aerial', 'push', xf=0)
L('REMOTE TRIBUTARIES', t_rem + 0.2, t_only - 0.1, 960, 260, col=G)
it('prop', t_cargo5, t_only - 0.05, 1350, 760, name='boat', size=420)
L('FAR FROM SHIPS', t_cargo5 + 0.2, t_only - 0.1, 1350, 560, col=B, icon='check', size=44)
bg(t_only - 0.05, 'amazon_river', 'drift', xf=0)
tr('spino_side', t_only - 0.05, t_port + 0.8, [[t_only - 0.05, 700, 830, 760], [t_port + 0.8, 1150, 820, 780]], swim=SWIM_R)
it('icon', t_only + 0.6, t_port + 0.8, 420, 420, name='hourglass', size=150); L('OLD AGE', t_only + 0.8, t_port + 0.8, 420, 590, col=WH, size=46)
L('DISEASE', t_dis, t_port + 0.8, 960, 620, col=P, size=46)
it('prop', t_mil, t_port + 0.8, 1450, 430, name='tank', size=360); L('MILITARY', t_mil + 0.2, t_port + 0.8, 1450, 620, col=R, size=46)
L('...IF IT NEARS A PORT CITY', t_port - 0.3, t_port + 0.8, 960, 200, col=Y, size=44)
t_tot5 = T('Total'); t_yrs = T('Years'); t_cnt = T('counting'); t_5e = T('5 ecosystems')
page(t_port + 0.8, t_5e - 0.05, 'wood', title='ZONE 5 RESULT')
bg(t_port + 0.8, 'amazon_river', 'still', xf=0)
L('TOTAL SURVIVAL TIME', t_tot5, t_5e - 0.1, 470, 300, col=WH, size=46)
it('stamp', t_yrs, t_5e - 0.1, 470, 520, text='YEARS', size=130, stamp=True, srot=-5, color=[40, 160, 70])
it('stamp', t_cnt, t_5e - 0.1, 470, 780, text='AND COUNTING', size=64, stamp=True, srot=4, color=[40, 160, 70])
record(t_port + 1.0, t_5e - 0.05, 5)

# ===================================================== FINALE
t_open = T('Open'); t_sib = T('Siberia'); t_tok = T('Tokyo'); t_evg = T('Everglades'); t_drp = T('Drops'); t_how = T('however'); t_tw = T("today's"); t_hm = T('home')
page(t_5e - 0.05, t_open - 0.05, 'space')
bg(t_5e - 0.05, 'atlantic_deep', 'still', xf=0)
it('globe', t_5e - 0.05, t_open - 0.05, 960, 580, size=740, lat0=20, lon0=-20, spin=40,
   pins=[{'lat': a, 'lon': b, 't': 0.1 * i, 'label': n} for i, (a, b, n) in enumerate(Z)])
BIG('5 ECOSYSTEMS TESTED', t_5e + 0.2, t_open - 0.05, 960, 120, size=76)
for t0, t1, key, txt in [(t_open, t_sib, 'atlantic_surface', 'OCEAN: 4 DAYS'), (t_sib, t_tok, 'siberia_ice', 'SIBERIA: 6 DAYS'),
                         (t_tok, t_evg, 'tokyo_port', 'TOKYO: 11 DAYS'), (t_evg, t_drp, 'glades_dry', 'EVERGLADES: 24 DAYS')]:
    bg(t0 - 0.05, key, 'punch', xf=0)
    BIG(txt, t0 + 0.15, t1 - 0.1, 960, 540, fill=Y, size=110, stamp=True, rot=-3)
page(t_drp - 0.05, t_tw - 0.05, 'wood', title='FINAL RANKING')
bg(t_drp - 0.05, 'amazon_river', 'still', xf=0)
rank = [ROWS[4], ROWS[0], ROWS[3], ROWS[2], ROWS[1]]
it('table', t_drp, t_tw - 0.05, 960, 560, title='FINAL RANKING', cols=['ZONE', 'TIME', 'BEATEN BY'], rows=[[f'{i + 1}. ' + r[0]] + r[1:] for i, r in enumerate(rank)],
   empty=0, hl=0, reveal=0.3, icons=ICONS, w=820, row_h=62)
bg(t_tw - 0.05, 'amazon_river', 'push', xf=0.4)
tr('spino_side', t_tw - 0.05, DUR, [[t_tw - 0.05, 700, 800, 1000], [DUR, 1150, 790, 1040]], swim=SWIM_R, fade_out=0.6)
bg(t_hm - 0.2, 'cretaceous', 'push', xf=1.0)
BIG('HOME.', t_hm, DUR, 960, 240, fill=G, size=120)
DARK += [[round(t_tw, 2), 0.0], [DUR - 0.8, 0.0], [DUR, 0.6]]

# ===================================================== HUD (5 zone clocks, simulated minutes)
D = 1440
HUD = [
    dict(name='ZONE 1 · EVERGLADES', **{'in': t_z1 + 0.2}, out=t_z2 - 0.4, red_at=t_caught,
         keys=[[t_z1 + 0.2, 0], [t_h1, 60], [t_d3, 3 * D], [t_within, 21 * D], [t_24 if False else t24, 24 * D]]),
    dict(name='ZONE 2 · ATLANTIC', **{'in': t_z2 + 0.2}, out=t_z3 - 0.4, red_at=t4,
         keys=[[t_z2 + 0.2, 0], [t_h6, 360], [t_d2, 2 * D], [t_coll, 3.9 * D], [t4, 4 * D]]),
    dict(name='ZONE 3 · SIBERIA', **{'in': t_z3 + 0.2}, out=t_z4 - 0.4, red_at=t6,
         keys=[[t_z3 + 0.2, 0], [t_48, 48 * 60], [t_wx, 2.5 * D], [t_d4, 4 * D], [t_tot3, 5.9 * D], [t6, 6 * D]]),
    dict(name='ZONE 4 · TOKYO BAY', **{'in': t_z4 + 0.2}, out=t_z5 - 0.4, red_at=t11,
         keys=[[t_z4 + 0.2, 0], [t_h12, 720], [t_week, 7 * D], [t_blind, 9 * D], [t_tot4, 10.9 * D], [t11, 11 * D]]),
    dict(name='ZONE 5 · AMAZON', **{'in': t_z5 + 0.2}, out=t_5e - 0.3, red_at=99999,
         keys=[[t_z5 + 0.2, 0], [t_m1, 30 * D], [t_tot5, 400 * D], [t_5e, 1100 * D]]),
]
for h in HUD:
    for k in ('in', 'out', 'red_at'): h[k] = round(h[k], 2)
    h['keys'] = [[round(a, 2), round(b)] for a, b in h['keys']]
    h['keys'].append([DUR + 1, h['keys'][-1][1]])

# backgrounds: t1 = next start
BGS.sort(key=lambda b: b['t0'])
for i, b in enumerate(BGS): b['t1'] = BGS[i + 1]['t0'] if i + 1 < len(BGS) else DUR
for b in BGS:
    if b['style'] == 'still' and 'z0' not in b: b.update(z0=1.02, z1=1.06)
DARK.sort(key=lambda d: d[0])


# ===================================================== MUSIC (one track per environment, dB keys per situation)
MUSIC = {
    'dir': '../music', 'level_db': -12, 'duck_db': -7,   # level relative to the voice; extra dip while he talks 'xfade': 1.5, 'release': 0.45,
    'sections': [
        dict(t0=0, t1=t_z1, file='intro_epic_games', start=10),
        dict(t0=t_z1, t1=t_z2, file='glades_secret_garden', start=2),
        dict(t0=t_z2, t1=t_z3, file='atlantic_fallen', start=2),
        dict(t0=t_z3, t1=t_z4, file='siberia_echoes', start=16),
        dict(t0=t_z4, t1=t_z5, file='tokyo_masking_the_masters', start=16),
        dict(t0=t_z5, t1=t_5e, file='amazon_forest_walk', start=15),
        dict(t0=t_5e, t1=DUR, file='finale_dreaming_big', start=68, fade_out=3.0),
    ],
    'keys': [
        [0, 2], [t_brk, 5], [t_z1 - 0.3, 5], [t_z1 + 1.5, 0],                       # cold open, swell into zone 1
        [t_4m, 2], [t_back, 3], [t_nomod, 0], [t_so, -3], [t_nf, 0],                # gator standoff, "how long?" dip
        [t_forc, 1], [t_tot1 - 0.4, 1], [t_tot1, -9], [t24 - 0.05, -13], [t24 + 0.12, 2], [t_z2 - 0.4, 2],   # verdict: pull back, hit on "24 days"
        [t_z2 + 1.5, 0], [t_h6, 1], [t_d2, 3], [t_even, 1], [t_dehy, 0], [t_coll, -4],
        [t_tot2, -10], [t4 - 0.05, -14], [t4 + 0.12, 1], [t_z3 - 0.4, 1],
        [t_z3 + 1.5, 0], [t_then - 0.1, 0], [t_then + 0.3, 3], [t_evo, 0], [t_d4, 1], [t_meta, -2],     # weather alert hits
        [t_tot3, -10], [t6 - 0.05, -14], [t6 + 0.12, 1], [t_z4 - 0.4, 1],
        [t_z4 + 1.5, 0], [t_week, 1], [t_catch - 0.3, 2], [t_catch - 0.05, -32], [t_steel + 0.6, -32], [t_steel + 0.9, 3],   # "The catch? Noise. Sonar. And steel." in near-silence
        [t_blind, 2], [t_surf, 4], [t_tot4 - 0.1, 3], [t_tot4, -10], [t11 - 0.05, -14], [t11 + 0.12, 1], [t_z5 - 0.4, 1],
        [t_z5 + 1.5, 1], [t_home, 3], [t_what - 0.2, 2], [t_what, -3], [t_poach, 0], [t_only, 1],
        [t_tot5, -6], [t_yrs - 0.05, -8], [t_yrs + 0.12, 4], [t_5e - 0.3, 4],                        # Amazon: warm swell on "YEARS"
        [t_5e, 3], [t_tw, 5], [DUR, 5],
    ],
}

plan = {
    'meta': {'title': 'Spinosaurus: 5-Ecosystem Gauntlet', 'voiceover': 'voiceover.mp3', 'workdir': 'work', 'bubbles': [0, 0],
             'title_lines': [], 'title_end': 0.1, 'auto_pops': True, 'ambience': 0.0, 'sfx_gain': 0.45},
    'backgrounds': {k: f'img/bg_{k}.jpg' for k in ['cretaceous', 'amazon_river', 'amazon_aerial', 'amazon_murky', 'glades_canal', 'glades_aerial', 'glades_swamp',
                                                   'glades_underwater', 'glades_dry', 'atlantic_surface', 'atlantic_under', 'atlantic_deep', 'siberia_lena',
                                                   'siberia_snow', 'siberia_ice', 'tokyo_bay', 'tokyo_port']},
    'cutouts': {
        'spino_side': {'src': 'img/spino_side.jpg', 'eyes': [[1103, 115, 17, 0.4, 0.05]]},
        'spino_side_f': {'flip_of': 'spino_side'},
        'spino_front': {'src': 'img/spino_front.jpg', 'eyes': [[137, 258, 16, 0.1, 0.1], [255, 258, 16, -0.1, 0.1]]},
        'spino_tq': {'src': 'img/spino_tq.jpg', 'eyes': [[225, 270, 19, -0.35, 0.05]]},
        'gator_cut': {'src': 'img/gator_cut.jpg', 'eyes': [[190, 75, 15, -0.4, 0.05]]},
        'gator_f': {'flip_of': 'gator_cut'},
        'orca_cut': {'src': 'img/orca_cut.jpg', 'eyes': [[110, 262, 12, -0.4, 0.0]]},
    },
    'bg': BGS, 'dark': DARK, 'hud': HUD, 'items': ITEMS, 'pages': PAGES, 'tracks': TRACKS, 'shakes': SHAKES,
    'sfx': SFX,
    'music': MUSIC,
}
json.dump(plan, open('plan.json', 'w'), indent=1)
print('bg segments', len(BGS), 'pages', len(PAGES), 'items', len(ITEMS), 'tracks', len(TRACKS))
