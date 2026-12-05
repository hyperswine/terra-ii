#!/usr/bin/env python3
"""Generate docs/prototype/v1/: the implemented card set as HTML deck pages.

Reads the cards, decks, roles, auras, abilities and flavour text straight
from src/ (cards.fpr, balance.fpr, effects.fpr, flavor.fpr), so the pages
match what the game plays. Re-run after changing cards:

    python3 scripts/gen-v1-cards.py
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "docs", "prototype", "v1")


def read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


cards_src, bal_src, eff_src, flav_src = (read(n) for n in
                                         ("cards.fpr", "balance.fpr", "effects.fpr", "flavor.fpr"))

PASS = int(re.search(r"^pass = (\d+)\.", bal_src, re.M).group(1))
SOFT_ENV = 8 if PASS >= 2 else 4
MAX_ENV = 16 if PASS >= 2 else 10

CARDS = {}
for m in re.finditer(r'^cardOf (\d+) = Card \d+ "([^"]+)"\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\.',
                     cards_src, re.M):
    i, name, *nums = m.groups()
    cost, atk, df, gen, drain, kind, soft = map(int, nums)
    CARDS[int(i)] = dict(id=int(i), name=name, cost=cost, atk=atk, base_def=df,
                         gen=gen, drain=drain, kind=kind, soft=soft)


def health(kind, hp):
    if PASS == 4:
        return 2 * hp
    if PASS == 3 and kind == 0:
        return hp + 2
    return hp


def id_list(fn):
    m = re.search(rf"^{fn} id = L\.member id \[([\d,\s]+)\]", cards_src, re.M)
    return {int(x) for x in m.group(1).split(",")}


AIR = {int(x) for x in re.findall(r"id == (\d+)", re.search(r"^airWing id = (.*)$", cards_src, re.M).group(1))}
AA = {int(x) for x in re.findall(r"id == (\d+)", re.search(r"^antiAir id = (.*)$", cards_src, re.M).group(1))}
HEAVY = id_list("heavy")
INFANTRY = id_list("infantry")
MOVE2 = {int(x) for x in re.search(r"^moveAllowance id = .*?\[([\d,\s]+)\]", cards_src, re.M).group(1).split(",")}
DELIVERY = {int(x) for x in re.findall(r"id == (\d+)", re.search(r"^delivery id = (.*)$", bal_src, re.M).group(1))}

AURA = {}
for m in re.finditer(r"^auraOf (\d+)\s*= (Aura\w+)(?: (Sc\w+))? (\d+)\.", eff_src, re.M):
    AURA[int(m.group(1))] = (m.group(2), m.group(3), int(m.group(4)))
ABIL = {}
for m in re.finditer(r'^abilOf (\d+)\s*= Abil "([^"]+)"\s+(Sh\w+)\s+\((Ef\w+) (\d+)\)\s+(\d+)', eff_src, re.M):
    ABIL[int(m.group(1))] = (m.group(2), m.group(3), m.group(4), int(m.group(5)), int(m.group(6)))
FLAV = {int(m.group(1)): m.group(2) for m in re.finditer(r'^text (\d+) = "(.*)"\.', flav_src, re.M)}


def deck(var):
    expr = re.search(rf"^{var} = (.*?)\.\n", cards_src, re.M | re.S).group(1)
    out = {}
    for m in re.finditer(r"reps (\d+) (?:\(Bal\.copies (\d+) (\d+)\)|(\d+))", expr):
        k = int(m.group(1))
        n = int(m.group(4)) if m.group(4) else int(m.group(3) if PASS >= 1 else m.group(2))
        out[k] = out.get(k, 0) + n
    return out


FACTIONS = [
    dict(key="republic-vi", name="Republic VI", deck="deckRep", emblem="🏛️",
         motto="BALANCE · RESILIENCE · PROSPERITY", archetype="Balanced civic archetype · Led by Commander Jake",
         footer="Requisition forms must be submitted in triplicate.",
         theme=dict(accent="#8fb4e8", accent2="#2a5faa", dark="#060810", mid="#0c1018", plate="#101820",
                    steel="#1c2a3a", text="#c0d0e0", muted="#5a7088", line="#16202c", flav="#3a5068",
                    body="#90a8c0", inf="#2a6a9a", hvy="#3a5aba", sup="#2a7a5a", art="#7a6aaa")),
    dict(key="southern-empire", name="Southern Empire", deck="deckSou", emblem="⚔️",
         motto="CONQUER · ENDURE · DOMINATE", archetype="Aggressive veterancy archetype · Led by Lt. Maximillan",
         footer="Victory is not given. It is taken.",
         theme=dict(accent="#c8a040", accent2="#cc2200", dark="#0a0805", mid="#141008", plate="#1e1608",
                    steel="#2a2010", text="#e8d8a0", muted="#806840", line="#201808", flav="#4a3820",
                    body="#b8a070", inf="#8a5a10", hvy="#cc2200", sup="#4a6a00", art="#6a3000")),
    dict(key="automaton-network", name="Automaton Network", deck="deckNet", emblem="⚙️",
         motto="CALCULATE · ADAPT · DOMINATE", archetype="Precision infrastructure archetype · Fully synthetic",
         footer="Consensus reached unanimously across one authoritative process.",
         theme=dict(accent="#00c8ff", accent2="#ff8800", dark="#030508", mid="#0a1218", plate="#0e1820",
                    steel="#123040", text="#a0d0e8", muted="#3a7088", line="#10202a", flav="#2a4a58",
                    body="#80b8d0", inf="#006888", hvy="#cc4400", sup="#008844", art="#7a5ae0")),
    dict(key="human-continuity-project", name="Human Continuity Project", deck="deckAng", emblem="✴️",
         motto="ENDURE · ILLUMINATE · TRANSCEND", archetype="Defensive sustain archetype · Continuity above form",
         footer="Continuity achieved. Biological confirmation is no longer needed.",
         theme=dict(accent="#d0b060", accent2="#8090ff", dark="#050508", mid="#0e0e18", plate="#121220",
                    steel="#202838", text="#a8b0d0", muted="#5a6278", line="#1a1a2a", flav="#3e4460",
                    body="#9098b8", inf="#5060a0", hvy="#8040c0", sup="#2a7a6a", art="#a08030")),
]

SECTIONS = [
    ("infantry", "Infantry / Light", "ti-run"),
    ("heavy", "Heavy / Air", "ti-tank"),
    ("effect", "Artillery", "ti-crosshair"),
    ("support", "Support / Rear", "ti-building-factory-2"),
]


def section_of(c):
    if c["kind"] == 1:
        return "support"
    if c["kind"] == 2:
        return "effect"
    if c["id"] in HEAVY or c["id"] in AIR:
        return "heavy"
    return "infantry"


def icon_of(c):
    i = c["id"]
    if c["kind"] == 1:
        if i in AURA and AURA[i][0] == "AuraRepair":
            return "ti-tool", "repair"
        if c["gen"] > 0:
            return "ti-building-factory-2", "supply"
        return "ti-building", "support"
    if c["kind"] == 2:
        return "ti-crosshair", "artillery"
    if i in AIR:
        return "ti-plane", "air"
    if i in HEAVY:
        return "ti-tank", "heavy"
    if c["drain"] > 0 or i in MOVE2 and i not in INFANTRY:
        return "ti-truck", "vehicle"
    return "ti-run", "light"


def scope_text(scope):
    return {"ScAdj": "adjacent allies", "ScRow": "allies in its row",
            "ScAll": "all other allies", "ScSelf": "this unit"}[scope]


def aura_text(i):
    kind, scope, b = AURA[i]
    if kind == "AuraAtk":
        return "Aura", f"{scope_text(scope)} gain +{b} ATK."
    if kind == "AuraArmor":
        return "Aura", f"{scope_text(scope)} take {b} less damage from each hit."
    return "Repair aura", f"rear repair heals {1 + b} instead of 1 while this unit is in the rear."


def abil_text(i):
    name, shape, eff, amt, cost = ABIL[i]
    verb = "Deal" if eff == "EfDmg" else "Restore"
    what = {"ShEnemySplash": f"{amt} damage to the target and its adjacent units in that row",
            "ShEnemyRow": f"{amt} damage to each enemy in the selected row",
            "ShEnemy": f"{amt} damage to one enemy",
            "ShAllAllies": f"{amt} HP to every ally",
            "ShAlly": f"{amt} HP to one ally"}[shape]
    price = "free" if cost == 0 else f"{cost} supply"
    return f"{name} ({price})", f"{verb} {what}. Uses the unit's action."


def tags(c):
    i, out = c["id"], []
    if c["kind"] == 1:
        out.append(("zone", "Rear"))
    else:
        out.append(("zone", "Forward"))
        out.append(("zone", "Rear face-down"))
    role = {"support": "Support", "effect": "Artillery"}.get(section_of(c))
    if not role:
        role = "Air wing" if i in AIR else "Heavy" if i in HEAVY else (
            "Infantry" if i in INFANTRY else "Vehicle / Drone")
    out.append(("type", role))
    out.append(("type", "Soft" if c["soft"] else "Hard"))
    if i in MOVE2:
        out.append(("type", "2 MP"))
    if i in AA:
        out.append(("keyword", "Anti Air"))
    if i in DELIVERY:
        out.append(("keyword green", "Delivery"))
    if i in AURA:
        out.append(("keyword green" if AURA[i][0] != "AuraAtk" else "keyword", "Aura"))
    if i in ABIL:
        out.append(("keyword", ABIL[i][0]))
    return out


def effects(c):
    i, lines = c["id"], []
    if c["kind"] == 1:
        if i in DELIVERY:
            lines.append(("Supply", f"+{c['gen']} per turn while face-up in the rear, plus an extra delivery of +1 "
                                    "every second turn after it is called (turns 2, 4, 6…)."))
        elif c["gen"] > 0:
            lines.append(("Supply", f"generates {c['gen']} per turn while face-up in the rear."))
        else:
            lines.append(("Support", "deploys face-up in the rear."))
    elif c["kind"] == 2:
        lines.append(("Artillery", "charge (C), then fire (F) on a later turn at any enemy rear unit or the HQ, "
                                   "ignoring cover and bypassing ambush. Moving clears the charge. Cannot enter overwatch."))
    else:
        fd = max(0, c["cost"] - 1)
        reach = "attacks" if i in AIR else "attacks within ±1 column"
        lines.append(("Combat", f"{reach}, or enters overwatch to react at half ATK. "
                                f"Can be called face-down in the rear for {fd} as an ambush."))
    if i in AIR:
        lines.append(("Air wing", "strikes any occupied enemy forward tile. Takes half damage from every source "
                                  "except ANTI AIR artillery."))
    if i in HEAVY:
        lines.append(("Heavy", "takes full damage only from other heavies and artillery; all other attackers deal half."))
    if i in AA:
        lines.append(("Anti Air", "deals double damage to aircraft in either row."))
    if i in AURA:
        lines.append(aura_text(i))
    if i in ABIL:
        lines.append(abil_text(i))
    env = SOFT_ENV if c["soft"] else MAX_ENV
    lines.append(("ENV", f"from ENV {env}, takes 1 damage at the end of each of its owner's turns."))
    return lines


def esc(s):
    return html.escape(s, quote=True)


def stat(value, label, cls=""):
    if value == 0 and label in ("Drain", "Attack", "Gen"):
        return f'<div class="stat"><div class="stat-value dash">—</div><div class="stat-label">{label}</div></div>'
    return f'<div class="stat"><div class="stat-value {cls}">{value}</div><div class="stat-label">{label}</div></div>'


def card_html(c, copies):
    sec = section_of(c)
    icon, label = icon_of(c)
    hp = health(c["kind"], c["base_def"])
    first = stat(c["gen"], "Gen", "green") if c["kind"] == 1 else stat(c["atk"], "Attack")
    stats = first + stat(hp, "Health") + stat(c["cost"], "Call Cost") + stat(c["drain"], "Drain", "red")
    tag_html = "".join(f'<span class="tag {k}">{esc(t)}</span>' for k, t in tags(c))
    eff = "<br>".join(f"<strong>{esc(a)}:</strong> {esc(b)}" for a, b in effects(c))
    flav = FLAV.get(c["id"], "")
    flav_html = f'\n        <div class="card-flavour">"{esc(flav)}"</div>' if flav else ""
    return f"""
      <div class="card {sec}">
        <div class="card-header-bar"></div>
        <div class="card-top">
          <div class="card-name">{esc(c['name'])}</div>
          <div class="card-icon-badge"><i class="ti {icon}" aria-hidden="true"></i><span class="card-icon-label">{label}</span></div>
          <div class="card-copies">×{copies}</div>
        </div>
        <div class="card-tags">{tag_html}</div>
        <div class="card-stats">{stats}</div>
        <div class="card-effect">{eff}</div>{flav_html}
      </div>"""


CSS = """
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { background: var(--dark); color: var(--text); font-family: 'Rajdhani', sans-serif; font-weight: 400;
         min-height: 100vh; overflow-x: hidden; }
  body::before { content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background: radial-gradient(ellipse 50% 30% at 50% 0%, color-mix(in srgb, var(--accent2) 10%, transparent) 0%, transparent 70%),
                radial-gradient(ellipse 30% 50% at 100% 100%, color-mix(in srgb, var(--accent2) 5%, transparent) 0%, transparent 60%),
                repeating-linear-gradient(90deg, transparent, transparent 40px, #ffffff02 40px, #ffffff02 41px); }
  .container { max-width: 1100px; margin: 0 auto; padding: 40px 20px; position: relative; z-index: 1; }
  .back-btn { display: inline-flex; align-items: center; gap: 6px; color: var(--muted); text-decoration: none;
    font-family: 'Courier Prime', monospace; font-size: 11px; letter-spacing: 2px; text-transform: uppercase;
    border: 1px solid var(--steel); padding: 6px 12px; margin: 0 8px 28px 0; border-radius: 2px;
    transition: color 0.2s, border-color 0.2s; }
  .back-btn:hover { color: var(--accent); border-color: var(--accent); }
  .header { text-align: center; margin-bottom: 50px; }
  .header-emblem { font-size: 40px; margin-bottom: 10px; }
  .faction-label { font-family: 'Courier Prime', monospace; font-size: 11px; letter-spacing: 6px; color: var(--muted);
    text-transform: uppercase; margin-bottom: 8px; }
  .faction-name { font-family: 'Bebas Neue', sans-serif; font-size: clamp(36px, 7vw, 72px); color: var(--accent);
    text-shadow: 0 0 30px color-mix(in srgb, var(--accent) 40%, transparent), 2px 2px 0 #00000080; letter-spacing: 6px;
    line-height: 1; animation: flicker 6s ease-in-out infinite; }
  @keyframes flicker { 0%, 95%, 100% { opacity: 1; } 96% { opacity: 0.85; } 97% { opacity: 1; } }
  .faction-sub { font-family: 'Courier Prime', monospace; font-size: 12px; color: var(--accent2); margin-top: 8px; letter-spacing: 4px; }
  .divider { display: flex; align-items: center; gap: 16px; margin: 20px auto; max-width: 400px; }
  .divider-line { flex: 1; height: 1px; background: linear-gradient(90deg, transparent, var(--accent)); opacity: 0.4; }
  .divider-line.right { background: linear-gradient(90deg, var(--accent), transparent); }
  .divider-icon { color: var(--accent); font-size: 14px; opacity: 0.6; }
  .overview { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 40px; }
  .overview-stat { background: var(--plate); border: 1px solid var(--steel); border-radius: 2px; padding: 16px; text-align: center;
    position: relative; overflow: hidden; clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 0 100%); }
  .overview-stat::after { content: ''; position: absolute; bottom: 0; left: 0; right: 0; height: 2px; }
  .overview-stat.infantry::after { background: var(--inf); } .overview-stat.heavy::after { background: var(--hvy); }
  .overview-stat.support::after { background: var(--sup); } .overview-stat.effect::after { background: var(--art); }
  .overview-count { font-family: 'Bebas Neue', sans-serif; font-size: 36px; color: var(--accent); line-height: 1; }
  .overview-label { font-family: 'Courier Prime', monospace; font-size: 9px; letter-spacing: 2px; color: var(--muted);
    text-transform: uppercase; margin-top: 4px; }
  .deck-section { margin-bottom: 40px; }
  .section-header { display: flex; align-items: center; gap: 14px; margin-bottom: 16px; }
  .section-pip { width: 8px; height: 28px; flex-shrink: 0; }
  .section-title { font-family: 'Bebas Neue', sans-serif; font-size: 20px; letter-spacing: 4px; }
  .section-count { font-family: 'Courier Prime', monospace; font-size: 10px; color: var(--muted); letter-spacing: 2px; }
  .section-line { flex: 1; height: 1px; opacity: 0.2; }
  .infantry .section-pip, .section-pip.infantry, .section-line.infantry { background: var(--inf); }
  .section-pip.heavy, .section-line.heavy { background: var(--hvy); }
  .section-pip.support, .section-line.support { background: var(--sup); }
  .section-pip.effect, .section-line.effect { background: var(--art); }
  .section-title.infantry { color: color-mix(in srgb, var(--inf) 60%, white); }
  .section-title.heavy { color: color-mix(in srgb, var(--hvy) 70%, white); }
  .section-title.support { color: color-mix(in srgb, var(--sup) 60%, white); }
  .section-title.effect { color: color-mix(in srgb, var(--art) 60%, white); }
  .cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 14px; }
  .card { background: var(--mid); border-radius: 2px; overflow: hidden; border: 1px solid var(--line);
    transition: transform 0.2s, box-shadow 0.2s;
    clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 14px, 100% 100%, 14px 100%, 0 calc(100% - 14px)); }
  .card:hover { transform: translateY(-3px); }
  .card.infantry:hover { box-shadow: 0 8px 30px color-mix(in srgb, var(--inf) 25%, transparent); }
  .card.heavy:hover { box-shadow: 0 8px 30px color-mix(in srgb, var(--hvy) 25%, transparent); }
  .card.support:hover { box-shadow: 0 8px 30px color-mix(in srgb, var(--sup) 25%, transparent); }
  .card.effect:hover { box-shadow: 0 8px 30px color-mix(in srgb, var(--art) 25%, transparent); }
  .card-header-bar { height: 3px; }
  .card.infantry .card-header-bar { background: linear-gradient(90deg, var(--inf), transparent); }
  .card.heavy .card-header-bar { background: linear-gradient(90deg, var(--hvy), transparent); }
  .card.support .card-header-bar { background: linear-gradient(90deg, var(--sup), transparent); }
  .card.effect .card-header-bar { background: linear-gradient(90deg, var(--art), transparent); }
  .card-top { padding: 12px 16px 10px; display: flex; justify-content: space-between; align-items: flex-start;
    border-bottom: 1px solid var(--line); }
  .card-name { font-family: 'Bebas Neue', sans-serif; font-size: 18px; letter-spacing: 2px; color: var(--accent); flex: 1; line-height: 1.1; }
  .card-copies { font-family: 'Courier Prime', monospace; font-size: 10px; color: var(--muted); margin-left: 10px; padding-top: 3px; }
  .card-icon-badge { display: flex; flex-direction: column; align-items: center; gap: 2px; background: var(--plate);
    border: 1px solid var(--steel); border-radius: 4px; padding: 5px 7px; margin-left: 10px; flex-shrink: 0; }
  .card-icon-badge i { font-size: 15px; }
  .card.infantry .card-icon-badge i { color: color-mix(in srgb, var(--inf) 70%, white); }
  .card.heavy .card-icon-badge i { color: color-mix(in srgb, var(--hvy) 80%, white); }
  .card.support .card-icon-badge i { color: color-mix(in srgb, var(--sup) 70%, white); }
  .card.effect .card-icon-badge i { color: color-mix(in srgb, var(--art) 70%, white); }
  .card-icon-label { font-family: 'Courier Prime', monospace; font-size: 7px; color: var(--muted); letter-spacing: 1px; text-transform: uppercase; }
  .card-tags { display: flex; flex-wrap: wrap; gap: 5px; padding: 8px 16px; border-bottom: 1px solid var(--line); }
  .tag { font-family: 'Courier Prime', monospace; font-size: 9px; letter-spacing: 1px; padding: 2px 7px; border-radius: 1px; text-transform: uppercase; }
  .tag.zone { background: #ffffff08; color: var(--muted); border: 1px solid #ffffff12; }
  .tag.type { background: color-mix(in srgb, var(--accent) 9%, transparent); color: var(--accent);
    border: 1px solid color-mix(in srgb, var(--accent) 16%, transparent); }
  .tag.keyword { background: color-mix(in srgb, var(--accent2) 9%, transparent); color: color-mix(in srgb, var(--accent2) 65%, white);
    border: 1px solid color-mix(in srgb, var(--accent2) 16%, transparent); }
  .tag.keyword.green { background: color-mix(in srgb, var(--sup) 12%, transparent); color: color-mix(in srgb, var(--sup) 55%, white);
    border: 1px solid color-mix(in srgb, var(--sup) 22%, transparent); }
  .card-stats { display: flex; padding: 10px 16px; border-bottom: 1px solid var(--line); }
  .stat { display: flex; flex-direction: column; align-items: center; flex: 1; padding: 4px 0; }
  .stat + .stat { border-left: 1px solid var(--line); }
  .stat-value { font-family: 'Bebas Neue', sans-serif; font-size: 22px; color: var(--accent); line-height: 1; }
  .stat-value.dash { color: var(--muted); font-size: 16px; font-family: 'Rajdhani', sans-serif; }
  .stat-value.red { color: color-mix(in srgb, var(--accent2) 80%, white); }
  .stat-value.green { color: color-mix(in srgb, var(--sup) 50%, white); }
  .stat-label { font-family: 'Courier Prime', monospace; font-size: 8px; letter-spacing: 1px; color: var(--muted); text-transform: uppercase; margin-top: 2px; }
  .card-effect { padding: 10px 16px; font-size: 12.5px; color: var(--body); line-height: 1.65; }
  .card-effect strong { color: var(--text); font-weight: 700; }
  .card-flavour { padding: 8px 16px 12px; font-size: 10px; color: var(--flav); font-style: italic; line-height: 1.5; border-top: 1px solid var(--line); }
  .info-box { background: var(--plate); border: 1px solid var(--steel); border-left: 3px solid var(--accent2); border-radius: 2px;
    padding: 20px 24px; margin-bottom: 36px; clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 0 100%); }
  .info-title { font-family: 'Bebas Neue', sans-serif; font-size: 16px; letter-spacing: 4px; color: var(--accent2); margin-bottom: 12px; }
  .info-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  .info-cell { background: color-mix(in srgb, var(--dark) 70%, black); border: 1px solid var(--line); padding: 12px; border-radius: 2px; }
  .info-head { font-family: 'Bebas Neue', sans-serif; font-size: 14px; letter-spacing: 3px; color: var(--accent); margin-bottom: 6px; text-align: center; }
  .info-body { font-size: 12px; color: var(--body); line-height: 1.55; }
  .info-body strong { color: var(--text); }
  .notes { background: var(--plate); border: 1px solid var(--steel); border-left: 3px solid var(--accent); border-radius: 2px;
    padding: 24px 28px; margin-top: 40px; clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 0 100%); }
  .notes-title { font-family: 'Bebas Neue', sans-serif; font-size: 16px; letter-spacing: 5px; color: var(--accent); margin-bottom: 16px; }
  .notes p, .notes li { font-size: 13px; color: var(--body); line-height: 1.8; }
  .notes ul { padding-left: 18px; }
  .notes strong { color: var(--accent); font-weight: 700; }
  .footer { text-align: center; margin-top: 50px; padding-top: 24px; border-top: 1px solid var(--line); }
  .footer-text { font-family: 'Courier Prime', monospace; font-size: 10px; color: var(--muted); opacity: 0.6; letter-spacing: 3px; text-transform: uppercase; }
  .faction-tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 14px; margin-bottom: 40px; }
  .tile { display: block; text-decoration: none; background: var(--mid); border: 1px solid var(--line); padding: 20px; border-radius: 2px;
    clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 14px, 100% 100%, 14px 100%, 0 calc(100% - 14px)); transition: transform 0.2s; }
  .tile:hover { transform: translateY(-3px); }
  .tile-emblem { font-size: 26px; }
  .tile-name { font-family: 'Bebas Neue', sans-serif; font-size: 22px; letter-spacing: 3px; margin: 6px 0 4px; }
  .tile-sub { font-family: 'Courier Prime', monospace; font-size: 9px; letter-spacing: 2px; color: var(--muted); text-transform: uppercase; }
  .tile-stats { font-size: 12px; color: var(--body); margin-top: 10px; line-height: 1.6; }
  ::-webkit-scrollbar { width: 6px; } ::-webkit-scrollbar-track { background: var(--dark); }
  ::-webkit-scrollbar-thumb { background: var(--steel); border-radius: 2px; }
  @media (max-width: 600px) { .overview { grid-template-columns: repeat(2, 1fr); } .cards-grid { grid-template-columns: 1fr; }
    .info-grid { grid-template-columns: 1fr; } }
"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Rajdhani:wght@300;400;600;700&family=Courier+Prime:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/dist/tabler-icons.min.css">
<!-- Generated by scripts/gen-v1-cards.py from src/. Edit the generator, not this file. -->
<style>
  :root {{ {vars} }}
{css}</style>
</head>
"""


def theme_vars(t):
    return " ".join(f"--{k}: {v};" for k, v in t.items())


def faction_stats(f):
    d = deck(f["deck"])
    cs = [(CARDS[i], n) for i, n in d.items()]
    total = sum(n for _, n in cs)
    by_sec = {s: sum(n for c, n in cs if section_of(c) == s) for s, _, _ in SECTIONS}
    gens = sum(n for c, n in cs if c["kind"] == 1 and c["gen"] > 0)
    avg = sum(c["cost"] * n for c, n in cs) / total
    return d, cs, total, by_sec, gens, avg


def faction_page(f):
    d, cs, total, by_sec, gens, avg = faction_stats(f)
    overview = "".join(f"""
    <div class="overview-stat {s}">
      <div class="overview-count">{by_sec[s]}</div>
      <div class="overview-label">{label}</div>
    </div>""" for s, label, _ in SECTIONS)

    econ = [f"<strong>{gens}</strong> of {total} cards generate supply."]
    econ += [f"{esc(c['name'])} ×{n}: +{c['gen']}" + (" plus deliveries" if c["id"] in DELIVERY else "")
             for c, n in cs if c["kind"] == 1 and c["gen"] > 0]
    fire = [f"Average call cost <strong>{avg:.2f}</strong>."]
    fire += [f"{esc(c['name'])} ×{n}: " + ("artillery" + (", ANTI AIR" if c["id"] in AA else ""))
             for c, n in cs if c["kind"] == 2]
    fire += [f"{esc(c['name'])} ×{n}: air wing" for c, n in cs if c["id"] in AIR]
    fire += [f"Heavies: {', '.join(esc(c['name']) for c, n in cs if c['id'] in HEAVY)}"]
    spec = []
    for c, n in cs:
        if c["id"] in AURA:
            a, b = aura_text(c["id"])
            spec.append(f"<strong>{esc(c['name'])}</strong>: {esc(b)}")
        if c["id"] in ABIL:
            a, b = abil_text(c["id"])
            spec.append(f"<strong>{esc(c['name'])}</strong> — {esc(a)}: {esc(b)}")
    info = f"""
  <div class="info-box">
    <div class="info-title">// Deck profile, as implemented //</div>
    <div class="info-grid">
      <div class="info-cell"><div class="info-head">Economy</div><div class="info-body">{'<br>'.join(econ)}</div></div>
      <div class="info-cell"><div class="info-head">Firepower</div><div class="info-body">{'<br>'.join(fire)}</div></div>
      <div class="info-cell"><div class="info-head">Auras &amp; abilities</div><div class="info-body">{'<br>'.join(spec) or '—'}</div></div>
    </div>
  </div>"""

    sections = ""
    for s, label, _ in SECTIONS:
        group = sorted([(c, n) for c, n in cs if section_of(c) == s], key=lambda x: (x[0]["cost"], x[0]["id"]))
        if not group:
            continue
        sections += f"""
  <div class="deck-section">
    <div class="section-header">
      <div class="section-pip {s}"></div>
      <div class="section-title {s}">{label}</div>
      <div class="section-count">{sum(n for _, n in group)} cards · {len(group)} distinct</div>
      <div class="section-line {s}"></div>
    </div>
    <div class="cards-grid">{''.join(card_html(c, n) for c, n in group)}
    </div>
  </div>"""

    t = f["theme"]
    return HEAD.format(title=f"{f['name']} v1 Deck — Terra II", vars=theme_vars(t), css=CSS) + f"""<body>
<div class="container">

  <a href="index.html" class="back-btn">← v1 card set</a><a href="../index.html" class="back-btn">Prototype decks</a>

  <div class="header">
    <div class="header-emblem">{f['emblem']}</div>
    <div class="faction-label">Terra II · v1 Card Set</div>
    <div class="faction-name">{esc(f['name'])}</div>
    <div class="faction-sub">// {f['motto']} //</div>
    <div class="divider"><div class="divider-line"></div><div class="divider-icon">✦</div><div class="divider-line right"></div></div>
    <div class="faction-label">{total} cards · {len(d)} distinct · {f['archetype']}</div>
  </div>

  <div class="overview">{overview}
  </div>
{info}
{sections}

  <div class="footer">
    <div class="footer-text">Terra II · {esc(f['name'])} · v1 · Balance pass {PASS} · "{esc(f['footer'])}"</div>
  </div>

</div>
</body>
</html>
"""


def index_page():
    tiles = ""
    for f in FACTIONS:
        d, cs, total, by_sec, gens, avg = faction_stats(f)
        t = f["theme"]
        tiles += f"""
    <a class="tile" href="{f['key']}.html" style="border-top: 3px solid {t['accent2']};">
      <div class="tile-emblem">{f['emblem']}</div>
      <div class="tile-name" style="color: {t['accent']};">{esc(f['name'])}</div>
      <div class="tile-sub">// {f['motto']} //</div>
      <div class="tile-stats">{total} cards · {len(d)} distinct<br>{gens} supply generators · avg cost {avg:.2f}<br>{esc(f['archetype'])}</div>
    </a>"""
    theme = dict(accent="#d8dce8", accent2="#c8a040", dark="#07080b", mid="#0e1015", plate="#14161d", steel="#242836",
                 text="#d0d4e0", muted="#6a7084", line="#1a1d26", flav="#3e4458", body="#a8aec0",
                 inf="#4a6a9a", hvy="#aa4422", sup="#3a7a4a", art="#8a6a2a")
    return HEAD.format(title="Terra II — v1 Card Set", vars=theme_vars(theme), css=CSS) + f"""<body>
<div class="container">

  <a href="../index.html" class="back-btn">← Prototype decks</a>

  <div class="header">
    <div class="header-emblem">🃏</div>
    <div class="faction-label">Terra II</div>
    <div class="faction-name">v1 Card Set</div>
    <div class="faction-sub">// THE FOUR IMPLEMENTED FACTIONS //</div>
    <div class="divider"><div class="divider-line"></div><div class="divider-icon">✦</div><div class="divider-line right"></div></div>
    <div class="faction-label">Generated from src/cards.fpr · balance pass {PASS}</div>
  </div>

  <div class="faction-tiles">{tiles}
  </div>

  <div class="info-box">
    <div class="info-title">// Rules at a glance //</div>
    <div class="info-grid">
      <div class="info-cell"><div class="info-head">Board</div><div class="info-body">Each side has a <strong>forward</strong> and a <strong>rear</strong> row of 5 columns and an HQ. 30-card decks, 5-card opening hand, one draw per turn, hand limit 7.</div></div>
      <div class="info-cell"><div class="info-head">Supply</div><div class="info-body">HQ income + GEN of face-up rear support − DRAIN of every unit. At most <strong>3</strong> carries over. Combat and artillery can be called face-down in the rear for 1 less, as an ambush.</div></div>
      <div class="info-cell"><div class="info-head">ENV</div><div class="info-body">Kills raise ENV. From <strong>{SOFT_ENV}</strong> Soft units take 1 at their owner's turn end; at <strong>{MAX_ENV}</strong> every unit does. Extended matches delay these thresholds.</div></div>
    </div>
  </div>

  <div class="notes">
    <div class="notes-title">// How v1 differs from the v0 prototype decks //</div>
    <ul>
      <li>Every card here is <strong>implemented</strong>: names, stats, copies, auras, abilities and flavour come straight from <code>src/</code>.</li>
      <li><strong>No tactics or effect cards</strong> and no Forward/Mid zones: the game has a forward row and a rear row.</li>
      <li>Health includes the current balance pass (combat units +2 in pass 3).</li>
      <li>Stats per card: Attack (or Gen for support), Health, Call Cost and Drain. Movement is shown as a 2 MP tag where it applies.</li>
      <li>The faction pages are regenerated by <code>scripts/gen-v1-cards.py</code>; edit the generator rather than the HTML.</li>
    </ul>
  </div>

  <div class="footer">
    <div class="footer-text">Terra II · v1 card set · balance pass {PASS}</div>
  </div>

</div>
</body>
</html>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in FACTIONS:
        with open(os.path.join(OUT, f["key"] + ".html"), "w", encoding="utf-8") as fh:
            fh.write(faction_page(f))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(index_page())
    for f in FACTIONS:
        d = deck(f["deck"])
        print(f"{f['name']}: {sum(d.values())} cards, {len(d)} distinct")


if __name__ == "__main__":
    main()
