"""Builds plan.json for "How Many Lions Would It Take to Kill a T. rex?" (MIX look).
Every time comes from the word-level transcript (words.json) via T(phrase), which searches forward from the previous
match, so calls must stay in narration order."""
import json, sys
sys.path.insert(0, '.')
from wt import T, W

DUR = 224.38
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
def CNT(t0, t1, x, y, to, frm=0, suffix='', fill=Y, size=120, dur=0.9, **kw):
    return it('counter', t0, t1, x, y, **{'from': frm, 'to': to, 'dur': dur, 'suffix': suffix, 'fill': fill, 'size': size}, **kw)
def tr(c, t0, t1, keys, **kw):
    d = dict(c=c, t0=round(t0, 2), t1=round(t1, 2), keys=[[round(k[0], 2)] + list(k[1:]) for k in keys]); d.setdefault('fade_in', 0.2); d.setdefault('fade_out', 0.2)
    d.update(kw); TRACKS.append(d); return d
def sfx(t, f, gain=0.8, **kw): SFX.append(dict(kind='file', file=f, t=round(t, 2), gain=gain, **kw))
def shake(t, amp=14, dur=0.35): SHAKES.append([round(t, 2), amp, dur])

# cutout height/width ratios (keyed sizes) so creatures stand on a ground line
RAT = {'rex_side': 444 / 936, 'rex_front': 883 / 686, 'rex_roar': 812 / 912, 'rex_bite': 554 / 930, 'rex_wounded': 420 / 930,
       'lion_m': 814 / 870, 'lion_c': 712 / 867, 'lion_leap': 728 / 948, 'pride': 478 / 962}
def gy(c, w, ground=950):
    return round(ground - w * RAT[c.replace('_f', '')] / 2)
WALK = [5, 1.4, 1.2]
RUN = [9, 2.6, 2.0]

# Battle Record rows
ROWS = [['1 LION', '10 SEC', 'T. REX WINS'], ['5 LIONS', '2 MIN', 'T. REX WINS'], ['10 LIONS', '5 MIN', 'T. REX WINS'],
        ['20 LIONS', '10 MIN', 'T. REX WINS'], ['30 LIONS', '20 MIN', 'LIONS WIN']]
def record(t0, t1, n, x=1360, y=560, reveal=0.3, title='BATTLE RECORD'):
    it('table', t0, t1, x, y, title=title, cols=['LIONS SENT', 'FIGHT', 'RESULT'], rows=ROWS[:n], empty=5 - n, hl=n - 1,
       reveal=reveal, icons=['lion_m'] * n, w=780, row_h=62)
def round_card(t0, t1, n, lions, t_l, fill=WH):
    page(t0, t1, 'sunburst')
    BIG(f'ROUND {n}', t0 + 0.1, t1, 960, 380, fill=fill, size=170, stamp=True)
    L(lions, t_l, t1, 960, 640, col=Y, size=80)
    sfx(t0 + 0.05, 'ding_service', 0.9)
def verdict(t0, t1, n, word='FAILED', color=R):
    page(t0, t1, 'wood')
    it('stamp', t0 + 0.15, t1, 440, 540, text=word, size=96, stamp=True, srot=-6, color=color, sfx='stamp')
    record(t0 + 0.1, t1, n)

# ===================================================== COLD OPEN
t_nine = T('nine tons'); t_skull = T('a skull'); t_bite = T('and a bite'); t_crush = T('crush'); t_other = T('On the other')
bg(0, 'savanna_sunset', 'push', xf=0, z0=1.05, z1=1.2)
tr('rex_roar', 0, t_skull - 0.05, [[0, 1150, gy('rex_roar', 900), 700], [0.35, 1150, gy('rex_roar', 900), 900], [t_skull, 1120, gy('rex_roar', 960), 960]], fade_in=0.1)
sfx(0.05, 'deep_hit', 0.9); shake(0.1, 10, 0.5)
L('T. REX', 0.3, t_nine - 0.1, 480, 300, col=Y, size=70)
BIG('9 TONS', t_nine, t_skull - 0.1, 480, 470, fill=WH, size=130, stamp=True)
bg(t_skull - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_front', t_skull - 0.05, t_bite - 0.05, [[t_skull - 0.05, 960, 1050, 1500], [t_bite, 960, 1000, 1600]], feather=40)
L('SKULL = BATHTUB SIZE', t_skull + 0.6, t_bite - 0.1, 960, 150, col=Y, size=52)
page(t_bite - 0.05, t_other - 0.05, 'cream')
it('prop', t_bite, t_other - 0.05, 1350, 700, name='car', size=520)
tr('rex_bite_f', t_bite - 0.05, t_other - 0.05, [[t_bite - 0.05, 450, 560, 820], [t_crush - 0.1, 560, 580, 860], [t_crush + 0.15, 760, 600, 900]])
shake(t_crush, 18, 0.4); sfx(t_crush, 'punch', 1.0); sfx(t_crush + 0.05, 'impact', 0.7)
BIG('CRUSH!', t_crush + 0.05, t_other - 0.05, 1350, 380, fill=R, size=130, stamp=True, rot=-6)
t_lions = T('lions'); t_hunter = T('Earths'); t_team = T('work as a team'); t_never = T('never'); t_take = T('take down'); t_four = T('four times')
bg(t_other - 0.05, 'savanna_day', 'push', xf=0)
tr('lion_m', t_other - 0.05, t_team - 0.05, [[t_other - 0.05, 1700, gy('lion_m', 720), 720], [t_team, 1250, gy('lion_m', 720), 720]], wob=WALK)
L('LIONS', t_lions, t_team - 0.1, 520, 300, col=Y, size=80)
L("EARTH'S MOST FAMOUS HUNTER", t_hunter, t_team - 0.1, 560, 470, col=O, size=44)
bg(t_team - 0.05, 'savanna_dust', 'punch', xf=0)
tr('pride', t_team - 0.05, t_take - 0.05, [[t_team - 0.05, 400, gy('pride', 1300, 980), 1300], [t_take, 1150, gy('pride', 1300, 980), 1300]], wob=RUN, streaks=True)
L('TEAMWORK', t_team + 0.4, t_take - 0.1, 430, 230, col=G, icon='check')
L('NEVER GIVE UP', t_never, t_take - 0.1, 1180, 230, col=Y, icon='check')
t_q = T('So were'); t_how = T('How many lions'); t_keep = T("We'll keep"); t_fall = T('falls')
page(t_take - 0.05, t_q - 0.05, 'cream', title='LIONS TAKE DOWN...')
tr('lion_m_f', t_take, t_q - 0.05, [[t_take, 520, gy('lion_m', 330, 820), 330], [t_q, 540, gy('lion_m', 330, 820), 330]])
it('icon', t_four - 0.1, t_q - 0.05, 1350, 360, name='excl', size=110)
BIG('4× THEIR\nOWN SIZE', t_four, t_q - 0.05, 1350, 600, fill=O, size=110, stamp=True)
bg(t_q - 0.05, 'savanna_storm', 'still', xf=0)
page(t_q - 0.05, t_how - 0.05, 'blur', amount=16, dim=0.35)
BIG('ONE SIMPLE\nQUESTION', t_q + 0.2, t_how - 0.05, 960, 540, fill=WH, size=120)
sfx(t_q + 0.2, 'suspense', 0.5, dur=2.0)
tr('rex_roar', t_how - 0.05, t_keep - 0.05, [[t_how - 0.05, 1420, gy('rex_roar', 820), 820], [t_keep, 1400, gy('rex_roar', 860), 860]])
tr('pride', t_how - 0.05, t_keep - 0.05, [[t_how - 0.05, 300, gy('pride', 950), 950], [t_keep, 560, gy('pride', 950), 950]], wob=RUN)
BIG('HOW MANY LIONS\nTO KILL A T. REX?', t_how, t_keep - 0.05, 900, 230, fill=Y, size=92, stamp=True)
bg(t_keep - 0.05, 'savanna_day', 'punch', xf=0)
CNT(t_keep, t_fall + 0.7, 960, 480, 30, frm=1, suffix=' LIONS', size=170, dur=1.2)
L('...UNTIL IT FALLS', t_fall - 0.1, t_fall + 0.7, 960, 720, col=R, size=60)

# ===================================================== TALE OF THE TAPE
t_tape = T('the tail of the tape'); t_rex = T('T Rex weighed'); t_its = T('Its bite hit'); t_35 = T('35'); t_str = T('strongest')
t_male = T('A male lion'); t_190 = T('190'); t_45 = T("That's 45"); t_its2 = T('Its bite is'); t_9x = T('nearly nine')
t_but = T('But lions have'); t_speed = T('Speed'); t_num = T('numbers'); t_80l = T('A lion can'); t_80 = T('80'); t_trex2 = T('T Rex topped'); t_25 = T('25')
t_r1 = T('Round one')
page(t_tape - 0.6, t_rex - 0.05, 'wood', title='TALE OF THE TAPE')
bg(t_tape - 0.6, 'savanna_dust', 'still', xf=0)
tr('rex_front', t_tape - 0.5, t_rex - 0.05, [[t_tape - 0.5, 560, 640, 380], [t_tape, 560, 640, 470]])
tr('lion_c', t_tape - 0.4, t_rex - 0.05, [[t_tape - 0.4, 1360, 640, 520], [t_tape, 1360, 650, 600]])
BIG('VS', t_tape - 0.2, t_rex - 0.05, 960, 640, fill=R, size=150, stamp=True)
page(t_rex - 0.05, t_its - 0.05, 'blueprint', kind='scale', cut='rex_side', width=1300, y=500, label='12 METERS · 9 TONS', title='T. REX')
bg(t_its - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_bite', t_its - 0.05, t_male - 0.05, [[t_its - 0.05, 1250, 600, 1050], [t_male, 1180, 600, 1100]])
CNT(t_its + 0.4, t_male - 0.05, 470, 300, 35000, suffix=' N', size=120, dur=1.2)
it('ring', t_35 + 0.4, t_male - 0.05, 870, 680, w=380, h=320, draw=0.5)
shake(t_35 + 0.7, 12, 0.35); sfx(t_35 + 0.7, 'deep_hit', 0.7)
L('STRONGEST LAND\nBITE EVER', t_str, t_male - 0.1, 470, 520, col=R, size=50)
bg(t_male - 0.05, 'savanna_day', 'still', xf=0)
tr('lion_m', t_male - 0.05, t_45 - 0.05, [[t_male - 0.05, 1450, gy('lion_m', 760), 760], [t_45, 1300, gy('lion_m', 760), 760]], wob=WALK)
L('MALE LION', t_male + 0.1, t_45 - 0.1, 500, 300, col=Y)
CNT(t_male + 0.4, t_45 - 0.05, 500, 500, 190, suffix=' KG', size=120)
page(t_45 - 0.05, t_its2 - 0.05, 'cream', title='WEIGHT')
tr('rex_side', t_45, t_its2 - 0.05, [[t_45, 560, 560, 820], [t_its2, 580, 560, 820]])
BIG('=', t_45 + 0.2, t_its2 - 0.05, 1060, 560, fill=WH, size=150)
CNT(t_45 + 0.1, t_its2 - 0.05, 1450, 470, 45, frm=1, suffix=' LIONS', size=110, dur=1.0)
tr('lion_m_f', t_45 + 0.3, t_its2 - 0.05, [[t_45 + 0.3, 1450, 720, 300]])
page(t_its2 - 0.05, t_but - 0.05, 'cream', title='BITE FORCE', kind='bars',
     bars=[{'name': 'T. REX', 'value': 35000, 'unit': 'N', 'cut': 'rex_side', 'color': R}, {'name': 'LION', 'value': 4000, 'unit': 'N', 'cut': 'lion_m', 'color': Y}])
it('stamp', t_9x, t_but - 0.05, 1450, 860, text='9× WEAKER', size=90, stamp=True, srot=-5, sfx='stamp')
bg(t_but - 0.05, 'savanna_dust', 'punch', xf=0)
tr('pride', t_but - 0.05, t_80l - 0.05, [[t_but - 0.05, 500, gy('pride', 1200, 980), 1200], [t_80l, 1200, gy('pride', 1200, 980), 1200]], wob=RUN, streaks=True)
L('2 ADVANTAGES', t_but + 0.4, t_speed - 0.1, 960, 230, col=G, size=60)
L('SPEED', t_speed, t_80l - 0.1, 620, 230, col=Y, icon='check', size=64)
L('NUMBERS', t_num - 0.3, t_80l - 0.1, 1200, 230, col=Y, icon='check', size=64)
bg(t_80l - 0.05, 'savanna_day', 'panr', xf=0)
tr('lion_c', t_80l - 0.05, t_trex2 - 0.05, [[t_80l - 0.05, 1150, 640, 420], [t_trex2, 1150, 600, 900]], wob=RUN, streaks=True)
CNT(t_80l + 0.2, t_trex2 - 0.05, 470, 300, 80, suffix=' KM/H', size=120)
page(t_trex2 - 0.05, t_r1 - 0.05, 'cream', title='TOP SPEED')
tr('rex_side_f', t_trex2, t_r1 - 0.05, [[t_trex2, 480, 640, 700], [t_r1, 640, 640, 700]], wob=WALK)
CNT(t_trex2 + 0.3, t_r1 - 0.05, 1420, 480, 25, suffix=' KM/H', fill=R, size=120)
L('LION: 80 KM/H', t_25 + 0.2, t_r1 - 0.05, 1420, 700, col=G, size=46)

# ===================================================== ROUND 1 (1 lion)
t_1l = T('a single lion'); t_circ = T('It circles'); t_open = T('opening'); t_isnt = T("there isn't"); t_chase = T('The T Rex'); t_step = T('One step')
t_lunge = T('one lunge'); t_bite1 = T('one bite'); t_bones = T('Lion bones'); t_surv = T('survive'); t_fight = T('The fight lasts'); t_10s = T('10 seconds')
t_noch = T('One lion no chance'); t_r2 = T('Round two')
round_card(t_r1 - 0.05, t_circ - 0.05, 1, '1 LION', t_1l)
bg(t_circ - 0.05, 'savanna_aerial', 'still', xf=0, z0=1.0, z1=1.05)
it('ring', t_circ, t_chase - 0.05, 960, 560, w=240, h=240, draw=0.4, color=R)
L('T. REX', t_circ + 0.1, t_chase - 0.05, 960, 420, col=R, size=40)
it('dash', t_circ + 0.1, t_chase - 0.05, 0, 0, pts=[[1360, 560], [1240, 780], [960, 860], [680, 780], [560, 560], [680, 340], [960, 270], [1180, 330]], draw=2.0, end='arrow', color=Y)
L('LOOKING FOR AN OPENING', t_open - 0.3, t_chase - 0.05, 700, 180, col=Y, size=44)
L('NO OPENING', t_isnt, t_chase - 0.05, 960, 960, col=R, icon='x', size=54)
bg(t_chase - 0.05, 'savanna_day', 'still', xf=0)
tr('rex_side', t_chase - 0.05, t_step - 0.05, [[t_chase - 0.05, 1260, gy('rex_side', 1050), 1050]], emote=[[t_chase, t_step, 'sus']])
tr('lion_m_f', t_chase - 0.05, t_step - 0.05, [[t_chase - 0.05, 300, gy('lion_m', 420), 420], [t_step, 420, gy('lion_m', 420), 420]], wob=WALK)
L("DOESN'T EVEN CHASE", t_chase + 0.4, t_step - 0.1, 620, 230, col=WH)
bg(t_step - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_front', t_step - 0.05, t_lunge - 0.05, [[t_step - 0.05, 960, 720, 520], [t_lunge, 960, 760, 640]])
L('STEP', t_step + 0.05, t_lunge - 0.05, 560, 260, col=Y, size=64)
bg(t_lunge - 0.05, 'savanna_day', 'punch', xf=0)
tr('rex_bite', t_lunge - 0.05, t_bones - 0.05, [[t_lunge - 0.05, 1350, 600, 900], [t_bite1, 1050, 620, 1150], [t_bones, 1020, 620, 1180]])
L('LUNGE', t_lunge + 0.05, t_bite1 - 0.05, 1300, 230, col=O, size=64)
shake(t_bite1 + 0.15, 18, 0.4); sfx(t_bite1 + 0.15, 'punch', 1.0)
BIG('BITE!', t_bite1 + 0.15, t_bones - 0.05, 1350, 260, fill=R, size=140, stamp=True, rot=-6)
page(t_bones - 0.05, t_fight - 0.05, 'cream')
L('LION BONES', t_bones, t_fight - 0.05, 960, 300, col=WH, size=60)
CNT(t_bones + 0.6, t_fight - 0.05, 960, 540, 35000, suffix=' N', fill=R, size=130, dur=0.8)
L("DON'T SURVIVE", t_surv, t_fight - 0.05, 960, 780, col=R, icon='x', size=56)
bg(t_fight - 0.05, 'savanna_dust', 'still', xf=0)
it('watch', t_fight, t_noch - 0.05, 560, 560)
BIG('UNDER\n10 SECONDS', t_10s - 0.2, t_noch - 0.05, 1200, 540, fill=Y, size=120, stamp=True)
verdict(t_noch - 0.05, t_r2 - 0.05, 1, 'NO CHANCE')

# ===================================================== ROUND 2 (5 lions)
t_5l = T('five lions'); t_now = T('Now it gets'); t_head = T("Lions don't attack"); t_split = T('They split'); t_two = T('Two go'); t_three = T('three circle')
t_land = T('They land'); t_hide = T('thick hide'); t_tail = T('Meanwhile'); t_club = T('club'); t_thrown = T('One lion is thrown'); t_10m = T('10 meters')
t_jaws = T('Another is caught'); t_within = T('Within two'); t_3down = T('three lions'); t_rest = T('The rest'); t_bleed = T('The T Rex is bleeding'); t_bl = T('bleeding')
t_stand = T('standing'); t_5f = T('Five lions failed'); t_r3 = T('Round three')
round_card(t_r2 - 0.05, t_now - 0.05, 2, '5 LIONS', t_5l)
bg(t_now - 0.05, 'savanna_day', 'push', xf=0)
tr('rex_side', t_now - 0.05, t_head - 0.05, [[t_now - 0.05, 1420, gy('rex_side', 1000), 1000]])
tr('pride', t_now - 0.05, t_head - 0.05, [[t_now - 0.05, -200, gy('pride', 900), 900], [t_head, 480, gy('pride', 900), 900]], wob=RUN)
L('NOW IT GETS INTERESTING', t_now + 0.1, t_head - 0.05, 650, 230, col=Y, size=50)
bg(t_head - 0.05, 'savanna_aerial', 'still', xf=0, z0=1.0, z1=1.04)
it('ring', t_head, t_two - 0.05, 960, 560, w=240, h=240, draw=0.4, color=R)
L('T. REX', t_head + 0.1, t_two - 0.05, 960, 420, col=R, size=40)
it('dash', t_head + 0.05, t_split - 0.05, 0, 0, pts=[[300, 560], [820, 560]], draw=0.6, end='arrow', color=WH)
L('HEAD-ON', t_head + 0.2, t_split - 0.05, 420, 470, col=WH, icon='x', size=44)
for i, (a, b) in enumerate([((250, 250), (850, 450)), ((250, 870), (850, 670)), ((1700, 250), (1080, 450)), ((1700, 870), (1080, 670)), ((960, 1040), (960, 700))]):
    it('dash', t_split + 0.1 * i, t_two - 0.05, 0, 0, pts=[list(a), list(b)], draw=0.5, end='arrow', color=Y, nopop=True)
L('THEY SPLIT UP', t_split, t_two - 0.05, 700, 180, col=G, size=50)
bg(t_two - 0.05, 'savanna_dust', 'still', xf=0)
tr('rex_side', t_two - 0.05, t_land - 0.05, [[t_two - 0.05, 900, gy('rex_side', 1250), 1250]])
tr('lion_leap_f', t_two - 0.05, t_land - 0.05, [[t_two - 0.05, 1900, 760, 420], [t_two + 0.6, 1420, 760, 440]])
tr('lion_c', t_three - 0.05, t_land - 0.05, [[t_three - 0.05, 150, 880, 300], [t_land, 380, 840, 360]], wob=RUN)
L('2 → BACK LEGS', t_two + 0.1, t_land - 0.05, 1250, 260, col=Y, size=50)
L('3 → FLANKS', t_three, t_land - 0.05, 560, 260, col=O, size=50)
bg(t_land - 0.05, 'savanna_day', 'still', xf=0)
tr('rex_side', t_land - 0.05, t_tail - 0.05, [[t_land - 0.05, 980, gy('rex_side', 1300), 1300]])
tr('lion_leap_f', t_land - 0.05, t_tail - 0.05, [[t_land - 0.05, 1500, 720, 380], [t_tail, 1440, 730, 380]])
L('BITES LANDED', t_land + 0.1, t_hide - 0.05, 560, 200, col=G, icon='check')
it('ring', t_hide - 0.5, t_tail - 0.05, 1050, 600, w=520, h=300, draw=0.5)
L('THICK HIDE', t_hide - 0.3, t_tail - 0.05, 560, 340, col=O, icon='x')
bg(t_tail - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_side_f', t_tail - 0.05, t_thrown - 0.05, [[t_tail - 0.05, 1100, 600, 1250, 0], [t_club - 0.5, 1100, 600, 1250, 6], [t_club, 1110, 600, 1250, -7], [t_thrown, 1110, 600, 1250, -3]])
it('ring', t_tail + 0.6, t_thrown - 0.05, 640, 560, w=440, h=240, draw=0.5, color=R)
BIG('2-TON CLUB', t_club - 0.2, t_thrown - 0.05, 640, 250, fill=R, size=100, stamp=True)
shake(t_club, 16, 0.4); sfx(t_club, 'body_hit', 0.9)
bg(t_thrown - 0.05, 'savanna_day', 'punch', xf=0)
tr('lion_leap_f', t_thrown - 0.05, t_jaws - 0.05, [[t_thrown - 0.05, 1100, 640, 460, 0], [t_10m + 0.3, 420, 330, 330, -40], [t_jaws, 300, 300, 300, -55]], streaks=True)
it('dash', t_thrown, t_jaws - 0.05, 0, 0, pts=[[1150, 660], [800, 420], [420, 330]], draw=0.7, end='arrow', color=WH)
BIG('10 METERS!', t_10m - 0.1, t_jaws - 0.05, 1250, 300, fill=Y, size=110, stamp=True)
sfx(t_thrown + 0.2, 'boing', 0.6)
bg(t_jaws - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_bite', t_jaws - 0.05, t_within - 0.05, [[t_jaws - 0.05, 1150, 620, 1350], [t_within, 1100, 640, 1450]], feather=30)
shake(t_jaws + 0.5, 16, 0.4); sfx(t_jaws + 0.5, 'punch', 0.9)
L('CAUGHT IN THE JAWS', t_jaws + 0.4, t_within - 0.05, 1350, 950, col=R, size=50)
page(t_within - 0.05, t_rest - 0.05, 'cream')
it('watch', t_within, t_rest - 0.05, 520, 540)
L('2 MINUTES', t_within + 0.3, t_rest - 0.05, 520, 820, col=Y)
CNT(t_3down - 0.1, t_rest - 0.05, 1260, 540, 3, suffix=' DOWN', fill=R, size=150, dur=0.6)
bg(t_rest - 0.05, 'waterhole', 'still', xf=0)
tr('pride_f', t_rest - 0.05, t_bleed - 0.05, [[t_rest - 0.05, 1300, gy('pride', 800), 800], [t_bleed, 600, gy('pride', 800), 800]], wob=RUN, streaks=True)
L('THE REST RETREAT', t_rest + 0.1, t_bleed - 0.05, 960, 230, col=B)
bg(t_bleed - 0.05, 'savanna_dust', 'still', xf=0)
tr('rex_wounded', t_bleed - 0.05, t_5f - 0.05, [[t_bleed - 0.05, 1000, gy('rex_wounded', 1250), 1250]], wob=[3, 0.7, 0.6])
L('BLEEDING', t_bl, t_5f - 0.05, 470, 230, col=R)
L('STILL STANDING', t_stand, t_5f - 0.05, 1150, 230, col=G, icon='check')
verdict(t_5f - 0.05, t_r3 - 0.05, 2)

# ===================================================== ROUND 3 (10 lions)
t_10l = T('10 lions'); t_now3 = T('Now the T Rex'); t_dir = T('every direction'); t_hang = T('Lions hang'); t_drag = T('Dragging'); t_buff = T('this is how')
t_wait = T('Wait an'); t_exh = T('exhaustion'); t_bbuf = T('but a buffalo'); t_this = T('This animal'); t_every = T('Every time'); t_twist = T('twists')
t_flung = T('flung'); t_after = T('After five'); t_6 = T('six lions'); t_limp = T('The T Rex is limping'); t_lmp = T('limping'); t_notf = T('not finished')
t_10f = T('Ten lions failed'); t_r4 = T('Round four')
round_card(t_r3 - 0.05, t_now3 - 0.05, 3, '10 LIONS', t_10l)
bg(t_now3 - 0.05, 'savanna_aerial', 'still', xf=0, z0=1.0, z1=1.05)
it('ring', t_now3, t_hang - 0.05, 960, 560, w=240, h=240, draw=0.4, color=R)
L('T. REX', t_now3 + 0.1, t_hang - 0.05, 960, 420, col=R, size=40)
import math
for i in range(10):
    a = i * 2 * math.pi / 10 + 0.3
    p0 = [round(960 + 720 * math.cos(a)), round(560 + 440 * math.sin(a))]; p1 = [round(960 + 200 * math.cos(a)), round(560 + 170 * math.sin(a))]
    it('dash', t_now3 + 0.3 + 0.08 * i, t_hang - 0.05, 0, 0, pts=[p0, p1], draw=0.5, end='arrow', color=Y, nopop=True)
L("CAN'T WATCH EVERY DIRECTION", t_dir - 0.2, t_hang - 0.05, 700, 170, col=WH, size=42)
bg(t_hang - 0.05, 'savanna_dust', 'still', xf=0)
tr('rex_side', t_hang - 0.05, t_buff - 0.05, [[t_hang - 0.05, 1000, gy('rex_side', 1250), 1250, 0], [t_buff, 1000, gy('rex_side', 1250) + 30, 1250, -4]], wob=[4, 1.8, 1.0])
tr('lion_leap_f', t_hang + 0.1, t_buff - 0.05, [[t_hang + 0.1, 1650, 430, 380, 15]], wob=[6, 2.2, 3])
tr('lion_m_f', t_hang + 0.3, t_buff - 0.05, [[t_hang + 0.3, 700, gy('lion_m', 330), 330]], wob=[5, 2.4, 2])
tr('lion_c', t_hang + 0.5, t_buff - 0.05, [[t_hang + 0.5, 1180, 840, 300]], wob=[6, 2.0, 3])
L('LEGS + TAIL', t_hang + 0.4, t_buff - 0.05, 560, 200, col=Y)
L('DRAGGING IT DOWN', t_drag, t_buff - 0.05, 560, 330, col=O)
page(t_buff - 0.05, t_bbuf - 0.05, 'cream', title='THE BUFFALO METHOD')
tr('pride', t_buff, t_bbuf - 0.05, [[t_buff, 700, 560, 760], [t_bbuf, 820, 560, 760]], wob=RUN)
L('WEIGHT', t_wait, t_bbuf - 0.05, 1450, 450, col=Y, icon='check', size=56)
L('EXHAUSTION', t_exh, t_bbuf - 0.05, 1450, 620, col=Y, icon='check', size=56)
page(t_bbuf - 0.05, t_every - 0.05, 'cream', title='WEIGHT', kind='bars',
     bars=[{'name': 'BUFFALO', 'value': 800, 'unit': 'KG', 'color': O}, {'name': 'T. REX', 'value': 9000, 'unit': 'KG', 'cut': 'rex_side', 'color': R}])
it('stamp', t_this + 0.4, t_every - 0.05, 1450, 870, text='11× HEAVIER', size=84, stamp=True, srot=-4, sfx='stamp')
bg(t_every - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_side_f', t_every - 0.05, t_after - 0.05, [[t_every - 0.05, 960, 600, 1200, 0], [t_twist, 960, 600, 1200, 9], [t_twist + 0.5, 960, 600, 1200, -9], [t_flung + 0.3, 960, 600, 1200, 6], [t_after, 960, 600, 1200, 0]])
tr('lion_leap', t_every - 0.05, t_after - 0.05, [[t_every - 0.05, 1150, 520, 380, 0], [t_flung - 0.2, 1200, 500, 380, 0], [t_after, 1850, 150, 300, 50]])
tr('lion_leap_f', t_every - 0.05, t_after - 0.05, [[t_every - 0.05, 760, 800, 360, 0], [t_flung - 0.1, 740, 800, 360, 0], [t_after, 80, 300, 280, -50]])
shake(t_twist, 14, 0.4); shake(t_flung, 14, 0.4); sfx(t_twist, 'body_hit', 0.8); sfx(t_flung, 'boing', 0.5)
L('FLUNG OFF', t_flung, t_after - 0.05, 960, 950, col=O)
page(t_after - 0.05, t_limp - 0.05, 'cream')
it('watch', t_after, t_limp - 0.05, 520, 540)
L('5 MINUTES', t_after + 0.4, t_limp - 0.05, 520, 820, col=Y)
CNT(t_6 - 0.1, t_limp - 0.05, 1260, 540, 6, suffix=' DEAD', fill=R, size=150, dur=0.6)
bg(t_limp - 0.05, 'savanna_sunset', 'still', xf=0)
tr('rex_wounded', t_limp - 0.05, t_10f - 0.05, [[t_limp - 0.05, 1350, gy('rex_wounded', 1150), 1150], [t_10f, 1150, gy('rex_wounded', 1150), 1150]], wob=[8, 0.9, 2.5], emote=[[t_limp, t_10f, 'sus']])
L('LIMPING', t_lmp, t_10f - 0.05, 520, 230, col=O)
L('NOT FINISHED', t_notf - 0.3, t_10f - 0.05, 520, 380, col=R)
verdict(t_10f - 0.05, t_r4 - 0.05, 3)

# ===================================================== ROUND 4 (20 lions)
t_20l = T('20 lions'); t_numw = T('This is where'); t_bury = T('Lions bury'); t_tend = T('tendons'); t_same = T('The same'); t_wolf = T('wolf')
t_deadly = T('The T Rex is still'); t_ebite = T('Every bite'); t_but4 = T('but for every'); t_two4 = T('Two more'); t_aft10 = T('After 10'); t_stum = T('stumbles')
t_nton = T('A nine ton'); t_back = T('but it gets'); t_11 = T('11 lions'); t_surv4 = T('The T Rex survives'); t_bar = T('Barely'); t_20f = T('20 lions failed')
t_r5 = T('Round five')
round_card(t_r4 - 0.05, t_numw - 0.05, 4, '20 LIONS', t_20l)
bg(t_numw - 0.05, 'savanna_day', 'punch', xf=0)
tr('pride', t_numw - 0.05, t_bury - 0.05, [[t_numw - 0.05, 350, gy('pride', 1000, 1000), 1000], [t_bury, 900, gy('pride', 1000, 1000), 1000]], wob=RUN, streaks=True)
tr('pride', t_numw + 0.2, t_bury - 0.05, [[t_numw + 0.2, 150, gy('pride', 800, 850), 800], [t_bury, 700, gy('pride', 800, 850), 800]], wob=RUN)
L('THE NUMBERS START TO WIN', t_numw + 0.2, t_bury - 0.05, 860, 200, col=G, size=50)
bg(t_bury - 0.05, 'savanna_dust', 'still', xf=0)
tr('rex_side', t_bury - 0.05, t_same - 0.05, [[t_bury - 0.05, 1000, gy('rex_side', 1250), 1250]])
tr('lion_leap_f', t_bury + 0.1, t_same - 0.05, [[t_bury + 0.1, 1700, 720, 380], [t_bury + 0.6, 1300, 740, 400]])
tr('lion_c', t_bury + 0.3, t_same - 0.05, [[t_bury + 0.3, 150, 860, 300], [t_bury + 0.9, 820, 840, 320]], wob=RUN)
L('BACK LEGS', t_bury + 0.3, t_same - 0.05, 560, 200, col=Y)
it('ring', t_tend - 0.1, t_same - 0.05, 1075, 770, w=240, h=300, draw=0.4, color=R)
L('TENDONS', t_tend, t_same - 0.05, 1500, 470, col=R)
page(t_same - 0.05, t_deadly - 0.05, 'cream')
BIG('SAME TRICK', t_same + 0.05, t_deadly - 0.05, 960, 330, fill=Y, size=120)
L('WOLF PACK  vs  MOOSE', t_wolf - 0.1, t_deadly - 0.05, 960, 620, col=B, size=64)
bg(t_deadly - 0.05, 'savanna_sunset', 'still', xf=0)
tr('rex_roar', t_deadly - 0.05, t_ebite - 0.05, [[t_deadly - 0.05, 1200, gy('rex_roar', 900), 900], [t_ebite, 1180, gy('rex_roar', 940), 940]])
L('STILL DEADLY', t_deadly + 0.6, t_ebite - 0.05, 560, 230, col=R, size=60)
bg(t_ebite - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_bite', t_ebite - 0.05, t_two4 - 0.05, [[t_ebite - 0.05, 1200, 600, 1100], [t_two4, 1100, 620, 1200]])
shake(t_ebite + 0.2, 16, 0.4); sfx(t_ebite + 0.2, 'punch', 0.9)
L('EVERY BITE = A KILL', t_ebite + 0.1, t_two4 - 0.05, 1250, 950, col=R, size=52)
L('...BUT', t_but4, t_two4 - 0.05, 400, 230, col=WH, size=60)
bg(t_two4 - 0.05, 'savanna_day', 'punch', xf=0)
tr('pride', t_two4 - 0.05, t_aft10 - 0.05, [[t_two4 - 0.05, 300, gy('pride', 1100), 1100], [t_aft10, 800, gy('pride', 1100), 1100]], wob=RUN, streaks=True)
BIG('+2 MORE', t_two4 + 0.05, t_aft10 - 0.05, 1350, 300, fill=G, size=120, stamp=True)
bg(t_aft10 - 0.05, 'savanna_dust', 'still', xf=0)
it('watch', t_aft10, t_nton - 0.05, 330, 300)
L('10 MINUTES', t_aft10 + 0.3, t_nton - 0.05, 330, 490, col=Y, size=46)
tr('rex_wounded', t_aft10 - 0.05, t_back - 0.05, [[t_aft10 - 0.05, 1150, gy('rex_wounded', 1200), 1200, 0], [t_stum, 1150, gy('rex_wounded', 1200), 1200, 0],
                                                    [t_stum + 0.5, 1150, gy('rex_wounded', 1200) + 90, 1200, -10], [t_back, 1150, gy('rex_wounded', 1200) + 110, 1200, -12]], emote=[[t_stum, t_back, 'wide']])
shake(t_stum + 0.4, 20, 0.5); sfx(t_stum + 0.4, 'thud', 1.0)
BIG('IT STUMBLES', t_stum, t_nton - 0.05, 960, 220, fill=O, size=110, stamp=True)
bg(t_nton - 0.05, 'savanna_storm', 'still', xf=0.3)
BIG('9 TONS\nGOING DOWN', t_nton + 0.1, t_back - 0.05, 600, 300, fill=WH, size=100)
DARK += [[round(t_nton, 2), 0.0], [round(t_nton + 1.0, 2), 0.35], [round(t_back - 0.1, 2), 0.35], [round(t_back, 2), 0.0]]
sfx(t_nton + 0.3, 'heartbeat', 0.7, dur=3.0)
bg(t_back - 0.05, 'savanna_storm', 'punch', xf=0)
tr('rex_roar', t_back - 0.05, t_surv4 - 0.05, [[t_back - 0.05, 1200, gy('rex_roar', 800) + 120, 800], [t_back + 0.5, 1200, gy('rex_roar', 950), 950], [t_surv4, 1180, gy('rex_roar', 980), 980]])
BIG('BACK UP!', t_back + 0.3, t_11 - 0.05, 560, 260, fill=Y, size=120, stamp=True)
sfx(t_back + 0.3, 'deep_hit', 0.8); shake(t_back + 0.4, 12, 0.4)
CNT(t_11 - 0.1, t_surv4 - 0.05, 560, 300, 11, suffix=' LIONS LOST', fill=R, size=90, dur=0.6)
bg(t_surv4 - 0.05, 'savanna_sunset', 'still', xf=0)
tr('rex_wounded', t_surv4 - 0.05, t_20f - 0.05, [[t_surv4 - 0.05, 1200, gy('rex_wounded', 1150), 1150], [t_20f, 1100, gy('rex_wounded', 1150), 1150]], wob=[8, 0.8, 2.5])
L('SURVIVES', t_surv4 + 0.3, t_20f - 0.05, 520, 230, col=G, icon='check')
L('...BARELY', t_bar, t_20f - 0.05, 520, 380, col=O)
verdict(t_20f - 0.05, t_r5 - 0.05, 4)

# ===================================================== ROUND 5 (30 lions)
t_30l = T('30 lions'); t_fant = T('And this'); t_bots = T('In Botswana'); t_hunt = T('hunting elephants'); t_night = T('at night'); t_max = T('This is the real')
t_hit = T('30 lions hit'); t_legs = T('Legs'); t_tl = T('tail'); t_fl = T('flanks'); t_kills = T('The T Rex kills'); t_cant = T("but it can't")
t_falls = T('It falls'); t_cant2 = T("can't get"); t_throat = T('The lions go'); t_takes = T('It takes'); t_20m = T('20 minutes'); t_14 = T('14 lions')
t_down = T('But the T Rex'); t_dn = T('down')
round_card(t_r5 - 0.05, t_fant - 0.05, 5, '30 LIONS', t_30l, fill=R)
sfx(t_r5 + 0.2, 'ominous', 0.6, dur=2.0)
bg(t_fant - 0.05, 'botswana_elephants', 'push', xf=0)
L("THIS ISN'T FANTASY", t_fant + 0.1, t_bots - 0.05, 960, 200, col=Y, size=56)
page(t_bots - 0.05, t_hunt - 0.05, 'blur', amount=18, dim=0.3)
it('regionmap', t_bots, t_hunt - 0.05, 960, 560, bbox=[-28, -12, 15, 34], place='SAVUTI · BOTSWANA', w=820,
   pins=[{'lat': -18.6, 'lon': 24.1, 'label': 'SAVUTI', 't': 0.4}])
bg(t_hunt - 0.05, 'botswana_elephants', 'still', xf=0, z0=1.08, z1=1.16)
L('30-LION PRIDES', t_hunt - 0.1, t_max - 0.05, 520, 200, col=Y)
L('HUNTING ELEPHANTS', t_hunt + 0.2, t_max - 0.05, 520, 330, col=O)
it('icon', t_night, t_max - 0.05, 1380, 300, name='moon', size=130)
it('credit', t_hunt - 0.05, t_max - 0.05, 170, 1040, text='Illustration')
page(t_max - 0.05, t_hit - 0.05, 'cream')
BIG('30 LIONS', t_max + 0.05, t_hit - 0.05, 960, 420, fill=Y, size=170, stamp=True)
L('REAL-WORLD MAXIMUM', t_max + 0.4, t_hit - 0.05, 960, 680, col=O, size=60)
bg(t_hit - 0.05, 'savanna_dust', 'punch', xf=0)
tr('rex_side', t_hit - 0.05, t_kills - 0.05, [[t_hit - 0.05, 1050, gy('rex_side', 1250), 1250], [t_kills, 1050, gy('rex_side', 1250) + 20, 1250, -3]], wob=[5, 2.0, 1.5])
tr('pride', t_hit - 0.05, t_kills - 0.05, [[t_hit - 0.05, -300, gy('pride', 1000, 1010), 1000], [t_hit + 0.8, 450, gy('pride', 1000, 1010), 1000]], wob=RUN, streaks=True)
tr('lion_leap_f', t_hit + 0.3, t_kills - 0.05, [[t_hit + 0.3, 1950, 330, 360], [t_hit + 0.9, 1700, 360, 360, 12]], wob=[6, 2.2, 3])
tr('lion_leap', t_hit + 0.5, t_kills - 0.05, [[t_hit + 0.5, 200, 300, 360], [t_hit + 1.1, 760, 380, 360, -10]], wob=[6, 2.2, 3])
sfx(t_hit + 0.8, 'body_hit', 0.8); shake(t_hit + 0.9, 14, 0.4)
it('ring', t_legs, t_kills - 0.05, 1090, 830, w=300, h=250, draw=0.4); L('LEGS', t_legs, t_kills - 0.05, 1090, 1000, col=Y, size=46)
it('ring', t_tl, t_kills - 0.05, 1500, 575, w=330, h=170, draw=0.4); L('TAIL', t_tl, t_kills - 0.05, 1500, 440, col=Y, size=46)
it('ring', t_fl, t_kills - 0.05, 900, 560, w=340, h=210, draw=0.4); L('FLANKS', t_fl, t_kills - 0.05, 760, 220, col=Y, size=46)
bg(t_kills - 0.05, 'savanna_storm', 'punch', xf=0)
tr('rex_bite', t_kills - 0.05, t_falls - 0.05, [[t_kills - 0.05, 1200, 620, 1150], [t_cant, 1150, 630, 1200], [t_falls, 1120, 650, 1200, 4]])
shake(t_kills + 0.3, 14, 0.3); shake(t_kills + 1.0, 14, 0.3); sfx(t_kills + 0.3, 'punch', 0.8); sfx(t_kills + 1.0, 'punch', 0.8)
L('KILLS FAST', t_kills + 0.3, t_falls - 0.05, 500, 230, col=R, size=56)
L('NOT FAST ENOUGH', t_cant + 0.2, t_falls - 0.05, 500, 380, col=Y, size=56)
bg(t_falls - 0.05, 'savanna_dust', 'still', xf=0)
yw = gy('rex_wounded', 1200)
tr('rex_wounded', t_falls - 0.05, t_throat - 0.05, [[t_falls - 0.05, 1050, yw, 1200, 0], [t_falls + 0.4, 1050, yw + 40, 1200, -8], [t_falls + 0.9, 1060, yw + 170, 1200, -22], [t_throat, 1060, yw + 180, 1200, -23]],
   emote=[[t_falls, t_cant2, 'wide'], [t_cant2, t_throat, 'closed']])
shake(t_falls + 0.85, 26, 0.6); sfx(t_falls + 0.85, 'thud', 1.0); sfx(t_falls + 0.9, 'impact', 0.7)
BIG('IT FALLS', t_falls + 0.2, t_throat - 0.05, 700, 230, fill=R, size=130, stamp=True)
L("CAN'T GET BACK UP", t_cant2, t_throat - 0.05, 700, 420, col=WH, size=50)
bg(t_throat - 0.05, 'savanna_sunset', 'punch', xf=0)
tr('pride', t_throat - 0.05, t_takes - 0.05, [[t_throat - 0.05, 400, gy('pride', 1300, 1000), 1300], [t_takes, 900, gy('pride', 1300, 1000), 1300]], wob=RUN, streaks=True)
L('FOR THE THROAT', t_throat + 0.8, t_takes - 0.05, 1200, 230, col=R)
page(t_takes - 0.05, t_14 - 0.05, 'cream')
it('watch', t_takes, t_14 - 0.05, 520, 540)
BIG('NEARLY\n20 MINUTES', t_20m - 0.2, t_14 - 0.05, 1220, 540, fill=Y, size=110, stamp=True)
bg(t_14 - 0.05, 'savanna_sunset', 'still', xf=0)
CNT(t_14 - 0.05, t_down - 0.05, 960, 540, 14, suffix=' LIONS DEAD', fill=R, size=120, dur=0.7)
bg(t_down - 0.05, 'aftermath', 'still', xf=0)
it('stamp', t_down + 0.3, t_dn + 1.0, 960, 540, text='T. REX DOWN', size=140, stamp=True, srot=-5, sfx='stamp')
t_so = T('So how many'); DARK += [[round(t_14, 2), 0.0], [round(t_14 + 0.5, 2), 0.25], [round(t_so - 0.2, 2), 0.25], [round(t_so, 2), 0.0]]

# ===================================================== VERDICT
t_around = T('Around'); t_lose = T('should expect'); t_snack = T('One lion is'); t_dis = T('10 is'); t_war = T('30 is'); t_even = T('And even then'); t_bwin = T('barely win')
t_catch = T("But here's")
page(t_so - 0.05, t_around - 0.05, 'wood')
record(t_so + 0.05, t_around - 0.05, 5, x=960, reveal=0.25)
bg(t_around - 0.05, 'savanna_day', 'push', xf=0)
BIG('25–30 LIONS', t_around + 0.1, t_snack - 0.05, 960, 380, fill=Y, size=160, stamp=True)
L('EXPECT TO LOSE HALF', t_lose, t_snack - 0.05, 960, 640, col=R, size=60)
sfx(t_around + 0.1, 'reveal', 0.7)
page(t_snack - 0.05, t_dis - 0.05, 'cream')
tr('lion_m_f', t_snack, t_dis - 0.05, [[t_snack, 960, 700, 380]])
L('1 LION = A SNACK', t_snack + 0.1, t_dis - 0.05, 960, 300, col=Y, size=64)
bg(t_dis - 0.05, 'savanna_dust', 'punch', xf=0)
tr('pride', t_dis - 0.05, t_war - 0.05, [[t_dis - 0.05, 700, gy('pride', 1100), 1100], [t_war, 1000, gy('pride', 1100), 1100]], wob=RUN)
L('10 = A DISASTER', t_dis + 0.1, t_war - 0.05, 960, 250, col=O, size=64)
bg(t_war - 0.05, 'savanna_storm', 'punch', xf=0)
BIG('30 = WAR', t_war + 0.05, t_even - 0.05, 960, 520, fill=R, size=180, stamp=True)
shake(t_war + 0.4, 18, 0.4); sfx(t_war + 0.4, 'deep_hit', 0.9)
bg(t_even - 0.05, 'aftermath', 'still', xf=0.3)
tr('pride', t_even - 0.05, t_catch - 0.05, [[t_even - 0.05, 600, gy('pride', 1000), 1000], [t_catch, 900, gy('pride', 1000), 1000]], wob=WALK)
L('LIONS WIN...', t_even + 0.4, t_catch - 0.05, 960, 230, col=G, size=64)
L('...BARELY', t_bwin - 0.1, t_catch - 0.05, 960, 370, col=O, size=64)

# ===================================================== OUTRO
t_30b = T('30 lions is'); t_best = T('best case'); t_team2 = T('Perfect teamwork'); t_ground = T('open ground'); t_esc = T('no escape'); t_put = T('Put this')
t_forest = T('forest'); t_night2 = T('at night'); t_angry = T('or against'); t_ang = T('angry'); t_hunting = T('hunting'); t_goes = T('and that number')
t_howm = T('How many lions'); t_drop = T('Drop your'); t_wolves = T('And if you'); t_wv = T('wolves'); t_sub = T('subscribe')
page(t_catch - 0.05, t_30b - 0.05, 'sunburst')
BIG("HERE'S THE CATCH", t_catch + 0.1, t_30b - 0.05, 960, 540, fill=WH, size=130, stamp=True)
sfx(t_catch + 0.1, 'suspense', 0.6, dur=1.6)
page(t_30b - 0.05, t_team2 - 0.05, 'cream')
BIG('30 = THE BEST CASE', t_30b + 0.1, t_team2 - 0.05, 960, 330, fill=Y, size=110)
it('stars', t_best, t_team2 - 0.05, 960, 640, n=5, of=5, title='PERFECT CONDITIONS', size=110)
bg(t_team2 - 0.05, 'savanna_day', 'still', xf=0)
tr('pride', t_team2 - 0.05, t_put - 0.05, [[t_team2 - 0.05, 700, gy('pride', 1000), 1000], [t_put, 1000, gy('pride', 1000), 1000]], wob=RUN)
L('PERFECT TEAMWORK', t_team2, t_put - 0.05, 520, 200, col=G, icon='check', size=46)
L('OPEN GROUND', t_ground, t_put - 0.05, 520, 320, col=G, icon='check', size=46)
L('NO ESCAPE', t_esc, t_put - 0.05, 520, 440, col=G, icon='check', size=46)
bg(t_put - 0.05, 'cretaceous', 'punch', xf=0)
tr('rex_side_f', t_put - 0.05, t_night2 - 0.05, [[t_put - 0.05, 820, gy('rex_side', 1050), 1050], [t_night2, 900, gy('rex_side', 1050), 1050]], wob=WALK)
L('IN A FOREST?', t_forest - 0.2, t_night2 - 0.05, 1350, 260, col=G, size=56)
bg(t_night2 - 0.05, 'savanna_night', 'punch', xf=0)
it('icon', t_night2, t_angry - 0.05, 960, 420, name='moon', size=150)
L('AT NIGHT?', t_night2 + 0.05, t_angry - 0.05, 960, 640, col=B, size=56)
bg(t_angry - 0.05, 'savanna_storm', 'punch', xf=0)
tr('rex_roar', t_angry - 0.05, t_goes - 0.05, [[t_angry - 0.05, 1150, gy('rex_roar', 1000), 1000], [t_goes, 1120, gy('rex_roar', 1060), 1060]], emote=[[t_angry, t_goes, 'sus']])
L('AN ANGRY T. REX', t_ang - 0.1, t_goes - 0.05, 520, 230, col=R, size=50)
L('ALREADY HUNTING', t_hunting - 0.1, t_goes - 0.05, 520, 370, col=O, size=50)
page(t_goes - 0.05, t_howm - 0.05, 'cream', title='LIONS NEEDED')
CNT(t_goes + 0.1, t_howm - 0.05, 960, 540, 60, frm=30, suffix='+', fill=R, size=200, dur=0.8)
it('icon', t_goes + 0.6, t_howm - 0.05, 1400, 440, name='excl', size=130)
bg(t_howm - 0.05, 'savanna_sunset', 'still', xf=0)
tr('rex_side', t_howm - 0.05, t_drop - 0.05, [[t_howm - 0.05, 1350, gy('rex_side', 900), 900]])
tr('pride', t_howm - 0.05, t_drop - 0.05, [[t_howm - 0.05, 300, gy('pride', 800), 800], [t_drop, 420, gy('pride', 800), 800]], wob=WALK)
BIG('HOW MANY\nWOULD IT TAKE?', t_howm + 0.1, t_drop - 0.05, 900, 250, fill=Y, size=96, stamp=True)
page(t_drop - 0.05, t_wolves - 0.05, 'cream')
it('bubble', t_drop + 0.1, t_wolves - 0.05, 960, 560, text='MY GUESS: ?? LIONS')
L('DROP YOUR NUMBER BELOW', t_drop + 0.3, t_wolves - 0.05, 960, 830, col=Y, size=56)
bg(t_wolves - 0.05, 'savanna_night', 'still', xf=0.3)
tr('rex_side', t_wolves - 0.05, DUR, [[t_wolves - 0.05, 1250, gy('rex_side', 950), 950], [DUR, 1150, gy('rex_side', 950), 950]], wob=WALK, fade_out=0.6)
BIG('NEXT: WOLVES?', t_wv - 0.1, DUR, 760, 300, fill=B, size=120, stamp=True)
L('SUBSCRIBE', t_sub - 0.2, DUR, 760, 520, col=R, size=64)
DARK += [[DUR - 0.8, 0.0], [DUR, 0.6]]

# ===================================================== HUD (fight timer per round + T. rex health)
def H(name, t_in, t_out, keys, hp, red_at=99999):
    return dict(mode='fight', name=name, hp_label='T. REX HP', **{'in': round(t_in, 2)}, out=round(t_out, 2), red_at=round(red_at, 2),
                keys=[[round(a, 2), b] for a, b in keys], hp_keys=[[round(a, 2), b] for a, b in hp])
HUD = [
    H('ROUND 1 · 1 LION', t_circ + 0.1, t_noch - 0.4, [[t_circ + 0.1, 0], [t_bite1 + 0.2, 8], [t_10s, 9]], [[t_circ, 1.0], [t_bite1, 1.0]]),
    H('ROUND 2 · 5 LIONS', t_now + 0.1, t_5f - 0.4, [[t_now + 0.1, 0], [t_within, 110], [t_3down, 120], [t_5f, 128]],
      [[t_now, 1.0], [t_land, 1.0], [t_hide, 0.95], [t_jaws, 0.9], [t_bleed, 0.84]]),
    H('ROUND 3 · 10 LIONS', t_now3 + 0.1, t_10f - 0.4, [[t_now3 + 0.1, 0], [t_after, 300], [t_10f, 320]],
      [[t_now3, 1.0], [t_hang, 0.95], [t_buff, 0.82], [t_every, 0.75], [t_limp, 0.58]]),
    H('ROUND 4 · 20 LIONS', t_numw + 0.1, t_20f - 0.4, [[t_numw + 0.1, 0], [t_aft10, 600], [t_20f, 660]],
      [[t_numw, 1.0], [t_bury, 0.85], [t_deadly, 0.6], [t_aft10, 0.4], [t_stum + 0.5, 0.12], [t_back + 0.4, 0.2], [t_surv4, 0.18]]),
    H('ROUND 5 · 30 LIONS', t_fant + 0.1, t_so - 0.3, [[t_fant + 0.1, 0], [t_hit, 15], [t_falls, 600], [t_20m, 1150], [t_14, 1190]],
      [[t_fant, 1.0], [t_hit, 1.0], [t_legs + 0.4, 0.75], [t_kills, 0.5], [t_falls, 0.22], [t_falls + 0.9, 0.08], [t_20m, 0.0]], red_at=t_20m),
]
for h in HUD: h['keys'].append([DUR + 1, h['keys'][-1][1]]); h['hp_keys'].append([DUR + 1, h['hp_keys'][-1][1]])

# backgrounds: t1 = next start
BGS.sort(key=lambda b: b['t0'])
for i, b in enumerate(BGS): b['t1'] = BGS[i + 1]['t0'] if i + 1 < len(BGS) else DUR
for b in BGS:
    if b['style'] == 'still' and 'z0' not in b: b.update(z0=1.02, z1=1.06)
DARK.sort(key=lambda d: d[0])

# ===================================================== MUSIC (one track per act, dB keys per situation)
MUSIC = {
    'dir': '../music', 'level_db': -12, 'duck_db': -7, 'xfade': 1.5, 'release': 0.45,   # level relative to the voice; extra dip while he talks
    'sections': [
        dict(t0=0, t1=t_r1, file='intro_epic_games', start=10),
        dict(t0=t_r1, t1=t_r3, file='tokyo_masking_the_masters', start=16),
        dict(t0=t_r3, t1=t_r5, file='atlantic_fallen', start=2),
        dict(t0=t_r5, t1=t_catch, file='finale_dreaming_big', start=54),
        dict(t0=t_catch, t1=DUR, file='glades_secret_garden', start=2, fade_out=3.0),
    ],
    'keys': [
        [0, 4], [t_q - 0.2, 4], [t_q, -4], [t_how, 4], [t_tape - 0.6, 3], [t_tape, 0],              # cold open hits, dip on "one simple question"
        [t_r1 - 0.3, 0], [t_r1, 4], [t_circ, 0], [t_bite1, 4], [t_bones, 0],                          # round 1
        [t_noch - 0.3, 0], [t_noch, -4], [t_r2 - 0.2, -4], [t_r2, 4], [t_now, 0],                       # verdict dip, round card hit
        [t_tail, 1], [t_club, 4], [t_jaws, 3], [t_within, 0], [t_5f - 0.3, 0], [t_5f, -4], [t_r3 - 0.2, -4],
        [t_r3, 4], [t_now3, 0], [t_every, 2], [t_flung, 4], [t_after, 0], [t_10f - 0.3, 0], [t_10f, -4], [t_r4 - 0.2, -4],
        [t_r4, 4], [t_numw, 1], [t_deadly, 3], [t_aft10, 0], [t_stum, 2], [t_nton, -6], [t_back - 0.1, -8], [t_back + 0.2, 5],   # stumble: music sinks, roars back
        [t_surv4, 0], [t_20f - 0.3, 0], [t_20f, -4], [t_r5 - 0.2, -4],
        [t_r5, 3], [t_fant, 0], [t_hit, 4], [t_kills, 4], [t_falls, 5], [t_falls + 1.0, 2], [t_takes, 0], [t_14, -3],   # round 5 climax
        [t_down, -6], [t_dn, 2], [t_so, 0], [t_around, 3], [t_snack, 1], [t_war, 4], [t_even, 1], [t_catch - 0.3, 1],
        [t_catch, -6], [t_30b, 0], [t_goes, 2], [t_howm, 2], [t_wolves, 3], [DUR, 3],
    ],
}
MUSIC['keys'] = sorted([[round(a, 2), b] for a, b in MUSIC['keys']])

E = lambda x, y, r, dx=0.0, dy=0.0: [x, y, r, dx, dy]
plan = {
    'meta': {'title': 'How Many Lions Would It Take to Kill a T. rex?', 'voiceover': 'voiceover.mp3', 'workdir': 'work', 'bubbles': [0, 0],
             'title_lines': [], 'title_end': 0.1, 'auto_pops': True, 'ambience': 0.0, 'sfx_gain': 0.45},
    'backgrounds': {k: f'img/bg_{k}.jpg' for k in ['savanna_day', 'savanna_aerial', 'savanna_dust', 'savanna_sunset', 'savanna_night', 'savanna_storm',
                                                   'waterhole', 'cretaceous', 'botswana_elephants', 'aftermath', 'stats_dark']},
    'cutouts': {
        'rex_side': {'src': 'img/trex_side.jpg', 'eyes': [E(107, 52, 15, -0.45, 0.05)]},
        'rex_side_f': {'flip_of': 'rex_side'},
        'rex_front': {'src': 'img/trex_front.jpg', 'eyes': [E(211, 125, 16, 0.1, 0.1), E(368, 125, 16, -0.1, 0.1)]},
        'rex_roar': {'src': 'img/trex_roar.jpg', 'eyes': [E(710, 85, 16, 0.45, -0.1)]},
        'rex_bite': {'src': 'img/trex_bite.jpg', 'eyes': [E(165, 162, 17, -0.45, 0.1)]},
        'rex_bite_f': {'flip_of': 'rex_bite'},
        'rex_wounded': {'src': 'img/trex_wounded.jpg', 'eyes': [E(70, 128, 15, -0.35, 0.25)]},
        'lion_m': {'src': 'img/lion_male.jpg', 'eyes': [E(100, 157, 12, -0.5, 0.0), E(32, 158, 9, -0.6, 0.0)]},
        'lion_m_f': {'flip_of': 'lion_m'},
        'lion_c': {'src': 'img/lion_charge.jpg', 'eyes': [E(630, 128, 15, 0.1, 0.1), E(738, 133, 15, -0.1, 0.1)]},
        'lion_leap': {'src': 'img/lion_leap.jpg', 'eyes': [E(757, 118, 13, 0.5, 0.0)]},
        'lion_leap_f': {'flip_of': 'lion_leap'},
        'pride': {'src': 'img/lion_pride.jpg', 'eyes': [E(277, 52, 7, 0.5), E(441, 170, 8, 0.5), E(607, 123, 7, 0.5), E(250, 220, 7, 0.5),
                                                       E(740, 158, 7, 0.5), E(915, 67, 8, 0.5), E(928, 293, 7, 0.5)]},
        'pride_f': {'flip_of': 'pride'},
    },
    'bg': BGS, 'dark': DARK, 'hud': HUD, 'items': ITEMS, 'pages': PAGES, 'tracks': TRACKS, 'shakes': SHAKES,
    'sfx': SFX, 'music': MUSIC,
}
json.dump(plan, open('plan.json', 'w'), indent=1)
print('bg segments', len(BGS), 'pages', len(PAGES), 'items', len(ITEMS), 'tracks', len(TRACKS), 'changes/min', round((len(BGS) + len(PAGES)) / DUR * 60, 1))
