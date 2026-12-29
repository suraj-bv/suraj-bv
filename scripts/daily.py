"""Draws today's comic strip and the live power-level panel. Usage: python3 scripts/daily.py OUTDIR"""
import datetime, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comiclib
from comiclib import *

# (hero mood, hero line, villain line or None, sound effect)
STRIPS = [
    ('wow',   ['It works on', 'my machine!'], ['Then we ship', 'your machine.'], 'HMM!'),
    ('grit',  ['One small fix', 'before lunch.'], ['See you at', 'dinner!'], 'UH-OH!'),
    ('smile', ['Zero errors on', 'the first run!'], ['Did you even', 'save the file?'], 'OOPS!'),
    ('grit',  ['Who wrote', 'this code?!'], ['git blame says:', 'you did.'], 'GASP!'),
    ('smile', ['I will write the', 'docs tomorrow.'], ['Tomorrow has', 'heard that before.'], 'SURE!'),
    ('wow',   ['The tests', 'all passed!'], ['All zero', 'of them.'], 'AH.'),
    ('grit',  ['Merge conflict.', 'Stand back.'], ['<<<<<<< HEAD'], 'CLASH!'),
    ('smile', ['Just one console.log', 'to find it.'], ['Forty-seven', 'logs later...'], 'LOG!'),
    ('wow',   ['It is just CSS.', 'How hard can it be?'], ['I moved one', 'pixel. You are welcome.'], 'BONK!'),
    ('smile', ['Real-time sync,', 'done!'], ['Now do it', 'offline.'], 'ZAP!'),
    ('grit',  ['Deadline, we', 'meet again.'], ['I moved up', 'to today.'], 'RUSH!'),
    ('smile', ['I fixed the bug!'], ['I had', 'children.'], 'EEK!'),
    ('wow',   ['Why does it', 'work now?'], ['Best not', 'to ask.'], 'MYSTERY!'),
    ('smile', ['Closing all', 'forty tabs.'], ['Even the one', 'with the answer?'], 'NOOO!'),
]

def strip(today):
    mood, mine, theirs, word = STRIPS[today.toordinal() % len(STRIPS)]
    inner = hero(170, 260, 1.05, mood, laptop=True) + bubble(270, 104, 310, mine, 235, 215, 22)
    inner += shake(villain(850, 280, .95)) + bubble(610, 112, 300, theirs, 800, 220, 20) + burst(word, 500, 270, 46)
    inner += caption(26, 104 - 4, today.strftime('%d %b'), 17, '#fff')
    comiclib.save('strip', 1000, 380, title('THE DAILY STRIP', BLUE) + panel(1, 14, 92, 972, 274, CYAN, inner, rays=(500, 270)),
                  'Daily strip. ' + ' '.join(mine) + ' ' + ' '.join(theirs))

def fetch(user, token):
    q = '''query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
      repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount}}}'''
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q, 'variables': {'u': user}}).encode(),
                                 {'Authorization': f'bearer {token}', 'User-Agent': 'comic-profile'})
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)['data']['user']
    cal = u['contributionsCollection']['contributionCalendar']
    days = [d['contributionCount'] for w in cal['weeks'] for d in w['contributionDays']]
    return cal['totalContributions'], days, u['repositories']['totalCount']

def streaks(days):
    best = run = 0
    for n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    d = days if days and days[-1] else days[:-1]  # today is not over yet
    cur = 0
    for n in reversed(d):
        if not n: break
        cur += 1
    return cur, best

RANKS = [(0, 'ROOKIE'), (100, 'SIDEKICK'), (300, 'HERO'), (700, 'SUPERHERO'), (1500, 'LEGEND')]

def power(today, total, days, repos):
    i = max(k for k, (at, _) in enumerate(RANKS) if total >= at)
    low, rank = RANKS[i]
    if i + 1 < len(RANKS):
        high, nxt = RANKS[i + 1]
        frac, note = (total - low) / (high - low), f'{high - total} to reach {nxt}'
    else:
        frac, note = 1, 'MAXIMUM POWER'
    cur, best = streaks(days)
    inner = hero(150, 290, 1.15, 'grit', arm=True) + caption(300, 104, 'CONTRIBUTIONS, LAST 12 MONTHS', 17, '#fff')
    inner += H(f'{total:,}', 300, 220, 92, YEL, 'start') + burst(rank + '!', 820, 180, 36)
    inner += f'<rect x="300" y="244" width="660" height="30" fill="#fff" stroke="{INK}" stroke-width="4"/>'
    inner += f'<rect x="300" y="244" width="{660 * frac:.0f}" height="30" fill="{RED}" stroke="{INK}" stroke-width="4"/>'
    inner += T(note, 960, 298, 17, '#fff', 'end')
    for k, (v, label) in enumerate([(cur, 'day streak'), (best, 'best streak'), (sum(days[-30:]), 'last 30 days'), (repos, 'public repos')]):
        x = 345 + k * 182
        inner += star(x, 360, 78, 62, 12, [YEL, PINK, CYAN, GRN][k]) + H(str(v), x, 362, 32, '#fff') + T(label, x, 386, 15)
    inner += T(f'updated {today.strftime("%d %b %Y")}', 40, 434, 14, '#fff', 'start')
    comiclib.save('power', 1000, 466, title('LIVE: POWER LEVEL', INK) + panel(2, 14, 92, 972, 360, '#3b2a5c', inner, rays=(150, 290)),
                  f'Power level {rank}: {total} contributions in the last 12 months, {cur} day streak')

if __name__ == '__main__':
    comiclib.OUT = sys.argv[1]
    os.makedirs(comiclib.OUT, exist_ok=True)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    strip(today)
    power(today, *fetch(os.environ.get('GITHUB_USER', 'suraj-bv'), os.environ['GH_TOKEN']))
