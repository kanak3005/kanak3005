# Generates assets/developer-drawing.gif (needs: pip install pillow)
import math, os
from PIL import Image, ImageDraw

W, H, S = 720, 400, 2          # output size, supersampling for smooth lines
BG = (13, 17, 35)
CYAN, PURPLE, BLUE = (34, 211, 238), (167, 139, 250), (96, 165, 250)
GREEN, ORANGE, WHITE = (74, 222, 128), (251, 146, 60), (226, 232, 240)

def line(*p): return list(p)
def arc(cx, cy, rx, ry, a, b, n=60):
    return [(cx + rx*math.cos(math.radians(a+(b-a)*i/n)),
             cy + ry*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def bez(p0, p1, p2, p3, n=30):
    out = []
    for i in range(n+1):
        t = i/n; u = 1-t
        out.append(tuple(u**3*p0[k] + 3*u*u*t*p1[k] + 3*u*t*t*p2[k] + t**3*p3[k] for k in (0, 1)))
    return out

# (colour, width, points), listed in the order the pen draws them
strokes = []
def add(c, pts, w=6): strokes.append((c, w, pts))

# 1. cat head and ears
add(CYAN, bez((300,208),(262,190),(260,140),(281,112)) + line((281,112),(284,52),(326,88))
    + bez((326,88),(348,80),(372,80),(394,88)) + line((394,88),(436,52),(439,112))
    + bez((439,112),(460,140),(458,190),(420,208)))
# 2. face
add(WHITE, arc(326,140,7,10,-90,270), 6)
add(WHITE, arc(394,140,7,10,-90,270), 6)
add(ORANGE, line((353,159),(367,159),(360,167),(353,159)), 4)
add(WHITE, arc(348,169,12,9,0,180) , 4)
add(WHITE, arc(372,169,12,9,0,180), 4)
for y1, y2 in ((157,150),(173,177)):
    add(PURPLE, line((308,y1+5),(246,y2)), 3)
    add(PURPLE, line((412,y1+5),(474,y2)), 3)
# 3. laptop with a </> logo, and paws
add(BLUE, line((272,208),(448,208),(432,312),(288,312),(272,208)))
add(BLUE, line((236,312),(484,312),(470,334),(250,334),(236,312)))
add(GREEN, line((336,240),(316,260),(336,280)), 5)
add(GREEN, line((370,236),(350,284)), 5)
add(GREEN, line((384,240),(404,260),(384,280)), 5)
add(CYAN, arc(262,304,20,17,160,380), 5)
add(CYAN, arc(458,304,20,17,160,380), 5)
# 4. tail
add(CYAN, bez((484,320),(560,335),(575,270),(535,262)) + bez((535,262),(505,260),(510,295),(535,292)))
# 5. terminal window
add(PURPLE, line((52,70),(196,70),(196,170),(52,170),(52,70)), 4)
add(PURPLE, line((52,94),(196,94)), 3)
for x, c in ((66,ORANGE),(82,GREEN),(98,CYAN)): add(c, arc(x,82,3,3,0,360), 4)
add(GREEN, line((68,112),(82,124),(68,136)), 4)
add(GREEN, line((92,138),(122,138)), 4)
add(WHITE, line((68,152),(160,152)), 3)
# 6. git branch
add(GREEN, arc(590,70,11,11,90,450), 4)
add(GREEN, line((590,81),(590,159)), 4)
add(GREEN, arc(590,170,11,11,-90,270), 4)
add(GREEN, bez((590,135),(590,105),(640,125),(640,103)), 4)
add(GREEN, arc(640,92,11,11,90,450), 4)
# 7. braces
add(ORANGE, bez((120,220),(92,220),(112,262),(84,264)) + bez((84,264),(112,266),(92,308),(120,308)), 5)
add(ORANGE, bez((150,220),(178,220),(158,262),(186,264)) + bez((186,264),(158,266),(178,308),(150,308)), 5)
# 8. coffee mug
add(WHITE, line((594,270),(600,332),(646,332),(652,270),(594,270)), 4)
add(WHITE, arc(652,292,16,15,-90,90), 4)
for x in (612,634): add(PURPLE, bez((x,258),(x-12,242),(x+12,232),(x,214)), 3)
# 9. sparkles and ground
for x, y, r, c in ((235,55,13,ORANGE),(495,48,10,PURPLE),(530,190,8,CYAN),(214,200,7,BLUE),(672,190,9,ORANGE)):
    add(c, line((x-r,y),(x+r,y)), 3); add(c, line((x,y-r),(x,y+r)), 3)
add(BLUE, line((60,360),(660,360)), 3)

def length(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))

def pen_stroke(d, c, w, pts):
    q = [(x*S, y*S) for x, y in pts]
    d.line(q, fill=c, width=w*S, joint='curve')
    for x, y in (q[0], q[-1]):   # round caps
        r = w*S/2; d.ellipse((x-r, y-r, x+r, y+r), fill=c)

def cut(pts, dist):             # the first `dist` pixels of a stroke
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b)
        if l >= dist:
            t = dist/l if l else 0
            out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)); break
        out.append(b); dist -= l
    return out

def frame(drawn):
    img = Image.new('RGB', (W*S, H*S), BG); d = ImageDraw.Draw(img); tip = None
    for c, w, pts in strokes:
        l = length(pts)
        if drawn <= 0: break
        part = pts if drawn >= l else cut(pts, drawn)
        pen_stroke(d, c, w, part)
        if drawn < l: tip = (part[-1], c)
        drawn -= l
    if tip:                     # digital pen following the line
        (x, y), c = tip; x *= S; y *= S
        d.polygon([(x,y),(x+8*S,y-20*S),(x+20*S,y-8*S)], fill=WHITE)
        d.line([(x+16*S,y-16*S),(x+36*S,y-36*S)], fill=c, width=13*S)
        d.ellipse((x-4*S,y-4*S,x+4*S,y+4*S), fill=c)
    return img.resize((W, H), Image.LANCZOS)

total = sum(length(s[2]) for s in strokes)
N = 150
frames = [frame(0)] + [frame(total*i/N) for i in range(1, N+1)] + [frame(total+1)]
times = [500] + [50]*N + [3500]   # blank, drawing (7.5 s), finished picture
pal = frames[-1].quantize(colors=64, method=Image.MEDIANCUT)
frames = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
out = os.path.join(os.path.dirname(__file__), '..', 'assets', 'developer-drawing.gif')
frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True)
