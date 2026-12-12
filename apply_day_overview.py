"""Install the neutral day overview in MakroPlan 3.2.0-dev.7.
Usage: python apply_day_overview.py input.html output.html
"""
import json
import sys
from pathlib import Path

CSS = '''<style id="mp-day-overview-layout">
/* Mobile geometry based on the approved Plan screenshot, 12.12.2026.
   The original calendar and fixed navigation are intentionally untouched. */
#mpDayDataCards, #foodTotals, .plan-stats {--mp-ink:#073c32;--mp-muted:#60766c;--mp-card:#fdfcf8;--mp-line:#e3e5dc;--mp-shadow:0 10px 24px rgba(30,60,40,.07)}
#mpDayDataCards {margin-top:20px}
#mpDayDataCards .section-heading, #foodTotals > .section-heading {margin-bottom:13px;display:flex;align-items:flex-end;justify-content:space-between;gap:8px}
#mpDayDataCards .section-heading h2, #foodTotals > .section-heading h2 {color:var(--mp-ink);font-size:clamp(20px,4.35vw,27px);font-weight:780;letter-spacing:-.045em;line-height:1.15;margin:0}
#mpDayDataCards .section-overline, #foodTotals .section-overline {color:#829187;font-size:10px;font-weight:750;letter-spacing:.13em;margin:0 0 5px}
#mpDayDataCards .unit-pill, #foodTotals .unit-pill {background:#e8e8de;color:var(--mp-muted);border-radius:999px;padding:7px 9px;font-size:9px;font-weight:750;letter-spacing:.06em;white-space:nowrap}
#mpDayDataCards .macro-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
#mpDayDataCards .macro-card {box-sizing:border-box;min-width:0;min-height:108px;padding:13px 9px 10px;border:1px solid #eeefe9;border-radius:16px;background:var(--mp-card);box-shadow:var(--mp-shadow);display:flex;flex-direction:column}
#mpDayDataCards .macro-heading {display:flex;align-items:center;gap:5px}
#mpDayDataCards .macro-dot {width:8px;height:8px;border-radius:50%;flex:none}
#mpDayDataCards .macro-title {white-space:normal;overflow-wrap:anywhere;font-size:clamp(10px,2.65vw,14px);font-weight:750;color:#183d32}
#mpDayDataCards .macro-caption {display:block;margin:7px 0 11px;color:var(--mp-muted);font-size:clamp(10px,2.1vw,12px);line-height:1.35}
#mpDayDataCards .macro-entry {padding-bottom:8px;display:block;margin-top:auto;border-bottom:1px solid var(--mp-line)}
#mpDayDataCards output {display:block;color:var(--mp-ink);font-size:clamp(20px,5vw,29px);font-weight:780;letter-spacing:-.04em}
#mpDayDataCards .fine-print {color:var(--mp-muted);font-size:12px;line-height:1.45;margin:8px 1px 0}
.plan-stats {box-sizing:border-box;display:grid;grid-template-columns:1fr 1fr;gap:0;padding:14px 12px;align-items:center;border:1px solid #eeefe9;border-radius:17px;background:var(--mp-card);box-shadow:var(--mp-shadow);margin-top:16px}
.plan-stats .hero-stat {min-width:0;padding-right:10px}
.plan-stats .hero-stat + .hero-stat {border-left:1px solid var(--mp-line);padding:0 0 0 10px}
.plan-stats .hero-stat-label {font-size:10px;color:#829187;letter-spacing:.1em;line-height:1.4}
.plan-stats .hero-stat strong,.plan-stats .hero-stat.is-over strong {color:var(--mp-ink);font-size:clamp(23px,5vw,30px);letter-spacing:-.04em}
.plan-stats .hero-stat small {font-size:12px;color:var(--mp-muted)}
#foodTotals > .food-totals-card {padding:clamp(12px,3vw,20px);gap:13px;border:1px solid #eeefe9;border-radius:17px;background:var(--mp-card);box-shadow:var(--mp-shadow)}
#foodTotals .day-nutrient-top {display:flex;justify-content:space-between;gap:5px 12px;align-items:flex-start}
#foodTotals .day-nutrient-name {font-size:clamp(12px,2.7vw,15px);font-weight:750;color:var(--mp-ink)}
#foodTotals .day-nutrient-values {font-size:clamp(10px,2.45vw,14px);min-width:0;max-width:100%;text-align:right;color:#456c5e;font-weight:700}
#foodTotals .day-nutrient-track {height:6px;border-radius:999px;background:#e4e9e0;overflow:hidden}
#foodTotals .food-totals-note {color:var(--mp-muted);font-size:12px;line-height:1.5}
@media (max-width:360px){#mpDayDataCards .macro-grid{gap:5px}#mpDayDataCards .macro-card{padding:9px 6px}#mpDayDataCards .macro-title{font-size:10px}.plan-stats{padding:12px 9px}}
</style>'''

CARDS = '''<section class="section" id="mpDayDataCards" aria-labelledby="mpDayDataTitle">
  <div class="section-heading"><div><p class="section-overline">01 / DATENÜBERSICHT</p><h2 id="mpDayDataTitle">Nährstoffangaben</h2></div><span class="unit-pill">DATEN</span></div>
  <div class="macro-grid">
'''+''.join(f'''    <div class="macro-card" data-nutrient="{key}"><span class="macro-heading"><span class="macro-dot" style="background:var(--{color})" aria-hidden="true"></span><span class="macro-title">{label}</span></span><span class="macro-caption">Einträge mit Angabe</span><span class="macro-entry"><output aria-label="{label}: Einträge mit Angabe">–</output></span></div>\n''' for key,color,label in [('protein','protein','Eiweiß'),('carbs','carbs','Kohlenhydrate'),('fat','fat','Fett')])+'''  </div>
  <p class="fine-print">Die Karten zeigen, für wie viele Lebensmitteleinträge Nährstoffangaben vorliegen.</p>
</section>'''

RENDER = '''const summary = dayFoodTotals();
        const dataCards = document.getElementById("mpDayDataCards");
        if (dataCards) dataCards.querySelectorAll("[data-nutrient]").forEach(card => {
          const count = summary.counted[card.dataset.nutrient];
          card.querySelector("output").textContent = summary.foodCount ? count + " / " + summary.foodCount : "–";
        });
        const foodCountNode = document.getElementById("mpDayFoodCount");
        if (foodCountNode) foodCountNode.textContent = formatInt.format(summary.foodCount);
        if (summary.foodCount === 0) {'''

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected exactly one occurrence of {old[:80]!r}')
    return text.replace(old, new, 1)

def patch(text):
    if 'id="mpDayDataCards"' in text:
        raise ValueError('Day overview is already installed')
    text = replace_once(text, '<section class="section" aria-labelledby="limitsTitle">', '<section class="section" aria-labelledby="limitsTitle" hidden>')
    text = replace_once(text, '<section class="plan-stats" aria-label="Tagesübersicht">', CARDS+'\n      <section class="plan-stats" aria-label="Tagesübersicht">')
    text = replace_once(text, '<span class="hero-stat-label" title="Summe der ausgewählten Mahlzeiten; deaktivierte Mahlzeiten zählen nicht mit.">MAHLZEITENSUMME</span>\n          <strong id="totalCalories">0</strong><small>kcal / Tag</small>', '<span class="hero-stat-label">LEBENSMITTELEINTRÄGE</span>\n          <span id="totalCalories" hidden>0</span><strong id="mpDayFoodCount">0</strong><small>im Plan</small>')
    text = text.replace('</head>', CSS+'\n</head>', 1)
    start = text.index('const embeddedModules=') + len('const embeddedModules=')
    modules, length = json.JSONDecoder().raw_decode(text[start:])
    core = modules['app-core.js']
    core = replace_once(core, 'const summary = dayFoodTotals();\n        if (summary.foodCount === 0) {', RENDER)
    core = replace_once(core, '"Daten x/y – %: Einträge mit Nährwertangabe von allen Einträgen. Die Balken zeigen diese Datenabdeckung. Teilwerte können unvollständig sein."', '"Die Balken zeigen die Datenabdeckung (Einträge mit Angabe / alle Einträge), keine Ernährungsziele. Teilwerte können unvollständig sein."')
    modules['app-core.js'] = core
    encoded = json.dumps(modules, ensure_ascii=True, separators=(',', ':')).replace('<', '\\u003c')
    return text[:start]+encoded+text[start+length:]

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    source, target = map(Path, sys.argv[1:])
    if source.resolve() == target.resolve():
        raise SystemExit('Choose a different output file.')
    target.write_text(patch(source.read_text(encoding='utf-8')), encoding='utf-8')
