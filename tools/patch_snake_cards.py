#!/usr/bin/env python3
"""Small tweak on top of the original author's build:
  * Evil Snake Lord always appears after White Lady (LOCAL_SNAKE_LORD_CHANCE = 1)
  * Gacha balls give a boss card 40% of the time (all three balls)
  * Gear, cards, eggs and jewels are credited the moment they drop (pickup is visual only, no popup)
  * Jewel drop rate is 100% on easy difficulty too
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
     'const localFestivalCardRates=[.4,.4,.4];const LOCAL_SNAKE_LORD_CHANCE=1;', 'card rates')
once('Math.random()<(incense?$b.incenseChance:m.rare.chance)',
     'Math.random()<(incense?$b.incenseChance:LOCAL_SNAKE_LORD_CHANCE)', 'snake lord roll')
once('G(((_=(A=pt.louyang)==null?void 0:A.rare)==null?void 0:_.chance)??0)',
     'G(LOCAL_SNAKE_LORD_CHANCE)', 'ui text')

# --- auto-credit: gear / cards / eggs / jewels count the moment they drop. They still lie on the ground
#     as a visual-only "drop" (picking it up only shows a toast: no credit, no reveal popup). ---
once('dropPickup(e,t,s,n,o=0,i=-1,r="",l=!1){if(!l&&this.walk&&',
     'dropPickup(e,t,s,n,o=0,i=-1,r="",l=!1){'
     'if(this.localStageLoot&&!l&&(e==="loot"||e==="card"||e==="egg")){'
     'this.collect({kind:e,ref:o,quality:i,src:r,value:n},void 0,!0);'
     'i=Math.max(0,i);n=e==="card"?1:0;e="drop"}'
     'if(!l&&this.walk&&', 'auto-credit gear/card/egg')
once('this.spawnJewelPickup(enemy.x+(statRoll*7%1-.5)*60,enemy.y-10,f_({color:"g",what,quality}),enemyId);',
     '{const jkey=f_({color:"g",what,quality});'
     'if(this.localStageLoot&&na(jkey))this.runJewels.push(jkey);'
     'this.spawnJewelPickup(enemy.x+(statRoll*7%1-.5)*60,enemy.y-10,jkey,enemyId)}', 'auto-credit jewel')
once('if(c&&this.localStageLoot)this.runJewels.push(e.jewel);', '', 'jewel no double credit')
once('if(roll(4)>=(easy?Kl:m_))return;', 'if(roll(4)>=m_)return;', 'easy jewel 100%')

BUNDLE.write_text(src, 'utf8')

# Refresh the service-worker manifest + cache name with the author's own script (CI checks the hash)
subprocess.run([sys.executable, str(ROOT / 'scripts' / 'update-precache.py')], check=True)
print('OK', len(src.encode('utf8')), 'bytes')
