#!/usr/bin/env python3
"""Small tweak on top of the original author's build:
  * Evil Snake Lord always appears after White Lady (LOCAL_SNAKE_LORD_CHANCE = 1)
  * Gacha balls give a boss card 10% of the time (all three balls)
  * Gear, cards, eggs and jewels are credited the moment they drop (no pickup, no popup)
Run from the repository root:  python3 tools/patch_snake_cards.py
Re-runnable: it always starts again from the committed (git HEAD) version of the bundle."""
import base64, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
GAME = ROOT / 'ro-survivors-frontend-2026-12-02'
BUNDLE = GAME / 'build' / 'main-B5fPZH1M.js'
rel = BUNDLE.relative_to(ROOT).as_posix()
try:
    src = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=ROOT, check=True, capture_output=True).stdout.decode('utf8')
except Exception:
    src = BUNDLE.read_text('utf8')

def once(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit(f'PATCH FAILED [{label}]: expected 1 match, found {n}')
    src = src.replace(old, new)

once('const localFestivalCardRates=[.01,.02,.02];',
     'const localFestivalCardRates=[.1,.1,.1];const LOCAL_SNAKE_LORD_CHANCE=1;', 'card rates')
once('Math.random()<(incense?$b.incenseChance:m.rare.chance)',
     'Math.random()<(incense?$b.incenseChance:LOCAL_SNAKE_LORD_CHANCE)', 'snake lord roll')
once('G(((_=(A=pt.louyang)==null?void 0:A.rare)==null?void 0:_.chance)??0)',
     'G(LOCAL_SNAKE_LORD_CHANCE)', 'ui text')

# --- auto-credit: gear / cards / eggs / jewels count the moment they drop (no pickup, no reveal popup) ---
once('dropPickup(e,t,s,n,o=0,i=-1,r="",l=!1){if(!l&&this.walk&&',
     'dropPickup(e,t,s,n,o=0,i=-1,r="",l=!1){'
     'if(this.localStageLoot&&!l&&(e==="loot"||e==="card"||e==="egg")){'
     'this.collect({kind:e,ref:o,quality:i,src:r,value:n},void 0,!0);'
     'H.play("bs_refinesuccess",.3);'
     'if(e==="loot")this.events.onLoot(`${Ue[Math.max(0,i)].name}: ${kt(o)}`,Math.max(0,i));'
     'else if(e==="card")this.events.onLoot(`\u00a1${jt(o)}!`,Gn);'
     'return}'
     'if(!l&&this.walk&&', 'auto-credit gear/card/egg')
once('this.spawnJewelPickup(enemy.x+(statRoll*7%1-.5)*60,enemy.y-10,f_({color:"g",what,quality}),enemyId);',
     '{const jkey=f_({color:"g",what,quality}),jw=na(jkey);'
     'if(this.localStageLoot){if(jw){this.runJewels.push(jkey);H.play("bs_refinesuccess",.3);'
     'this.events.onLoot(`${Ue[jw.quality].name}: ${Yn(jw)}`,jw.quality)}}'
     'else this.spawnJewelPickup(enemy.x+(statRoll*7%1-.5)*60,enemy.y-10,jkey,enemyId)}', 'auto-credit jewel')
BUNDLE.write_text(src, 'utf8')

sw = GAME / 'sw.js'
t = sw.read_text('utf8')
m = re.search(r"JSON\.parse\(atob\('([^']+)'\)\)", t)
pre = json.loads(base64.b64decode(m.group(1)))
for e in pre:
    if e[0] == 'build/main-B5fPZH1M.js':
        e[1] = len(src.encode('utf8'))
t = t.replace(m.group(1), base64.b64encode(json.dumps(pre, separators=(',', ':')).encode()).decode())
t = re.sub(r"const SHELL = '[^']+';", "const SHELL = 'ro-shell-7b70aeb3c531-snake2';", t)
sw.write_text(t, 'utf8')
print('OK', len(src.encode('utf8')), 'bytes')
