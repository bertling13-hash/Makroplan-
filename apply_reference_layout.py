"""Restore the approved single-row mobile navigation in the existing HTML build.
Usage: python apply_reference_layout.py input.html output.html
Only CSS is inserted; application logic and data are left unchanged.
"""
from pathlib import Path
import sys

CSS = '''<style id="mp-approved-navigation">
/* Approved reference 2026-12-12: six tabs, one row, quick actions above. */
nav.tabbar > .tabbar-inner {
  display:grid;
  grid-template-columns:repeat(6,minmax(0,1fr)) !important;
  max-width:600px !important;
  gap:2px !important;
  width:100%;
}
nav.tabbar > .tabbar-inner > .tab-button {
  min-width:0;
  min-height:48px;
  padding:4px 0;
  flex-direction:column;
  gap:3px;
  border-radius:15px;
}
nav.tabbar > .tabbar-inner > .tab-button > span {
  font-size:clamp(8px,2.25vw,11px);
  line-height:1.15;
  white-space:nowrap;
  overflow-wrap:normal;
  hyphens:none;
}
nav.tabbar > .tabbar-inner > .tab-button[aria-current="page"] {
  background:#cff34a;
  color:#073c32;
}
nav.tabbar #mpMobileQuickLauncher {
  width:min(100%,420px);
  margin:0 auto 6px;
  min-height:44px;
}
@media (max-width:620px) {
  nav.tabbar {padding-inline:10px;}
}
@media (max-width:350px) {
  nav.tabbar {padding-inline:4px;}
  nav.tabbar > .tabbar-inner {gap:0 !important;}
  nav.tabbar > .tabbar-inner > .tab-button > span {font-size:8px;}
}
</style>'''

def patch(text):
    if 'id="mp-approved-navigation"' in text:
        return text
    if text.count('</body>') != 1 or 'class="tabbar-inner"' not in text:
        raise ValueError('Expected existing MakroPlan navigation and one body end.')
    return text.replace('</body>', CSS+'\n</body>', 1)

if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit(__doc__)
    source,target=map(Path,sys.argv[1:])
    if source.resolve()==target.resolve():
        raise SystemExit('Choose a different output file.')
    target.write_bytes(patch(source.read_bytes().decode('utf-8')).encode('utf-8'))
