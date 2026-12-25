"""Document-specific adapter: the five READING panels, with geometry evidence."""
import hashlib,json,re,unicodedata
from pathlib import Path
import fitz
PAGES=[2,4,7,12,13]
COUNT=[7,10,13,3,5]
def norm(s):return ' '.join(s.split())
def extract(path):
 path=Path(path);chapters=[];evidence=[]
 with fitz.open(path) as doc:
  assert len(doc)==25,'Unexpected PDF page count'
  for ci,(pi,expected) in enumerate(zip(PAGES,COUNT),1):
   page=doc[pi-1]
   spans=[s for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
   end=next(s['bbox'][1] for s in spans if s['text'].strip()=='Sentence Structures')-3
   regions={}
   for lang in ['en','ko']:
    candidates=[]
    for s in spans:
     x,y,x1,y1=s['bbox'];size=s['size'];txt=s['text']
     if not (110<y<end):continue
     if lang=='en' and not(x<412 and (s['color']==16185078 or (s['color']==0 and abs(size-9)<.15))):continue
     if lang=='ko' and not(x>=416 and (s['color']==16185078 or (s['color']==0 and abs(size-7.56)<.15))):continue
     candidates.append(s)
    rows=[]
    for s in sorted(candidates,key=lambda s:(s['origin'][1],s['bbox'][0])):
     baseline=s['origin'][1]
     if not rows or abs(rows[-1][0]-baseline)>2:rows.append([baseline,[]])
     rows[-1][1].append(s)
    parts=[]
    for _,row in rows:
     for s in sorted(row,key=lambda s:s['bbox'][0]):
      parts.append(f"§{s['text']}§" if s['color']==16185078 else s['text'])
     parts.append('\n')
    raw=''.join(parts)
    pairs=re.split(r'§(\d+)§',raw)
    assert not pairs[0].strip(),(pi,lang,pairs[0])
    texts={int(pairs[i]):norm(pairs[i+1]) for i in range(1,len(pairs),2)}
    assert list(texts)==list(range(1,expected+1)),(pi,lang,list(texts))
    # Decorative grammar brackets create physical gaps before punctuation.
    if lang=='en':texts={k:re.sub(r'\s+([,.?!])',r'\1',v) for k,v in texts.items()}
    regions[lang]=texts
    evidence.append({'page':pi,'language':lang,'bbox':[34 if lang=='en' else 416,110,412 if lang=='en' else 562,end],'raw':raw})
   chapters.append({'id':f'p{pi}-reading{ci}','label':f'본문 {ci}','source':str(pi),'sentences':[{'no':n,'en':regions['en'][n],'ko':regions['ko'][n],'pdf_page':pi,'printed_page':str(pi)} for n in range(1,expected+1)]})
 return {'schema_version':1,'source':{'filename':unicodedata.normalize('NFC',path.name),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'page_count':25},'chapters':chapters},evidence
if __name__=='__main__':
 p=Path(__file__).parent
 data,evidence=extract((p/'pdf_path.txt').read_text())
 (p/'source.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
 (p/'regions.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
 for c in data['chapters']:
  print(c['label'])
  for s in c['sentences']:print(s['no'],s['en'],'\n',s['ko'])
