from pathlib import Path
import json,re,sys,hashlib,xml.etree.ElementTree as ET
W=Path(__file__).parent
sys.path.insert(0,str(W.resolve()))
from extract_layout import extract
sys.path.insert(0,str(Path('.agents/skills/english-reading-html/scripts').resolve()))
from validate_content import validate
from render_html import render,TEMPLATE
lesson=json.loads((W/'lesson.json').read_text());fresh,_=extract((W/'pdf_path.txt').read_text())
counts=validate(lesson,fresh)
r=ET.parse(W/'poppler.html').getroot();ns={'h':'http://www.w3.org/1999/xhtml'};pages=r.findall('.//h:page',ns)
limits={2:330,4:420,7:505,12:210,13:265}
ko_limits={2:295,4:405,7:470,12:190,13:235}
comparisons=[]
for c in lesson['chapters']:
 pi=c['sentences'][0]['pdf_page']
 for lang in ['en','ko']:
  words=[]
  for w in pages[pi-1].findall('.//h:word',ns):
   x,y=float(w.get('xMin')),float(w.get('yMin'));h=float(w.get('yMax'))-y
   if lang=='en':ok=x<412 and 110<y<limits[pi] and 8.5<h<9.5
   else:ok=415<x<563 and 110<y<ko_limits[pi] and 7.4<h<8.1
   if ok:words.append((y,x,w.text or ''))
  rows=[]
  for y,x,t in sorted(words):
   if not rows or y-rows[-1][0]>2:rows.append([y,[]])
   rows[-1][1].append((x,t))
  actual=' '.join(t for _,row in rows for x,t in sorted(row))
  expected=' '.join(s[lang] for s in c['sentences'])
  clean=lambda t:re.sub(r'\s+','',t)
  assert clean(actual)==clean(expected),(pi,lang,actual,expected)
  comparisons.append({'page':pi,'language':lang,'poppler_text_matches':True})
out=Path((W/'html_path.txt').read_text());html=out.read_text()
assert html==render(lesson,fresh),'Artifact differs from preserved template renderer'
css=lambda s:re.findall(r'<style[^>]*>(.*?)</style>',s,re.S)
assert css(html)==css(TEMPLATE.read_text())
assert not re.search(r'<(?:script|link)[^>]+(?:src|href)=[\"\']https?://',html)
report={'counts':counts,'independent_poppler_comparison':comparisons,'template_css_unchanged':True,'exact_render_matches':True,'pdf_sha256':fresh['source']['sha256'],'html_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'READING 본문 1–5, numbered bilingual panels on PDF pages 2,4,7,12,13','page_accounting':{'1':'Pre-reading overview','2-14':'Reading panels and repeated sentence/grammar explanations; unique full text extracted from 2,4,7,12,13','15-18':'Dialogue activities','19-25':'Before/after reading, vocabulary, writing, wrap-up activities'},'browser_visual_check':'Blocked by browser file URL policy; no workaround attempted','source_notes':['PDF physical line breaks normalized to spaces in supplied Korean translation.','본문 3 문장 11: provided Korean 그들은 preserved; singular which explained in grammar note.']}
(W/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
