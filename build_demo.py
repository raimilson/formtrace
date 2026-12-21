"""Build the self-contained FormTrace replay page from verified audit files."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from contextcon import replay

ROOT = Path(__file__).resolve().parent

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>FormTrace · Engineering decision replay</title>
<style>
:root {
  --paper:#f7f4ed; --surface:#fffdf8; --ink:#1b2220; --muted:#4d5853;
  --line:#a6afa5; --rule:#dcded4; --accent:#184f40; --accent-ink:#fff;
  --good:#1d5744; --good-bg:#e5f0e7; --warn:#783818; --warn-bg:#faebd9;
  --review:#6b3052; --review-bg:#f6e8f1; --blue:#4b6d74;
  --diagram:#e9eee7; --metal:#c6d8cf; --hover:#e9eee7;
  --sans:system-ui,-apple-system,BlinkMacSystemFont,sans-serif;
  --serif:Georgia,serif; --mono:ui-monospace,SFMono-Regular,Consolas,monospace;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper:#172320; --surface:#1f2d28; --ink:#f6faf5; --muted:#c4d0c7;
    --line:#7c9186; --rule:#465b51; --accent:#bde9d5; --accent-ink:#11291f;
    --good:#d0f4de; --good-bg:#25473b; --warn:#ffdbb9; --warn-bg:#4c3526;
    --review:#f7d6ed; --review-bg:#52374a; --blue:#a9d5dc;
    --diagram:#243a33; --metal:#58796c; --hover:#344b41;
  }
}
* { box-sizing:border-box; }
[hidden] { display:none !important; }
body { margin:0; color:var(--ink); background:var(--paper); font:1rem/1.55 var(--sans); }
a { color:var(--accent); text-underline-offset:.22em; }
a,button,select,summary { touch-action:manipulation; cursor:pointer; }
:focus-visible { outline:3px solid var(--accent); outline-offset:4px; }
button,select { color:inherit; font:inherit; }
button:disabled { cursor:default; opacity:.6; }
.skip { position:absolute; left:1rem; top:-8rem; background:var(--surface); padding:1rem; }
.skip:focus { top:.5rem; z-index:5; }
.shell { width:min(100%,83rem); margin-inline:auto; padding-inline:max(1rem,env(safe-area-inset-left)) max(1rem,env(safe-area-inset-right)); }
.top { border-bottom:1px solid var(--rule); }
.top .shell { min-height:4.25rem; display:flex; align-items:center; gap:1rem; justify-content:space-between; }
.brand { font-weight:780; letter-spacing:-.035em; font-size:1.35rem; }
.brand::before { content:""; display:inline-block; width:.72rem; height:.72rem; border:2px solid var(--accent); margin-right:.6rem; rotate:45deg; }
.navLink, .btn { min-width:44px; min-height:44px; display:inline-flex; align-items:center; padding:.45rem .8rem; border-radius:.25rem; }
.btn { background:var(--surface); border:1px solid var(--line); text-decoration:none; font-weight:640; }
.btn:hover,.navLink:hover,summary:hover { background:var(--hover); }
.btn:active,summary:active { outline:2px solid var(--accent); outline-offset:-2px; }
.btn.primary { color:var(--accent-ink); background:var(--accent); border-color:var(--accent); }
.hero { padding-block:clamp(1.75rem,4.5vw,4.4rem) 1.6rem; border-bottom:1px solid var(--line); }
.hero h1 { font:normal clamp(2.2rem,5.3vw,5.1rem)/1.04 var(--serif); letter-spacing:-.055em; margin:.44rem 0 .9rem; }
.hero p { max-width:54ch; margin:0; color:var(--muted); }
.mono,.tag,.meta,dt { font-family:var(--mono); }
.meta { color:var(--muted); font-size:.8rem; font-weight:660; letter-spacing:.035em; }
.workspace { display:grid; gap:1.6rem; padding-block:1.5rem 2rem; min-width:0; }
.panel { min-width:0; }
.sidebar { display:grid; align-content:start; gap:1rem; min-width:0; }
.field { display:grid; gap:.45rem; min-width:0; }
.field label { font-weight:700; }
select { min-height:46px; width:100%; max-width:100%; padding:.5rem .65rem; background:var(--surface); border:1px solid var(--line); border-radius:.25rem; }
.pager { display:flex; gap:.5rem; flex-wrap:wrap; }
.details { background:var(--surface); border:1px solid var(--rule); border-radius:.35rem; min-width:0; }
.article { padding:clamp(1rem,3.1vw,2rem); }
.casehead { display:grid; gap:.3rem 1rem; padding-bottom:1rem; border-bottom:1px solid var(--rule); }
.casehead h2 { font:normal clamp(1.65rem,3.2vw,3.35rem)/1.08 var(--serif); letter-spacing:-.045em; margin:.2rem 0; overflow-wrap:anywhere; }
.evidenceGrid { display:grid; gap:1.2rem; margin-block:1.2rem; align-items:start; }
.diagram { background:var(--diagram); border-radius:.25rem; border:1px solid var(--rule); padding:1.1rem .8rem .65rem; min-width:0; }
.diagram figure { margin:0; }
.diagram h3 { margin:0 0 .4rem; }
svg { display:block; width:100%; height:auto; margin:.25rem 0; }
svg text { fill:var(--ink); font:14px var(--mono); }
svg .accent { fill:var(--accent); }
figcaption { font-size:.89rem; color:var(--muted); }
.focusNote { min-width:0; overflow-wrap:anywhere; border-left:3px solid var(--accent); margin:0; padding:.3rem 0 .3rem .85rem; }
.focusNote h3 { margin:0 0 .35rem; }
.focusNote p { margin:.65rem 0; }
.focusNote strong { font-weight:700; }
.outputs { display:grid; gap:1rem; margin:.7rem 0 1.2rem; padding:0; }
.outputs div { border-top:1px solid var(--rule); padding-top:.6rem; }
.outputs dt { font-size:.77rem; color:var(--muted); }
.outputs dd { margin:.32rem 0 0; }
.tag { display:inline-block; max-width:100%; overflow-wrap:anywhere; padding:.25rem .55rem; font-size:.78rem; font-weight:720; border-radius:.2rem; }
.release { color:var(--good); background:var(--good-bg); }
.correct { color:var(--warn); background:var(--warn-bg); }
.human_review { color:var(--review); background:var(--review-bg); }
.actions { display:flex; flex-wrap:wrap; gap:.55rem; margin-top:1rem; }
.comparison { background:var(--diagram); border:1px solid var(--line); padding:1rem; margin-top:1rem; }
.comparison h3,.trace h3 { margin:0; }
.comparison p { max-width:66ch; }
.trace { margin-top:1.2rem; border-top:1px solid var(--rule); padding-top:1rem; }
.trace h3 { margin-bottom:.65rem; }
.trace details { border-bottom:1px solid var(--rule); min-width:0; }
summary { min-height:44px; padding:.7rem .3rem; font-weight:650; }
.receipt { margin:0; padding:.45rem .45rem .9rem; overflow-wrap:anywhere; }
.receipt ul { margin:.5rem 0; padding-left:1.45rem; }
.receipt li { margin:.4rem 0; }
.footer { border-top:1px solid var(--rule); padding-block:1.1rem 2.1rem; color:var(--muted); }
.footer .navLink { margin-left:-.8rem; }
.media-links { border-top:1px solid var(--rule); display:flex; flex-wrap:wrap; gap:1rem; padding:.55rem 0; }
#digest { overflow-wrap:anywhere; }
.status { position:absolute; width:1px; height:1px; overflow:hidden; clip-path:inset(50%); white-space:nowrap; }
@media (min-width:48rem) {
  .shell { padding-inline:2rem; }
  .workspace { grid-template-columns:minmax(12rem,1fr) minmax(0,3.2fr); gap:1.8rem; }
  .outputs { grid-template-columns:repeat(3,minmax(0,1fr)); }
  .casehead .tag { justify-self:start; }
}
@media (min-width:65rem) {
  .evidenceGrid { grid-template-columns:minmax(17rem,1.35fr) minmax(14rem,1fr); gap:1.5rem; }
  .shell { padding-inline:3rem; }
}
@media (prefers-reduced-motion:no-preference) {
  .btn,.navLink,summary { transition:background .16s ease; }
}
</style>
</head>
<body>
<a href="#decision" class="skip">Skip to decision</a>
<header class="top"><div class="shell">
  <div class="brand">FormTrace</div>
  <a class="navLink" id="top-audit" href="#audit">Audit files</a>
</div></header>
<main class="shell">
  <section class="hero">
    <span class="meta" id="run-caption">ContextCon #07 · Decision replay</span>
    <h1>Engineering decision replay</h1>
    <p>Follow two independent reviews of a synthetic document packet. See what changed when the process reviewer recovered the BOM evidence for the same revision.</p>
  </section>
  <div class="workspace">
    <nav class="sidebar" aria-label="Decision browser">
      <div class="field"><label for="cases">Select a decision</label><select id="cases"></select></div>
      <div class="pager">
        <button id="previous" class="btn" type="button">Previous</button>
        <button id="next" class="btn" type="button">Next</button>
      </div>
      <p class="meta" id="position"></p>
    </nav>
    <article class="panel article details" id="decision" tabindex="-1">
      <header class="casehead">
        <span class="meta" id="case-id"></span>
        <h2 id="case-title"></h2>
      </header>
      <dl class="outputs">
        <div><dt>Process only</dt><dd id="process-verdict"></dd></div>
        <div><dt>Recovered BOM</dt><dd id="bom-verdict"></dd></div>
        <div><dt>Final decision</dt><dd id="final-verdict"></dd></div>
      </dl>
      <div class="evidenceGrid">
        <section class="diagram" id="diagram" hidden>
          <h3>Socket clearance</h3>
          <figure>
            <svg viewBox="0 0 400 220" role="img" aria-labelledby="sectionTitle sectionDesc">
              <title id="sectionTitle">Cross-section normal to the socket axis</title>
              <desc id="sectionDesc"></desc>
              <path d="M269 35H350V155H269Z" fill="var(--metal)" stroke="var(--blue)" stroke-width="2"/>
              <path d="M277 35l-8 8m28-8l-28 28m48-28l-48 48m68-48l-68 68m81-61l-81 81m81-61l-81 81m81-61l-73 73m73-53l-53 53m53-33l-33 33m33-13l-13 13" stroke="var(--blue)" stroke-width="1"/>
              <circle cx="137" cy="95" r="94" fill="var(--surface)" stroke="var(--blue)" stroke-width="2"/>
              <path d="M44 95H232M137 1V211" stroke="var(--blue)" stroke-width="1" stroke-dasharray="4 4"/>
              <circle cx="137" cy="95" r="3" fill="var(--accent)"/>
              <path d="M137 94H229m-7-4 7 4-7 4m-78-8-7 4 7 4M137 131H269m-132-6v12m132-12v12m-7-10 7 4-7 4m-118-8-7 4 7 4" stroke="var(--ink)" fill="none"/>
              <path d="M231 77H267m-36-5v10m36-10v10" stroke="var(--accent)" fill="none" stroke-width="2"/>
              <text x="145" y="85" id="radiusText"></text>
              <text x="144" y="151" id="distanceText"></text>
              <rect x="227" y="48" width="44" height="21" rx="3" fill="var(--diagram)"/>
              <text x="249" y="64" text-anchor="middle" class="accent" id="gapText"></text>
              <text x="285" y="178">Wall</text><text x="53" y="209">Socket</text>
            </svg>
            <figcaption>Worst-case dimensions in mm. Drawing not to scale.</figcaption>
          </figure>
        </section>
        <section class="focusNote">
          <h3 id="basis-title">Why this decision?</h3>
          <p id="basis"></p>
          <p id="finding"></p>
          <p id="action"></p>
        </section>
      </div>
      <div class="actions">
        <button class="btn primary" id="trace-button" type="button" aria-controls="trace" aria-expanded="false">Inspect decision trace</button>
        <button class="btn" id="compare-button" type="button" aria-controls="comparison" aria-expanded="false" hidden>Compare corrected BOM</button>
      </div>
      <section id="comparison" class="comparison" aria-labelledby="comparison-heading" hidden>
        <h3 id="comparison-heading">One correction, a different decision</h3>
        <p id="compare-change"></p>
        <dl class="outputs">
          <div><dt>Original audit</dt><dd id="compare-original"></dd></div>
          <div><dt>Corrected audit</dt><dd id="compare-corrected"></dd></div>
          <div><dt>Process after rerun</dt><dd id="compare-process"></dd></div>
        </dl>
        <a class="navLink" id="corrected-audit" hidden>Download corrected audit JSON</a>
        <a class="navLink" id="corrected-native" hidden>Download corrected Meko traces</a>
      </section>
      <section id="trace" class="trace" aria-labelledby="trace-heading" hidden>
        <h3 id="trace-heading">Evidence by step</h3>
        <div id="trace-steps"></div>
      </section>
      <p class="status" id="screen-status" role="status"></p>
      <noscript><p>Enable JavaScript to inspect the embedded decision replay.</p></noscript>
    </article>
  </div>
  __MEDIA_LINKS__
  <footer class="footer" id="audit">
    <div>Scope: synthetic engineering documentation. A documentation pass does not authorize fabrication.</div>
    <div><a class="navLink" id="audit-json">Download audit JSON</a><a class="navLink" id="native-trace" hidden>Download Meko decision traces</a></div>
    <div class="meta" id="digest"></div>
  </footer>
</main>
<script type="application/json" id="replay-data">__PAYLOAD__</script>
<script>
'use strict';
const payload = JSON.parse(document.getElementById('replay-data').textContent);
const {audit, corrected, native, correctedNative} = payload;
const comparison = corrected ? corrected.decisions[0] : null;
const byId = id => document.getElementById(id);
const pick = (entry, tool) => entry.events.find(event => event.tool === tool);
const labels = {release:'Documentation pass', correct:'Correction required', human_review:'Human review'};
const processNames = {bend:'Sheet bend', milling:'Milled pocket', draft:'Mold draft', wall:'Wall thickness', draw:'Deep draw', socket:'Socket access'};
const stepTitles = {review_bom:'Review drawing, BOM and route', add_memory:'Store BOM evidence', verify_process:'Check process independently', search_memory:'Retrieve revision-specific evidence', decide:'Decide using both reviews'};
const dropdown = byId('cases');
const compareButton = byId('compare-button');
const traceButton = byId('trace-button');
const entries = audit.decisions;
const mainIndex = Math.max(0, entries.findIndex(entry => entry.case.id === 'SYW-12'));
let index = mainIndex;

function namedText(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function verdictAt(id, verdict) {
  byId(id).replaceChildren(namedText('span', labels[verdict] ?? 'Unavailable', 'tag ' + (labels[verdict] ? verdict : 'human_review')));
}

function showPanel(button, panel, open) {
  panel.hidden = !open;
  button.setAttribute('aria-expanded', String(open));
}

function diagram(entry) {
  const input = entry.case.process;
  const visible = input.kind === 'socket';
  byId('diagram').hidden = !visible;
  if (!visible) return;
  const radius = input.socket_max_diameter_mm / 2;
  const distance = input.axis_to_wall_mm - input.axis_to_wall_minus_mm;
  const gap = distance - radius;
  byId('radiusText').textContent = 'R ' + radius.toFixed(2);
  byId('distanceText').textContent = distance.toFixed(2);
  byId('gapText').textContent = gap.toFixed(2);
  byId('sectionDesc').textContent = 'Maximum socket radius ' + radius.toFixed(2) +
    ' millimeters. Minimum distance from axis to wall ' + distance.toFixed(2) +
    ' millimeters. Clearance ' + gap.toFixed(2) + ' millimeters.';
}

function summarize(event) {
  const data = event.output;
  if (event.tool === 'add_memory') {
    return ['Memory receipt: ' + data.id, 'Context key: ' + event.input.metadata.context_key, 'Saved evidence digest: ' + event.input.content_digest];
  }
  if (event.tool === 'search_memory') {
    return ['Query: ' + event.input.query,
      'Retrieved ' + data.length + ' record(s).',
      ...data.map(row => 'Memory receipt: ' + row.id)];
  }
  if (event.tool === 'decide') {
    return [data.basis, 'Recovered context ' + (data.context_influenced_verdict ? 'changed' : 'confirmed') + ' the process-only decision.'];
  }
  return [...data.evidence, data.action];
}

function renderTrace(entry) {
  const nodes = entry.events.map((event, step) => {
    const details = document.createElement('details');
    const body = document.createElement('div');
    body.className = 'receipt';
    body.append(namedText('div', event.actor + ' / ' + event.tool, 'meta'));
    const facts = document.createElement('ul');
    facts.append(...summarize(event).map(text => namedText('li', text)));
    body.append(facts);
    details.append(namedText('summary', (step + 1) + '. ' + stepTitles[event.tool]), body);
    return details;
  });
  byId('trace-steps').replaceChildren(...nodes);
}

function render(entry, updateHash) {
  const packet = entry.case;
  const process = pick(entry, 'verify_process').output;
  const review = pick(entry, 'decide');
  const bom = review.input.recovered_bom;
  dropdown.selectedIndex = index;
  byId('case-id').textContent = packet.id + ' · Revision ' + packet.revision;
  byId('case-title').textContent = packet.title;
  byId('position').textContent = 'Decision ' + (index + 1) + ' of ' + entries.length;
  byId('previous').disabled = index === 0;
  byId('next').disabled = index === entries.length - 1;
  verdictAt('process-verdict', process.verdict);
  verdictAt('bom-verdict', bom?.verdict);
  verdictAt('final-verdict', review.output.verdict);
  const difference = packet.documents.bom?.part_revision;
  byId('basis').textContent = difference && difference !== packet.revision
    ? 'The BOM references revision ' + difference + ', while the active drawing is revision ' + packet.revision + '.'
    : review.output.basis;
  byId('finding').textContent = process.evidence.at(-1) || '';
  byId('action').textContent = bom && bom.verdict === review.output.verdict ? bom.action : process.action;
  diagram(entry);
  renderTrace(entry);
  showPanel(traceButton, byId('trace'), false);
  showPanel(compareButton, byId('comparison'), false);
  compareButton.hidden = !comparison || comparison.case.id !== packet.id;
  if (!compareButton.hidden) {
    const corrected = pick(comparison, 'decide').output;
    byId('compare-change').textContent = 'BOM part revision ' + difference + ' → ' +
      comparison.case.documents.bom.part_revision + '. The active drawing stayed at revision ' + packet.revision +
      '. The same geometry was checked in a second ' + (audit.mode === 'meko' ? 'Meko' : 'offline') + ' run.';
    verdictAt('compare-original', review.output.verdict);
    verdictAt('compare-corrected', corrected.verdict);
    verdictAt('compare-process', corrected.process_only);
  }
  byId('screen-status').textContent = packet.id + ', ' + packet.title + '. ' + labels[review.output.verdict] + '.';
  if (updateHash) history.replaceState(null, '', '#' + packet.id);
}

function changeTo(target, updateHash) {
  index = target;
  render(entries[index], updateHash);
}

function wire(button, id) {
  const panel = byId(id);
  button.addEventListener('click', () => showPanel(button, panel, panel.hidden));
}

entries.forEach(entry => {
  const title = entry.case.id + ' · ' + processNames[entry.case.process.kind];
  dropdown.add(new Option(title, entry.case.id));
});
dropdown.addEventListener('change', () => changeTo(dropdown.selectedIndex, true));
byId('next').addEventListener('click', () => changeTo(index + 1, true));
byId('previous').addEventListener('click', () => changeTo(index - 1, true));
wire(traceButton, 'trace');
wire(compareButton, 'comparison');

byId('run-caption').textContent = 'ContextCon #07 · ' + (audit.mode === 'meko' ? 'Recorded Meko run' : 'Offline preview') + ' · ' + entries.length + ' decisions';
function auditDownload(id, data, filename) {
  if (!data) return;
  const link = byId(id);
  const blob = new Blob([JSON.stringify(data, null, 2) + '\n'], {type:'application/json'});
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.hidden = false;
}
auditDownload('audit-json', audit, 'formtrace-audit.json');
auditDownload('native-trace', native, 'formtrace-native-traces.json');
auditDownload('corrected-audit', corrected, 'formtrace-corrected-audit.json');
auditDownload('corrected-native', correctedNative, 'formtrace-corrected-native-traces.json');
byId('digest').textContent = 'Audit SHA-256 ' + audit.audit_digest;
const initial = entries.findIndex(entry => '#' + entry.case.id === location.hash);
changeTo(initial < 0 ? mainIndex : initial, false);
</script>
</body>
</html>
"""


def read_audit(path):
    audit = json.loads(path.read_text(encoding="utf-8"))
    replay(audit)
    return audit


def build(audit_path, corrected_path, output):
    audit = read_audit(audit_path)
    corrected = None
    native_path = audit_path.with_name("meko-traces.json")
    corrected_native = None
    if corrected_path:
        corrected = read_audit(corrected_path)
        if corrected["mode"] != audit["mode"] or len(corrected["decisions"]) != 1:
            raise ValueError("Comparison requires one independently replayable case in the same mode.")
        comparison = corrected["decisions"][0]
        originals = [item["case"] for item in audit["decisions"] if item["case"]["id"] == comparison["case"]["id"]]
        if len(originals) != 1:
            raise ValueError("Comparison requires a single matching case in the original audit.")
        original = originals[0]
        expected = deepcopy(original)
        corrected_bom = comparison["case"]["documents"]["bom"]
        expected["documents"]["bom"].update(
            part_revision=original["revision"], ref=corrected_bom["ref"]
        )
        if original["documents"]["bom"]["part_revision"] == original["revision"] or expected != comparison["case"]:
            raise ValueError("Comparison must change only the BOM revision and its document reference.")
        if corrected["mode"] == "meko":
            corrected_native = json.loads(corrected_path.with_name("meko-traces.json").read_text(encoding="utf-8"))
    native = json.loads(native_path.read_text(encoding="utf-8")) if audit["mode"] == "meko" else None
    output.parent.mkdir(exist_ok=True, parents=True)
    payload = dict(audit=audit, corrected=corrected, native=native, correctedNative=corrected_native)
    safe_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    media_links = []
    if (output.parent / "video.html").is_file():
        media_links.append('<a class="navLink" href="video.html">Watch the walkthrough</a>')
    if (output.parent / "FormTrace.pptx").is_file():
        media_links.append('<a class="navLink" href="FormTrace.pptx">Download the presentation</a>')
    media = '<nav class="media-links" aria-label="Presentation">' + "".join(media_links) + '</nav>' if media_links else ""
    page = PAGE.replace("__MEDIA_LINKS__", media).replace("__PAYLOAD__", safe_json)
    output.write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=ROOT / "reports/meko/audit.json")
    parser.add_argument("--comparison", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/index.html")
    args = parser.parse_args()
    corrected = ROOT / "reports/meko-counterfactual/audit.json"
    build(args.audit, args.comparison or (corrected if corrected.is_file() and args.audit == ROOT / "reports/meko/audit.json" else None), args.output)


if __name__ == "__main__":
    main()
