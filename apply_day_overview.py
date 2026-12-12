"""Install the neutral day overview in MakroPlan 3.2.0-dev.7.
Usage: python apply_day_overview.py input.html output.html
"""
import json
import sys
from pathlib import Path

CSS = '''<style id="mp-day-overview-layout">
#mpDayDataCards {margin-top:24px}
#mpDayDataCards .macro-grid {gap:10px}
#mpDayDataCards .macro-card {padding:clamp(10px,2.4vw,16px);border-radius:20px;min-width:0}
#mpDayDataCards .macro-heading {align-items:center;gap:6px}
#mpDayDataCards .macro-title {white-space:normal;overflow-wrap:anywhere;font-size:clamp(11px,2.5vw,14px)}
#mpDayDataCards .macro-caption {margin:8px 0 12px;color:#60736a;font-size:11px}
#mpDayDataCards .macro-entry {padding-bottom:8px;display:block}
#mpDayDataCards output {display:block;color:#123b32;font-size:clamp(20px,5vw,29px);font-weight:780;letter-spacing:-.04em}
#mpDayDataCards .fine-print {color:#60736a;font-size:12px;line-height:1.5;margin:10px 1px 0}
.plan-stats {border-radius:20px;gap:14px;padding:17px 16px;align-items:center}
.plan-stats .hero-stat-label {font-size:10px;letter-spacing:.1em;line-height:1.4}
.plan-stats .hero-stat strong,.plan-stats .hero-stat.is-over strong {color:#123b32;font-size:clamp(23px,5vw,30px)}
.plan-stats .hero-stat small {font-size:12px}
#foodTotals > .section-heading {margin-bottom:16px}
#foodTotals > .section-heading h2 {font-size:clamp(20px,4.8vw,27px)}
#foodTotals > .food-totals-card {padding:clamp(14px,3vw,20px);gap:17px;border-radius:22px}
#foodTotals .day-nutrient-top {gap:5px 12px;align-items:flex-start}
#foodTotals .day-nutrient-name {font-size:14px}
#foodTotals .day-nutrient-values {font-size:12px;min-width:0;max-width:100%}
#foodTotals .day-nutrient-track {height:8px;background:#e4e9e0}
#foodTotals .food-totals-note {color:#60736a;font-size:12px;line-height:1.5}
@media (max-width:380px){#mpDayDataCards .macro-grid{gap:6px}#mpDayDataCards .macro-card{padding:9px}#mpDayDataCards .macro-title{font-size:10px}#foodTotals .day-nutrient-values{margin-left:0;text-align:left}.plan-stats{padding:13px 10px;gap:8px}}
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
