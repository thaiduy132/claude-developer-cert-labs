"""Render the one-hour Markdown guide. Requires markdown, playwright, pypdf."""
import html
import json
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
BASE = 'CCDV-F_One_Hour_Study_Guide'
source = (ROOT / f'{BASE}.md').read_text(encoding='utf-8')
body = markdown.markdown(source, extensions=['tables', 'fenced_code', 'sane_lists', 'toc'])
style = '''
@page { size: A4; margin: 16mm 16mm 18mm; }
* { box-sizing: border-box; }
body { font: 10pt/1.43 Arial, sans-serif; color: #203348; margin: 0; }
h1 { font-size: 28pt; line-height: 1.15; color: #154d62; margin: 4mm 0 7mm; }
h2 { font-size: 18pt; line-height: 1.25; color: #154d62; margin: 7mm 0 5mm; }
h3 { font-size: 12.5pt; color: #154d62; margin: 6mm 0 2.5mm; }
h1, h2, h3 { break-after: avoid; }
p { margin: 0 0 3mm; orphans: 3; widows: 3; }
ul, ol { padding-left: 6mm; margin: 2mm 0 4mm; }
li { margin-bottom: 1.5mm; }
a { color: #126080; text-decoration: none; overflow-wrap: anywhere; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0 5mm; font-size: 9pt; line-height: 1.35; }
thead { display: table-header-group; }
th { background: #154d62; color: white; text-align: left; }
th, td { border: 1px solid #cbd9df; padding: 2mm; vertical-align: top; overflow-wrap: anywhere; }
tbody tr:nth-child(even) { background: #f0f5f7; }
tr { break-inside: avoid; }
code { font: 9pt/1.45 Consolas, monospace; background: #edf2f5; overflow-wrap: anywhere; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; padding: 3mm; background: #edf2f5; border-left: 3px solid #54899b; break-inside: avoid; }
pre code { background: transparent; }
strong { color: #152f42; }
@media screen {
 body { max-width: 860px; margin: 35px auto; padding: 0 20px; }
 h2 { border-top: 2px solid #d4e3e8; padding-top: 24px; margin-top: 40px; }
}
'''
path = ROOT / f'{BASE}.html'
path.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(BASE.replace("_", " "))}</title><style>{style}</style></head><body>{body}</body></html>', encoding='utf-8')
pdf = ROOT / f'{BASE}.pdf'
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 960, 'height': 1100}, device_scale_factor=1)
    page.goto(path.as_uri())
    assert page.locator('h2').count() == 11
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    page.pdf(path=str(pdf), print_background=True, prefer_css_page_size=True, display_header_footer=True,
             header_template='<div></div>',
             footer_template='<div style="width:100%;padding:0 16mm;font:8px Arial;color:#617e8b;display:flex;justify-content:space-between"><span>CCDV-F · One-hour bridge from CCAR-F</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
    browser.close()
reader = PdfReader(pdf)
pages = [p.extract_text() for p in reader.pages]
text = '\n'.join(pages)
for label in ['Developer mindset', 'Prompts and output contracts', 'Tools and integration', 'Claude Code and permissions', 'Context and sessions', 'APIs, cost, and failures', 'Testing and production', 'Closed-book check', 'Answer explanations', 'Final recall card', 'Coverage map']:
    assert label in text, label
assert all(len(p.strip()) > 160 for p in pages), 'Very sparse or blank page'
assert 'Q108' in text and 'persistSession' in text and 'signature_delta' in text
print(json.dumps({'pdf': str(pdf), 'pages': len(pages), 'words_markdown': len(source.split()), 'bytes': pdf.stat().st_size, 'shortest_page_characters': min(map(len, pages))}))
