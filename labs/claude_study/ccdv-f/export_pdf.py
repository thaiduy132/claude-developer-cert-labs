import html
import json
import pathlib
import re
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parent
payload = (ROOT / 'payload.txt').read_bytes()
questions = json.loads((ROOT / 'questions.json').read_text(encoding='utf-8'))

def resolve(value):
    if isinstance(value, dict):
        return {k: resolve(v) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v) for v in value]
    if isinstance(value, str) and re.fullmatch(r'\$[0-9a-f]+', value):
        key = value[1:].encode()
        match = re.search(key + rb':T([0-9a-f]+),', payload)
        assert match, value
        length = int(match[1], 16)
        return payload[match.end():match.end() + length].decode('utf-8')
    return value

questions = resolve(questions)
assert len(questions) == 110
assert len({q['id'] for q in questions}) == 110
assert [q['id'] for q in questions] == [f'ccdv-f-q{i:03}' for i in range(1, 111)]
for q in questions:
    assert q['prompt'] and q['explanation']
    assert set(q['interaction']['correctOptionIds']) <= {o['id'] for o in q['interaction']['options']}
    assert q['interaction']['correctOptionIds']
(ROOT / 'questions.json').write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding='utf-8')

def text(value):
    escaped = html.escape(str(value))
    escaped = re.sub(r'`([^`]+)`', r'<code>\1</code>', escaped)
    escaped = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', escaped)
    return escaped.replace('\n', '<br>')

def blocks(items):
    output = []
    for item in items:
        kind = item['type']
        if kind == 'paragraph':
            output.append('<p>' + text(item['text']) + '</p>')
        elif kind == 'heading':
            output.append('<h3>' + text(item['text']) + '</h3>')
        elif kind == 'list':
            tag = 'ol' if item.get('ordered') else 'ul'
            output.append(f'<{tag}>' + ''.join('<li>' + text(x) + '</li>' for x in item['items']) + f'</{tag}>')
        else:
            raise ValueError(item)
    return ''.join(output)

style = '''
@page { size: A4; margin: 17mm 17mm 19mm; }
* { box-sizing: border-box; }
body { font: 10.5pt/1.47 Arial, sans-serif; color: #192738; margin: 0; }
h1 { font-size: 30pt; line-height: 1.15; margin: 12mm 0 7mm; color: #163e58; }
h2 { font-size: 18pt; margin: 0 0 5mm; color: #163e58; }
h3 { font-size: 11pt; margin: 5mm 0 2mm; }
p { margin: 0 0 3mm; overflow-wrap: anywhere; }
a { color: #205d79; }
.cover { break-after: page; padding-top: 20mm; }
.eyebrow { color: #637789; font-size: 11pt; letter-spacing: 1pt; }
.meta { margin-top: 14mm; padding: 6mm; background: #eef4f7; }
.index { break-after: page; }
.keys { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.5mm 4mm; font-size: 10pt; }
.key { padding: 1.6mm 0; border-bottom: 1px solid #dce4ea; }
.question { break-before: page; }
.badge { color: #637789; margin-bottom: 4mm; font-size: 9pt; }
.option { display: flex; gap: 3mm; margin: 0 0 2.5mm; break-inside: avoid; }
.letter { font-weight: bold; min-width: 5mm; }
.answer { padding: 3mm 4mm; margin: 5mm 0 4mm; background: #eaf3ef; border-left: 3px solid #327359; font-weight: bold; }
.explanations { border-top: 1px solid #dce4ea; padding-top: 4mm; }
.option-reason { margin-bottom: 3mm; }
code { font: 9.2pt/1.4 Consolas, monospace; background: #f0f3f5; overflow-wrap: anywhere; }
ul, ol { padding-left: 6mm; }
'''

parts = [f'<!doctype html><html lang="en"><meta charset="utf-8"><title>CCDV-F Questions and Answers</title><style>{style}</style><body>']
parts.append(f'''<section class="cover"><p class="eyebrow">PRACTICE QUESTION BANK</p>
<h1>Claude Certified Developer<br>Foundations</h1><h2>110 Questions &amp; Answers</h2>
<p>Complete question text, all answer choices, source answer keys, and explanations.</p>
<div class="meta"><p><strong>Exported:</strong> 1 November 2026</p></div>
<h3>About this export</h3><p>This document reproduces the practice material and answer keys supplied with the question bank. Answers have not been independently verified. Source notes and disagreements, where present, are preserved in the explanations.</p>
<p>Questions 54–56 are described as illustrative sample questions. Learn more references are retained as supplied; some are titles without URLs.</p>
<p>The answer key follows on the next page. Each question then includes its answer and explanation.</p></section>''')
parts.append('<section class="index"><h2>Answer key</h2><div class="keys">')
for q in questions:
    number = int(q['id'].split('q')[-1])
    answer = ', '.join(x.upper() for x in q['interaction']['correctOptionIds'])
    parts.append(f'<div class="key"><a href="#{q["id"]}">{number:03}</a> &nbsp; <strong>{answer}</strong></div>')
parts.append('</div></section>')
for q in questions:
    interaction = q['interaction']
    answer = ', '.join(x.upper() for x in interaction['correctOptionIds'])
    parts.append(f'<article class="question" id="{q["id"]}"><h2>{text(q["title"])}</h2>')
    parts.append('<p class="badge">' + ('Select all that apply' if interaction['type'] != 'single_choice' else 'Select one answer') + '</p>')
    parts.append(blocks(q['prompt']))
    for o in interaction['options']:
        parts.append(f'<div class="option"><span class="letter">{text(o["id"].upper())}.</span><div>{text(o["label"])}</div></div>')
    parts.append(f'<div class="answer">Correct answer: {answer}</div><div class="explanations"><h3>Explanation</h3>')
    parts.append(blocks(q['explanation']))
    if q.get('optionExplanations'):
        parts.append('<h3>Why each option is correct or incorrect</h3>')
        for reason in q['optionExplanations']:
            parts.append(f'<div class="option-reason"><strong>Option {text(reason["optionId"].upper())}</strong>{blocks(reason["content"])}</div>')
    for note in q.get('review', {}).get('notes', []):
        parts.append('<p><strong>Source review note:</strong> ' + text(note) + '</p>')
    parts.append('</div></article>')
parts.append('</body></html>')
html_path = ROOT / 'CCDV-F_Questions_and_Answers.html'
html_path.write_text(''.join(parts), encoding='utf-8')
pdf_path = ROOT / 'CCDV-F_Questions_and_Answers.pdf'
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.goto(html_path.as_uri())
    page.pdf(path=str(pdf_path), format='A4', print_background=True, display_header_footer=True,
             header_template='<div></div>',
             footer_template='<div style="font-family:Arial;font-size:8px;color:#637789;width:100%;padding:0 17mm;display:flex;justify-content:space-between"><span>CCDV-F · practice questions</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
             prefer_css_page_size=True)
    browser.close()
reader = PdfReader(pdf_path)
pdf_text = '\n'.join(page.extract_text() for page in reader.pages)
for q in questions:
    assert q['title'] in pdf_text, q['id']
assert '$13' not in pdf_text
assert 'Question 110' in pdf_text
print(json.dumps({'pdf': str(pdf_path), 'pages': len(reader.pages), 'questions': len(questions), 'bytes': pdf_path.stat().st_size}))
