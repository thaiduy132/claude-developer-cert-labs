"""Export an exam question bank to the same JSON/HTML/PDF format as ccdv-f.

Usage: python export_exam.py ccar-f
Requires: playwright (with Chromium installed), pypdf.
Offline: reads the saved <exam>/source.html and never connects to the network.
"""
import argparse
import html
import json
import re
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader


def export(root):
    root = Path(root).resolve()
    exam = root.name
    root.mkdir(exist_ok=True)
    source_path = root / 'source.html'
    if not source_path.exists():
        raise SystemExit(f'Missing {source_path}. This script runs offline and does not download anything.')
    source = source_path.read_text(encoding='utf-8')
    chunks = [json.loads(x) for x in re.findall(r'self\.__next_f\.push\((.*?)\)</script>', source)]
    payload = ''.join(x[1] for x in chunks if len(x) > 1 and x[0] == 1 and isinstance(x[1], str))
    (root / 'payload.txt').write_bytes(payload.encode('utf-8'))
    raw = payload.encode('utf-8')
    text_records = {}
    offset = 0
    while offset < len(raw):
        record = re.match(rb'([0-9a-f]*):', raw[offset:])
        if not record:
            raise ValueError(f'Invalid source record at byte {offset}')
        body_start = offset + record.end()
        text_header = re.match(rb'T([0-9a-f]+),', raw[body_start:])
        if text_header:
            text_start = body_start + text_header.end()
            offset = text_start + int(text_header[1], 16)
            text_records[record[1].decode()] = raw[text_start:offset].decode('utf-8')
        else:
            newline = raw.find(b'\n', body_start)
            offset = len(raw) if newline < 0 else newline + 1

    def resolve(value):
        if isinstance(value, dict):
            return {k: resolve(v) for k, v in value.items()}
        if isinstance(value, list):
            return [resolve(v) for v in value]
        if isinstance(value, str) and re.fullmatch(r'\$[0-9a-f]+', value):
            if value[1:] not in text_records:
                raise ValueError('Unresolved source reference: ' + value)
            return text_records[value[1:]]
        return value

    start = payload.index('"questions":') + len('"questions":')
    questions = resolve(json.JSONDecoder().raw_decode(payload[start:])[0])
    assert questions and len({q['id'] for q in questions}) == len(questions)
    assert [q['title'] for q in questions] == [f'Question {i}' for i in range(1, len(questions) + 1)]

    def answer(q):
        interaction = q['interaction']
        kind = interaction['type']
        if kind in ('single_choice', 'multiple_choice'):
            ids = interaction['correctOptionIds']
            assert ids and set(ids) <= {o['id'] for o in interaction['options']}
            return ', '.join(x.upper() for x in ids)
        if kind == 'true_false':
            values = interaction['correctValues']
            assert set(values) == {s['id'] for s in interaction['statements']}
            assert all(isinstance(v, bool) for v in values.values())
            return '; '.join(f'{i}: {"Yes" if values[s["id"]] else "No"}' for i, s in enumerate(interaction['statements'], 1))
        if kind == 'matching':
            pairs = interaction['correctPairs']
            assert set(pairs) == {s['id'] for s in interaction['prompts']}
            assert set(pairs.values()) <= {c['id'] for c in interaction['choices']}
            return '; '.join(f'{i}: {pairs[s["id"]].upper()}' for i, s in enumerate(interaction['prompts'], 1))
        raise ValueError(kind)

    def text(value):
        escaped = html.escape(str(value))
        escaped = re.sub(r'`([^`]+)`', r'<code>\1</code>', escaped)
        escaped = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', escaped)
        return escaped.replace('\\n', '<br>').replace('\n', '<br>')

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
            elif kind == 'callout':
                output.append('<aside class="callout"><strong>' + text(item.get('title', 'Source note')) + '</strong><p>' + text(item['text']) + '</p></aside>')
            else:
                raise ValueError(item)
        return ''.join(output)

    for q in questions:
        assert q['prompt'] and q['explanation']
        answer(q)
    (root / 'questions.json').write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding='utf-8')
    # Reuse the reference document's typography, page layout, and answer styling.
    reference = Path(__file__).resolve().parent / 'ccdv-f' / 'CCDV-F_Questions_and_Answers.html'
    style = re.search(r'<style>(.*?)</style>', reference.read_text(encoding='utf-8'), re.S)[1]
    style += '\n.callout { background:#fff6df; border-left:3px solid #b68425; padding:3mm; margin:4mm 0; }\n'
    style += '.key { break-inside:avoid; overflow-wrap:anywhere; }\n'
    titles = {'ccar-f': 'Claude Certified Architect<br>Foundations', 'ccar-p': 'Claude Certified Architect<br>Professional', 'ccao-f': 'Claude Certified Associate<br>Foundations'}
    label = exam.upper()
    parts = [f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{label} Questions and Answers</title><style>{style}</style><body>']
    parts.append(f'''<section class="cover"><p class="eyebrow">PRACTICE QUESTION BANK</p>
<h1>{titles[exam]}</h1><h2>{len(questions)} Questions &amp; Answers</h2>
<p>Complete question text, all answer choices, source answer keys, and explanations.</p>
<div class="meta"><p><strong>Exported:</strong> 1 November 2026</p></div>
<h3>About this export</h3><p>This document reproduces the practice material and answer keys supplied with the question bank. Answers have not been independently verified. Source notes and disagreements, where present, are preserved in the explanations. Learn more references are retained as supplied; some are titles without URLs.</p>
<p>The answer key follows on the next page. Each question then includes its answer and explanation. For statement and matching questions, answer-key numbers refer to the rows in their displayed order.</p></section>''')
    parts.append('<section class="index"><h2>Answer key</h2><div class="keys">')
    for i, q in enumerate(questions, 1):
        parts.append(f'<div class="key"><a href="#{html.escape(q["id"])}">{i:03}</a> &nbsp; <strong>{answer(q)}</strong></div>')
    parts.append('</div></section>')
    for q in questions:
        interaction = q['interaction']
        kind = interaction['type']
        badge = {'single_choice': 'Select one answer', 'multiple_choice': 'Select all that apply', 'true_false': 'Select Yes or No for each statement', 'matching': 'Match each row to a choice'}[kind]
        parts.append(f'<article class="question" id="{html.escape(q["id"])}"><h2>{text(q["title"])}</h2><p class="badge">{badge}</p>')
        parts.append(blocks(q['prompt']))
        if kind in ('single_choice', 'multiple_choice'):
            options = [(o['id'].upper(), o['label']) for o in interaction['options']]
        else:
            rows = interaction['statements'] if kind == 'true_false' else interaction['prompts']
            options = [(str(i), row['label']) for i, row in enumerate(rows, 1)]
        for key, value in options:
            parts.append(f'<div class="option"><span class="letter">{text(key)}.</span><div>{text(value)}</div></div>')
        if kind == 'matching':
            parts.append('<h3>Choices</h3>')
            for choice in interaction['choices']:
                parts.append(f'<p><strong>{text(choice["id"].upper())}.</strong> {text(choice["label"])}</p>')
            choices = {c['id']: c['label'] for c in interaction['choices']}
            detailed = '<br>'.join(f'{i}. {text(choices[interaction["correctPairs"][row["id"]]])}' for i, row in enumerate(interaction['prompts'], 1))
        else:
            detailed = answer(q)
        parts.append(f'<div class="answer">Correct answer: {detailed}</div><div class="explanations"><h3>Explanation</h3>')
        parts.append(blocks(q['explanation']))
        if q.get('optionExplanations'):
            parts.append('<h3>Why each option is correct or incorrect</h3>')
            for reason in q['optionExplanations']:
                parts.append(f'<div class="option-reason"><strong>Option {text(reason["optionId"].upper())}</strong>{blocks(reason["content"])}</div>')
        for note in q.get('review', {}).get('notes', []):
            parts.append('<p><strong>Source review note:</strong> ' + text(note) + '</p>')
        parts.append('</div></article>')
    parts.append('</body></html>')
    html_path = root / f'{label}_Questions_and_Answers.html'
    html_path.write_text(''.join(parts), encoding='utf-8')
    pdf_path = root / f'{label}_Questions_and_Answers.pdf'
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(html_path.as_uri())
        assert page.locator('article.question').count() == len(questions)
        page.pdf(path=str(pdf_path), format='A4', print_background=True, display_header_footer=True,
                 header_template='<div></div>',
                 footer_template=f'<div style="font-family:Arial;font-size:8px;color:#637789;width:100%;padding:0 17mm;display:flex;justify-content:space-between"><span>{label} · practice questions</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
                 prefer_css_page_size=True)
        browser.close()
    reader = PdfReader(pdf_path)
    pdf_text = '\n'.join(page.extract_text() for page in reader.pages)
    for q in questions:
        assert q['title'] in pdf_text, q['id']
    assert len(re.findall(r'Correct answer:', pdf_text)) >= len(questions)
    result = {'exam': exam, 'questions': len(questions), 'pages': len(reader.pages), 'pdf_bytes': pdf_path.stat().st_size,
              'question_types': dict(Counter(q['interaction']['type'] for q in questions))}
    (root / 'validation.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exam', choices=['ccar-f', 'ccar-p', 'ccao-f'])
    args = parser.parse_args()
    export(Path(__file__).resolve().parent / args.exam)
