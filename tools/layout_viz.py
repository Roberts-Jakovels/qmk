#!/usr/bin/env python3
"""Render the rj1 keymap as one self-contained HTML page (styled like the rn-aquarium frontend).

Usage: tools/layout_viz.py [keymap.c] [out.html]
Default: reads the rj1 keymap.c and writes layout.html next to this repo's README.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "keyboards/keebio/iris/rev2/keymaps/rj1/keymap.c"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "layout.html"

# Iris rev2 LAYOUT order: rows of 12, 12, 12, 14 (centre keys at idx 6,7), then 3+3 thumbs.
# x/y in key units. Left half x=0..5 (+6 centre), right half x=9..14 (+8 centre).
def positions():
    pos = []
    for r in range(3):
        pos += [(c, r) for c in range(6)] + [(9 + c, r) for c in range(6)]
    pos += [(c, 3) for c in range(6)] + [(6, 3), (8, 3)] + [(9 + c, 3) for c in range(6)]
    pos += [(3, 4.3), (4, 4.5), (5, 4.7), (9, 4.7), (10, 4.5), (11, 4.3)]
    return pos

LABEL = {
    "GESC": "Esc/`", "BSPC": "Bksp", "DEL": "Del", "TAB": "Tab", "LSFT": "Shift", "RSFT": "Shift",
    "LCTL": "Ctrl", "LGUI": "Win", "RALT": "AltGr", "SPC": "Space", "ENT": "Enter", "CAPS": "Caps",
    "HOME": "Home", "END": "End", "PGUP": "PgUp", "PGDN": "PgDn", "UP": "↑", "DOWN": "↓", "LEFT": "←", "RGHT": "→",
    "SCLN": ";", "QUOT": "'", "COMM": ",", "DOT": ".", "SLSH": "/", "BSLS": "\\", "MINS": "-", "EQL": "=",
    "LBRC": "[", "RBRC": "]", "GRV": "`", "TILD": "~", "EXLM": "!", "AT": "@", "HASH": "#", "DLR": "$",
    "PERC": "%", "CIRC": "^", "AMPR": "&", "ASTR": "*", "LPRN": "(", "RPRN": ")", "UNDS": "_", "PLUS": "+",
    "PIPE": "|", "LCBR": "{", "RCBR": "}", "VOLU": "Vol+", "VOLD": "Vol−", "MUTE": "Mute",
    "MPRV": "⏮", "MNXT": "⏭", "MPLY": "⏯", "MSTP": "⏹", "NO": "", "TRNS": "▽",
    "QK_BOOT": "BOOT", "EE_CLR": "EE clr", 
    
}
BIS = {"BIS_U": "↑ top", "BIS_D": "↓ bottom", "BIS_L": "← left", "BIS_R": "→ right",
       "BIS_RST": "clear", "BIS_CLK": "L-click", "BIS_RCL": "R-click"}

def split_args(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(": depth += 1
        if ch == ")": depth -= 1
        if ch == "," and depth == 0: out.append(cur.strip()); cur = ""
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out

def describe(code):
    """-> (label, kind). kind drives colour: layer, mouse, danger, trans, none, key."""
    if code in BIS: return BIS[code], "mouse"
    m = re.fullmatch(r"(MO|TG|TO)\((\w+|\d+)\)", code)
    if m: return f"{m.group(1)} {m.group(2).strip('_').lower()}", "layer"
    name = re.sub(r"^(KC_|QK_)", "", code) if code not in ("QK_BOOT", "QK_GESC") else code
    if code in ("QK_GESC",): name = "GESC"
    kind = "key"
    if code == "KC_TRNS": kind = "trans"
    elif code == "KC_NO": kind = "none"
    elif code in ("QK_BOOT", "EE_CLR"): kind = "danger"
    key = code if code in LABEL else name
    m = re.fullmatch(r"P(\d)", name)
    if m: return "kp " + m.group(1), kind
    return LABEL.get(key, LABEL.get(name, name if len(name) > 1 else name.upper())), kind

src = SRC.read_text()
layer_names = re.search(r"enum layers\s*{([^}]*)}", src).group(1)
layer_names = [n.strip().lstrip("_").lower() for n in layer_names.split(",") if n.strip()]
layers = []
for m in re.finditer(r"\[(_\w+)\]\s*=\s*LAYOUT\(", src):
    i, depth = m.end(), 1
    while depth:
        depth += {"(": 1, ")": -1}.get(src[i], 0); i += 1
    keys = split_args(re.sub(r"//.*", "", src[m.end():i - 1]))
    assert len(keys) == 56, f"{m.group(1)}: expected 56 keys, got {len(keys)}"
    layers.append((m.group(1).lstrip("_").lower(), keys))
assert [n for n, _ in layers] == layer_names, "layer enum and LAYOUT blocks differ"

pos = positions()
data = [{"name": n, "keys": [dict(code=k, **dict(zip(("label", "kind"), describe(k)))) for k in ks]} for n, ks in layers]
page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>rj1 layout</title>
<style>
:root{--bg:#0d0d0d;--fg:#e6e6e6;--dim:#999;--line:#555;--accent:#d77757;--dutc:#4da3ff;--ok:#4eba65;--err:#ff6b80;--u:56px}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.4 ui-monospace,"JetBrains Mono","Fira Code",Menlo,Consolas,monospace}
#bar{display:flex;align-items:center;gap:12px;background:var(--accent);color:#000;font-size:18px;font-weight:700;padding:6px 12px}
#tabs{display:flex}
#tabs button{font:inherit;background:var(--bg);color:var(--dim);border:1px solid var(--line);border-top:0;padding:8px 18px;cursor:pointer}
#tabs button:hover{color:var(--fg)}
#tabs button.act{background:var(--accent);color:#000;font-weight:700;border-color:var(--accent)}
#board{position:relative;margin:28px auto;border:1px solid var(--line);padding:16px}
.k{position:absolute;width:calc(var(--u) - 4px);height:calc(var(--u) - 4px);display:flex;align-items:center;justify-content:center;text-align:center;
  background:#333;color:#ddd;border:2px solid var(--bg);outline:1px solid #444;font-size:13px;line-height:1.1;overflow:hidden;cursor:default}
.k.key{background:#242424}
.k.none{background:#141414;outline-color:#222}
.k.trans{background:#141414;color:#555}
.k.layer{background:var(--accent);color:#000;font-weight:700}
.k.mouse{background:var(--dutc);color:#000;font-weight:700}
.k.danger{background:var(--err);color:#000;font-weight:700}
.k:hover{outline:2px solid var(--fg)}
.k.on{background:var(--ok);color:#000;font-weight:700;outline-color:var(--ok)}
#test{margin:0 auto 18px;width:max-content;max-width:90vw;text-align:center;color:var(--dim);font-size:12px}
#test b{color:var(--ok)}
#legend{display:flex;gap:16px;justify-content:center;flex-wrap:wrap;color:var(--dim);font-size:12px;margin-bottom:24px}
#legend i{display:inline-block;width:12px;height:12px;margin-right:6px;vertical-align:-1px}
#raw{text-align:center;color:var(--dim);font-size:12px;height:18px}
</style></head><body>
<div id="bar">rj1 · Keebio Iris rev2</div><div id="tabs"></div>
<div id="board"></div><div id="raw"></div>
<div id="test">Key tester: click the page, then press keys on the keyboard. <span id="ev"></span></div>
<div id="legend"><span><i style="background:#242424"></i>key</span><span><i style="background:#141414"></i>▽ transparent / unused</span>
<span><i style="background:var(--accent)"></i>layer key</span><span><i style="background:var(--dutc)"></i>bisect mouse</span>
<script>
const LAYERS=__DATA__, POS=__POS__, U=56;
const board=document.getElementById('board'), tabs=document.getElementById('tabs'), raw=document.getElementById('raw');
board.style.width=(15*U+32)+'px'; board.style.height=(5.7*U+32)+'px';
let show=function(n){
  [...tabs.children].forEach((b,i)=>b.classList.toggle('act',i===n));
  board.replaceChildren(...LAYERS[n].keys.map((k,i)=>{
    const d=document.createElement('div'); d.className='k '+k.kind; d.textContent=k.label;
    d.style.left=(16+POS[i][0]*U)+'px'; d.style.top=(16+POS[i][1]*U)+'px';
    d.onmouseenter=()=>raw.textContent=k.code; d.onmouseleave=()=>raw.textContent=''; return d;}));
  location.hash=LAYERS[n].name;
};
LAYERS.forEach((l,i)=>{const b=document.createElement('button');b.textContent=l.name;b.onclick=()=>show(i);tabs.append(b)});
show(Math.max(0,LAYERS.findIndex(l=>'#'+l.name===location.hash)));
// Key tester: map browser KeyboardEvent.code (+shift) to QMK keycode names and light the keys up.
const BASE={Escape:['KC_GESC','QK_GESC'],Backspace:['KC_BSPC'],Tab:['KC_TAB'],ShiftLeft:['KC_LSFT'],ShiftRight:['KC_RSFT'],
 ControlLeft:['KC_LCTL'],MetaLeft:['KC_LGUI'],AltRight:['KC_RALT'],AltLeft:['KC_LALT'],Space:['KC_SPC'],Enter:['KC_ENT'],
 Delete:['KC_DEL'],CapsLock:['KC_CAPS'],Home:['KC_HOME'],End:['KC_END'],PageUp:['KC_PGUP'],PageDown:['KC_PGDN'],
 ArrowUp:['KC_UP'],ArrowDown:['KC_DOWN'],ArrowLeft:['KC_LEFT'],ArrowRight:['KC_RGHT'],Semicolon:['KC_SCLN'],Quote:['KC_QUOT'],
 Comma:['KC_COMM'],Period:['KC_DOT'],Slash:['KC_SLSH'],Backslash:['KC_BSLS'],Minus:['KC_MINS'],Equal:['KC_EQL'],
 BracketLeft:['KC_LBRC'],BracketRight:['KC_RBRC'],Backquote:['KC_GRV'],
 AudioVolumeUp:['KC_VOLU'],AudioVolumeDown:['KC_VOLD'],AudioVolumeMute:['KC_MUTE'],VolumeUp:['KC_VOLU'],VolumeDown:['KC_VOLD'],VolumeMute:['KC_MUTE'],
 MediaTrackNext:['KC_MNXT'],MediaTrackPrevious:['KC_MPRV'],MediaPlayPause:['KC_MPLY'],MediaStop:['KC_MSTP'],
 NumpadAdd:['KC_PPLS'],NumpadSubtract:['KC_PMNS']};
for(let i=0;i<10;i++){BASE['Digit'+i]=['KC_'+i];BASE['Numpad'+i]=['KC_P'+i]}
for(const c of 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')BASE['Key'+c]=['KC_'+c];
for(let i=1;i<=12;i++)BASE['F'+i]=['KC_F'+i];
// shifted keycodes the board sends as Shift+key (KC_EXLM is Shift+1 on the wire)
const SHIFT={Digit1:'KC_EXLM',Digit2:'KC_AT',Digit3:'KC_HASH',Digit4:'KC_DLR',Digit5:'KC_PERC',Digit6:'KC_CIRC',Digit7:'KC_AMPR',
 Digit8:'KC_ASTR',Digit9:'KC_LPRN',Digit0:'KC_RPRN',Minus:'KC_UNDS',Equal:'KC_PLUS',Backquote:'KC_TILD',Backslash:'KC_PIPE',
 BracketLeft:'KC_LCBR',BracketRight:'KC_RCBR'};
const MODS=new Set(['KC_LSFT','KC_RSFT','KC_LCTL','KC_LGUI','KC_LALT','KC_RALT']);
const down=new Map(); let cur=0; // event.code -> keycode names
function names(e){return e.shiftKey&&SHIFT[e.code]?[SHIFT[e.code]]:[...(BASE[e.code]||[])]}
function paint(){
  const on=new Set([...down.values()].flat());
  // follow the layer: if nothing pressed is on this layer, jump to the first layer that has it
  // modifiers are ignored here: Shift+= (KC_PLUS) sends Shift first, which must not pull us off the layer
  const real=new Set([...on].filter(c=>!MODS.has(c)));
  if(real.size&&!LAYERS[cur].keys.some(k=>real.has(k.code))){const j=LAYERS.findIndex(l=>l.keys.some(k=>real.has(k.code))); if(j>=0)show(j)}
  [...board.children].forEach((d,i)=>d.classList.toggle('on',on.has(LAYERS[cur].keys[i].code)));
}
const _show=show; show=n=>{cur=n;_show(n);paint()};
document.addEventListener('keydown',e=>{e.preventDefault(); down.set(e.code,names(e)); document.getElementById('ev').innerHTML='<b>'+e.code+'</b> → '+(names(e).join(' / ')||'unmapped'); paint()});
document.addEventListener('keyup',e=>{e.preventDefault(); down.delete(e.code); paint()});
addEventListener('blur',()=>{down.clear();paint()});
</script></body></html>"""
OUT.write_text(page.replace("__DATA__", json.dumps(data)).replace("__POS__", json.dumps(pos)))
print(f"wrote {OUT} ({len(layers)} layers: {', '.join(n for n, _ in layers)})")
