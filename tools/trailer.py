"""Release media from DuckStation captures of the patched build (tools/debug/cap.py -> work/cap/*.mp4).
trailer.py shots   -> docs/media/NN_name.png
trailer.py gif     -> docs/media/monster-race-en.gif, at most 1 MB
trailer.py trailer -> dist/monster-race-en-trailer.mp4, 1920x1080 30 fps; the music is the Golden Cup race itself, so race2 shots keep their own second
Needs ffmpeg and gifsicle."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
W, H, GW, FPS = 1920, 1080, 1440, 30
NAVY, ORANGE, YELLOW, WHITE = (24, 32, 120), (255, 150, 0), (255, 214, 40), (255, 255, 255)
FONT = 'tools/font/LilitaOne.ttf'
cup = {'issie': 'cup2', 'greatest': 'cup1', 'sue': 'cup0', 'rookie': 'cup5', 'dondon': 'cup6', 'origin': 'cup7', 'lute': 'cup4', 'billy': 'cup3', 'honest': 'cup8', 'best': 'cup9'}

SHOTS = [('01_title', 'title', 16), ('02_map', 'map', 10), ('03_race_intro', 'race', 29.3), ('04_race', 'race', 49.5), ('05_lesson', 'lesson', 14.4), ('06_cup', cup['greatest'], 11.8),
         ('07_cup2', cup['best'], 12.6), ('08_status', 'menu', 9.5), ('09_species', 'dex2', 3), ('10_mix', 'mix', 1), ('11_town', 'town', 9), ('12_staff', 'staff', 6)]
GIF = [(cup['greatest'], 9.8, 1.9), ('race', 52, 2.0), ('mix', 0.4, 1.0), ('menu', 8.4, 2.6), (cup['best'], 9.3, 1.8)]


def frames(clip, at, sec, fps, w, h):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(at), '-i', f'work/cap/{clip}.mp4', '-vf', f'fps={fps},scale=2560:1920:flags=neighbor,scale={w}:{h}:flags=lanczos', '-frames:v', str(max(1, round(sec * fps))),
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, check=True).stdout
    n = len(p) // (w * h * 3); assert n == max(1, round(sec * fps)), (clip, at, n); return [Image.frombytes('RGB', (w, h), p[i * w * h * 3:(i + 1) * w * h * 3]) for i in range(n)]


def framed(im):
    out = Image.new('RGB', (W, H), NAVY); x = (W - GW) // 2; ImageDraw.Draw(out).rectangle((x - 12, 0, x + GW + 11, H), fill=ORANGE); out.paste(im, (x, 0)); return out


def card(*lines):
    im = Image.new('RGB', (W, H), (40, 120, 230)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 70), fill=NAVY); d.rectangle((0, H - 70, W, H), fill=NAVY)
    gap = 34; y = (H - sum(s + gap for _, s, _ in lines) + gap) // 2
    for t, s, c in lines: d.text((W // 2, y + s // 2), t, c, ImageFont.truetype(FONT, s), 'mm', stroke_width=max(3, s // 14), stroke_fill=NAVY); y += s + gap
    return im


INTRO = 16.45; MUSIC = 33.95                                                    # race2: cup jingle with the title card, then the race music
OPEN = [('card', (('Koei  -  PlayStation  -  1998', 54, WHITE), ('Monster Race', 200, YELLOW), ('Now in English!', 96, WHITE)), 2.6), ('title', 15.0, 2.6), ('race2', INTRO, 6.2)]
BED = [('race2', None, 5.0), ('town', 7.0, 3.0), ('mix', 0.2, 2.4), ('menu', 8.3, 5.0), ('dex2', 1.0, 2.2),
       ('card', (('The whole game in English', 120, YELLOW), ('story, menus and race commentary', 64, WHITE)), 2.0),
       ('race2', None, 7.0), ('card', (('Every cup title redrawn', 130, YELLOW), ('logos, icons, signs and labels too', 64, WHITE)), 2.0)]
BED += [(cup[c], t, 1.5) for c, t in (('greatest', 11.0), ('sue', 12.3), ('rookie', 12.6), ('origin', 15.2), ('lute', 11.6), ('best', 11.6))]
BED += [('race', 53.0, 4.5), ('staff', 4.0, 2.2), ('race2', None, 5.0),
        ('card', (('Monster Race', 170, YELLOW), ('English patch v1.0', 84, WHITE), ('github.com/second-save/monster-race-en', 72, WHITE), ('', 10, WHITE),
                  ('Fan translation by Second Save', 50, WHITE), ('Patch only: bring your own copy of the game', 44, WHITE)), 8)]


def trailer():
    os.makedirs('dist', exist_ok=True); out = 'dist/monster-race-en-trailer.mp4'; a = OPEN[0][2] + OPEN[1][2]; b = a + OPEN[2][2]; n = b + sum(s for *_, s in BED)
    fc = (f'[1:a]atrim={INTRO}:{INTRO + OPEN[2][2] + .3},asetpts=PTS-STARTPTS,afade=out:st={OPEN[2][2] - .3}:d=0.6,adelay={round(a * 1000)}:all=1[i];[1:a]atrim={MUSIC}:{MUSIC + n - b},asetpts=PTS-STARTPTS,afade=in:d=0.05,adelay={round(b * 1000)}:all=1[m];'
          f'[2:a]atrim=3.8:9.4,asetpts=PTS-STARTPTS,afade=out:st=4.7:d=0.9[t];[t][i][m]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.89:level=0,afade=out:st={n - 3}:d=3[o]')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'work/cap/race2.mp4', '-i', 'work/cap/title.mp4', '-filter_complex', fc,
                          '-map', '0:v', '-map', '[o]', '-t', str(n), '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    now = 0; T = OPEN + BED; black = Image.new('RGB', (W, H))
    for k, (c, at, sec) in enumerate(T):
        if c == 'race2' and at is None: at = MUSIC + now - b                     # in step with its own sound
        L = [card(*at)] * round(sec * FPS) if c == 'card' else [framed(x) for x in frames(c, at, sec, FPS, GW, H)]
        for i, im in enumerate(L):
            f = min((i + 1) / 10 if k == 0 else 1, (len(L) - i) / 20 if k == len(T) - 1 else 1); p.stdin.write((Image.blend(black, im, f) if f < 1 else im).tobytes())
        print(f'{now:5.1f} {c} {at if c != "card" else at[0][0]}'); now += sec
    p.stdin.close(); assert p.wait() == 0, 'ffmpeg failed'; print(out, round(n, 1), 's', os.path.getsize(out))


def shots():
    os.makedirs('docs/media', exist_ok=True)
    for name, c, t in SHOTS: frames(c, t, 0, 30, 640, 480)[0].quantize(256, dither=Image.NONE).save(f'docs/media/{name}.png', optimize=True)


def gif():
    os.makedirs('work/gif', exist_ok=True); os.makedirs('docs/media', exist_ok=True); out = 'docs/media/monster-race-en.gif'
    fr = [x for c, t, s in GIF for x in frames(c, t, s, 10, 400, 300)]; pal = Image.new('RGB', (1600, 1200))
    for i in range(16): pal.paste(fr[i * len(fr) // 16], (i % 4 * 400, i // 4 * 300))
    pal = pal.quantize(128); fr = [x.quantize(palette=pal, dither=Image.NONE) for x in fr]
    fr[0].save('work/gif/raw.gif', save_all=True, append_images=fr[1:], duration=100, loop=0)
    for lossy in range(0, 201, 20):
        subprocess.run(['gifsicle', '-O3', f'--lossy={lossy}', 'work/gif/raw.gif', '-o', out], check=True, stderr=subprocess.DEVNULL)
        if os.path.getsize(out) <= 1_000_000: return print(out, os.path.getsize(out), 'lossy', lossy, len(fr), 'frames')
    raise SystemExit(f'GIF is over 1 MB ({os.path.getsize(out)}): shorten it')


if __name__ == '__main__': {'shots': shots, 'gif': gif, 'trailer': trailer}[sys.argv[1]]()
