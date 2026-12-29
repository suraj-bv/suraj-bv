"""Drawing helpers shared by the comic pages and the daily GitHub Action."""
import math, random
from xml.sax.saxutils import escape
OUT = '.'
R = random.Random(4)
INK, PAPER, RED, YEL, BLUE, CYAN, GRN, PINK = '#141414','#fff6e0','#e63946','#ffd23f','#1d4ed8','#7dd3fc','#5cc86f','#ff85a1'
BODY = "'Chalkboard SE','Comic Sans MS','Comic Neue',cursive"
HEAD = "Impact,'Haettenschweiler','Arial Narrow Bold','Arial Black',sans-serif"

def T(s, x, y, size, fill=INK, anchor='middle', font=BODY, extra=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{700 if font==BODY else 400}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'
def H(s, x, y, size, fill=YEL, anchor='middle', rot=0):
    return T(s, x, y, size, fill, anchor, HEAD, f'stroke="{INK}" stroke-width="{size/7:.1f}" stroke-linejoin="round" paint-order="stroke" letter-spacing="1.5" transform="rotate({rot} {x} {y})"')

def star(cx, cy, r1, r2, n, fill, sw=4):
    pts = ' '.join(f'{cx+math.cos(i*math.pi/n)*(r1 if i%2==0 else r2)*R.uniform(.92,1.08):.0f},{cy+math.sin(i*math.pi/n)*(r1 if i%2==0 else r2)*.72*R.uniform(.92,1.08):.0f}' for i in range(2*n))
    return f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'
POP = [0]
LOOP = 16
def pop(inner, cx, cy):
    at = 0.3 + POP[0]*0.6; POP[0] += 1
    k = f'0;{at/LOOP:.4f};{(at+.18)/LOOP:.4f};{(at+.32)/LOOP:.4f};1'
    return (f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="scale" values="0;0;1.18;1;1" keyTimes="{k}" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<g transform="translate({-cx} {-cy})">{inner}</g></g></g>')

def burst(word, cx, cy, size, fill=YEL, color=RED, rot=-8):
    r = max(len(word)*size*.34, size*1.5)
    return pop(f'<g>{star(cx, cy, r*1.15, r*.82, 13, fill)}{H(word, cx, cy+size*.36, size, color, rot=rot)}'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="1.4s" repeatCount="indefinite"/></g>', cx, cy)

def bubble(x, y, w, lines, tx, ty, size=19):
    h = len(lines)*(size+6) + 22
    bx = min(max(tx, x+34), x+w-34)
    base = y+h if ty > y+h else y
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
           f'<path d="M{bx-14} {base}L{tx} {ty}L{bx+14} {base}" fill="#fff" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
           f'<rect x="{bx-13}" y="{base-4}" width="26" height="8" fill="#fff"/>')
    return pop(out + ''.join(T(l, x+w/2, y+size+11+i*(size+6), size) for i, l in enumerate(lines)), x+w/2, y+h/2)
def caption(x, y, s, size=17, fill=YEL):
    w = len(s)*size*.6 + 24
    return f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size+16}" fill="{fill}" stroke="{INK}" stroke-width="3"/>' + T(s, x+w/2, y+size+5, size)

def hero(x, y, s=1.0, mood='smile', laptop=False, arm=False):
    """the comic Suraj: faded sides, full top, moustache and goatee, dark hoodie, red cape"""
    skin, shade, hood, fold, hair = '#d9a47e', '#b57c58', '#2f3448', '#454c68', '#15100e'
    o = f'<g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'
    o += ('<path fill="#e63946" d="M-40 56C-90 80 -110 120 -122 156L-40 140L40 140L122 150C104 110 90 76 40 56Z"><animate attributeName="d" dur="1.1s" repeatCount="indefinite" '
          'values="M-40 56C-90 80 -110 120 -122 156L-40 140L40 140L122 150C104 110 90 76 40 56Z;M-40 56C-96 70 -124 100 -140 130L-40 140L40 140L138 120C118 90 96 66 40 56Z;M-40 56C-90 80 -110 120 -122 156L-40 140L40 140L122 150C104 110 90 76 40 56Z"/></path>')
    if arm:
        o += f'<path d="M38 68Q86 46 88 -8" stroke="{INK}" stroke-width="30" fill="none"/><path d="M38 68Q86 46 88 -8" stroke="{hood}" stroke-width="22" fill="none"/><circle cx="88" cy="-18" r="15" fill="{skin}"/>'
    # hood resting behind the neck, then body and neck
    o += f'<path d="M-52 66C-58 28 -30 30 0 30S58 28 52 66Q0 92 -52 66Z" fill="{fold}"/>'
    o += f'<path d="M-64 150C-62 90 -46 56 -18 52L18 52C46 56 62 90 64 150Z" fill="{hood}"/>'
    o += f'<path d="M-16 28V56Q0 68 16 56V28Z" fill="{shade}"/>'
    o += f'<path d="M-30 50Q-20 74 0 76Q20 74 30 50" fill="none" stroke="{fold}" stroke-width="9"/>'
    # ears, then a longer oval face that tapers to the chin
    for ex in (-34, 34):
        o += f'<ellipse cx="{ex}" cy="1" rx="8" ry="13" fill="{skin}" stroke-width="3"/><path d="M{ex} -5q{3 if ex > 0 else -3} 6 0 11" fill="none" stroke="{shade}" stroke-width="2"/>'
    o += f'<path d="M-32 -24C-32 -46 -18 -54 0 -54S32 -46 32 -24L32 4C31 20 27 30 20 40C13 49 7 52 0 52S-13 49 -20 40C-27 30 -31 20 -32 4Z" fill="{skin}" stroke-width="3"/>'
    # short sides
    o += f'<path d="M-33 4C-40 -26 -40 -52 -20 -62L20 -62C40 -52 40 -26 33 4L30 -4C31 -28 24 -42 8 -43C-8 -46 -28 -38 -30 -4Z" fill="{hair}" stroke-width="3"/>'
    # thick textured top, fringe swept to one side
    o += f'<path d="M-32 -24C-42 -44 -36 -65 -20 -66C-15 -76 3 -79 13 -73C28 -78 43 -65 41 -52C47 -48 46 -41 40 -39C40 -44 36 -44 34 -38C28 -35 24 -39 21 -43C15 -37 9 -39 5 -42C-4 -39 -13 -37 -21 -39C-27 -36 -30 -31 -32 -24Z" fill="{hair}" stroke-width="3"/>'
    o += '<path d="M-24 -52Q-10 -68 8 -68M-12 -48Q4 -62 26 -63M6 -47Q20 -55 36 -50" fill="none" stroke="#4a3a32" stroke-width="2.5"/>'
    brow = {'smile':'M-24 -14Q-15 -17 -5 -15M5 -15Q15 -17 24 -14','wow':'M-24 -19Q-15 -23 -5 -20M5 -20Q15 -23 24 -19','grit':'M-24 -18L-5 -12M24 -18L5 -12'}[mood]
    o += f'<path d="{brow}" fill="none" stroke="{hair}" stroke-width="4.5"/>'
    for ex in (-14, 14):
        o += (f'<path d="M{ex-8.5} -3Q{ex} -12 {ex+8.5} -3Q{ex} 6 {ex-8.5} -3Z" fill="#fff" stroke="none"/><circle cx="{ex}" cy="-3" r="4.6" fill="#3a1f12" stroke="none"/>'
              f'<circle cx="{ex+1.6}" cy="-4.8" r="1.4" fill="#fff" stroke="none"/><path d="M{ex-9.5} -3Q{ex} -13 {ex+9.5} -3" fill="none" stroke-width="2.6"/>')
    o += f'<path d="M2 4Q4 13 -3 14" fill="none" stroke="{shade}" stroke-width="2.6"/>'
    # short beard hugging the jaw, fuller on the chin, cheeks clear
    o += '<path d="M-32 0C-31 20 -27 30 -20 40C-13 49 -7 53 0 53S13 49 20 40C27 30 31 20 32 0L29 8C28 22 22 31 14 37Q7 40 0 38Q-7 40 -14 37C-22 31 -28 22 -29 8Z" fill="#33241c" stroke="none" opacity="0.52"/>'
    o += f'<path d="M-13 42Q-6 39 0 41Q6 39 13 42C10 49 6 53 0 53S-10 49 -13 42Z" fill="{hair}" stroke="none" opacity="0.9"/>'
    o += {'smile':'<g stroke="none"><path d="M-10 29Q-5 26 0 28Q5 26 10 29Q0 31 -10 29Z" fill="#b06a62"/><path d="M-10 29Q0 31 10 29Q6 35 0 35S-6 35 -10 29Z" fill="#cd857a"/><path d="M-11 28.5Q0 32 11 28.5" fill="none" stroke="#6e342f" stroke-width="1.6"/></g>',
          'wow':'<ellipse cx="0" cy="31" rx="6" ry="6" fill="#6d1b27" stroke-width="2.5"/>',
          'grit':'<path d="M-11 27H11V33H-11ZM-4 27V33M4 27V33" fill="#fff" stroke-width="2"/>'}[mood]
    o += f'<path d="M0 22C-5 19 -12 20 -16 27C-10 24 -5 24 0 25C5 24 10 24 16 27C12 20 5 19 0 22Z" fill="{hair}" stroke="none" opacity="0.92"/>'
    # drawstrings
    o += '<path d="M-13 74L-15 104M13 74L15 104" stroke="#e8e8e8" stroke-width="4" fill="none"/>'
    if laptop:
        o += f'<path d="M-50 96H50L60 146H-60Z" fill="#d8dde6"/><circle cx="0" cy="120" r="9" fill="{GRN}"/>'
    return o + '</g>'

def villain(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="4" stroke-linecap="round">'
            '<path d="M-30 -46L-46 -76M30 -46L46 -76M-52 -6L-84 -18M52 -6L84 -18M-50 22L-80 40M50 22L80 40" fill="none"/>'
            f'<ellipse rx="56" ry="52" fill="#8e44ad"/><circle cx="-20" cy="-14" r="15" fill="{YEL}"/><circle cx="20" cy="-14" r="15" fill="{YEL}"/><circle cx="-18" cy="-12" r="5" fill="{INK}"/><circle cx="18" cy="-12" r="5" fill="{INK}"/>'
            '<path d="M-38 -36L-6 -26M38 -36L6 -26" fill="none"/><path d="M-30 18Q0 6 30 18L20 34L10 22L0 36L-10 22L-20 34Z" fill="#fff"/></g>')

def shake(inner):
    return ('<g><animateTransform attributeName="transform" type="translate" values="0 0;9 -4;-9 3;6 2;0 0" dur=".7s" repeatCount="indefinite"/>'
            + inner + '</g>')

def panel(i, x, y, w, h, bg, inner, dots='#000', rays=None):
    o = f'<clipPath id="p{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#p{i})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>'
    if rays:
        cx, cy = rays
        for k in range(0, 360, 15):
            a, c = math.radians(k), math.radians(k+6)
            o += f'<path d="M{cx} {cy}L{cx+math.cos(a)*1400:.0f} {cy+math.sin(a)*1400:.0f}L{cx+math.cos(c)*1400:.0f} {cy+math.sin(c)*1400:.0f}Z" fill="#fff" opacity="0.3"/>'
    o += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dots)" opacity="0.16"/>{inner}</g>'
    return o + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="6"/>'

def save(name, w, h, body, label):
    POP[0] = 0
    defs = f'<defs><pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="4.5" cy="4.5" r="2" fill="{INK}"/></pattern></defs>'
    open(f'{OUT}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">{defs}<rect width="{w}" height="{h}" fill="{PAPER}"/>{body}</svg>')

def title(s, fill=RED):
    return f'<rect x="14" y="14" width="972" height="64" fill="{fill}" stroke="{INK}" stroke-width="6"/>' + H(s, 500, 62, 42, YEL)

