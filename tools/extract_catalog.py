"""Extract candidate bibliographic table from Tesseract TSV; no claim of verification."""
import argparse,csv,json,collections,pathlib,re,statistics
SOURCE='Trần Trọng Đăng Đàn (2000), Phụ lục II.C.5'
def extract(file):
 page=int(file.stem)
 with file.open(encoding='utf-8') as f: rows=list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
 width=int(rows[0]['width']); lines=collections.OrderedDict()
 for r in rows:
  if r['level']!='5' or not r['text'].strip():continue
  key=tuple(r[k] for k in ('block_num','par_num','line_num'))
  lines.setdefault(key,[]).append(r)
 # Table column starts close to 56% page width; refine by clustering observed lefts.
 counts=collections.Counter(round(int(r['left'])/8)*8 for rs in lines.values() for r in rs if .51*width<int(r['left'])<.64*width)
 threshold=(counts.most_common(1)[0][0]-12) if counts else .55*width
 items=[]; current=None
 for idx,rs in enumerate(lines.values()):
  words=sorted(rs,key=lambda r:int(r['left'])); fst=words[0]['text']; x=int(words[0]['left']); y=int(words[0]['top'])
  if y<.09*int(rows[0]['height']):continue
  if page==827 and ('BẰNG TRA' in ' '.join(r['text'] for r in words) or 'Ghi chú' in ' '.join(r['text'] for r in words)): break
  new=x<.18*width and (re.match(r'^[({\[]?[0-9lI!@?]{1,4}[)\]}]?$|^[({\[]',fst) is not None)
  if new:
   if current: items.append(current)
   current={'id_ocr':fst,'title':'','author':'','group':1,'page':page,'printed':page+3,'status':'OCR ứng viên — chưa đối chiếu ảnh','note':'Mục 5; danh mục tổng hợp 1975–1977; số thứ tự và cột có thể nhận dạng sai.','source':SOURCE}
   words=words[1:]
  if current:
   if page==827 and len(items)>=7 and not new:
    # The author-index section starts immediately after the last numbered record.
    if any('TRA' in w['text'] for w in words):break
   for k,seg in [('title',[w['text'] for w in words if int(w['left'])<threshold]),('author',[w['text'] for w in words if int(w['left'])>=threshold])]:
    if seg: current[k]=(' '.join([current[k],*seg])).strip()
 if current:items.append(current)
 return [x for x in items if x['title'] and len(x['title'])<220]
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('tsv_dir');p.add_argument('output');a=p.parse_args()
 rows=[]
 for f in sorted(pathlib.Path(a.tsv_dir).glob('*.txt')):
  if 800<=int(f.stem)<=827: rows+=extract(f)
 pathlib.Path(a.output).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print(len(rows),'candidate records')
