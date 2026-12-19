"""Reconcile original catalog against 300 DPI TSV and author index OCR.
Human transcriptions are separate from automated comparison, with source pages.
"""
import json, pathlib, re, unicodedata, collections, csv
root=pathlib.Path(__file__).resolve().parents[1]
def n(v):
 return re.sub(r'[^\w]+',' ',unicodedata.normalize('NFC',v or '').casefold()).strip()
def plain(v):
 return re.sub(r'[^a-z0-9]+',' ',''.join(c for c in unicodedata.normalize('NFD',v.casefold().replace('đ','d')) if not unicodedata.combining(c))).strip()
def clean(v):
 return unicodedata.normalize('NFC', re.sub(r'\s+',' ',v)).strip()
def references(folder):
 out=collections.defaultdict(list)
 for f in sorted(pathlib.Path(folder).glob('*.txt')):
  page=int(f.stem.split('-')[0]); chunks=re.split(r'(?m)^\s*(?:[-~–—]|[0-9$§]{1,3}\))\s*',f.read_text())
  for chunk in chunks:
   if ':' not in chunk:continue
   name,nums=chunk.split(':',1);name=clean(name)
   if not name or len(name)>100:continue
   nums=nums.split('Cấm')[0].split('cấm')[0]
   for num in re.findall(r'(?<!\d)\d{1,3}(?!\d)',nums):
    if 1<=int(num)<=932:out[int(num)].append((name,page))
 return out
def reconcile(old,second,manual,dates,folder):
 a=collections.defaultdict(list);b=collections.defaultdict(list)
 for x in old:a[x['page']].append(x)
 for x in second:b[x['page']].append(x)
 idx=references(folder); stats=collections.Counter()
 for page,records in a.items():
  aligned=len(records)==len(b[page])
  for pos,r in enumerate(records):
   r['title_raw']=r['title'];r['author_raw']=r['author']
   r['title']=clean(r['title']);r['author']=clean(r['author']).strip(' -–—.,;')
   r['publication_year']=None;r['publication_source']='';r['publication_note']='';r['restriction_period']='1975–1977 (danh mục tổng hợp)';r['source_year']=2000
   r['review_status']='needs_review';r['review_note']='Chưa đối chiếu ảnh từng dòng; OCR có thể sai.'
   num=r['number']; candidates=idx.get(num,[])
   # Only count exact accent-insensitive full-name agreement; no auto rewriting.
   matches=[(x,p) for x,p in candidates if plain(x)==plain(r['author'])]
   if matches:
    r['author_index_page']=matches[0][1];r['author_index_name']=matches[0][0];stats['index_match']+=1
   if aligned:
    alt=b[page][pos];r['ocr_title_300']=clean(alt['title']);r['ocr_author_300']=clean(alt['author'])
    if n(r['title'])==n(alt['title']) and n(r['author'])==n(alt['author']):
     r['review_status']='ocr_agreement';r['review_note']='OCR 200 và 300 DPI trùng khớp sau chuẩn hóa; chưa kiểm chứng ảnh.';stats['ocr_agreement']+=1
    else:
     r['review_note']='Hai lượt OCR khác nhau; đối chiếu ảnh nguồn trước khi trích dẫn.';stats['ocr_disagreement']+=1
   else:
    r['review_note']='Không ghép tự động vì số dòng OCR khác nhau; giữ nguyên OCR ban đầu.';stats['unaligned']+=1
   if str(num) in manual:
    r['title'],r['author']=manual[str(num)];r['review_status']='image_verified';r['review_note']='Đối chiếu trực tiếp nhan đề và tên tác giả trên ảnh trang in.';stats['image_verified']+=1
   if str(num) in dates:
    d=dates[str(num)];r['publication_year']=d['year'];r['publication_source']=d['url'];r['publication_note']=d['note'];stats['year_sourced']+=1
    if d.get('standard_title'):r['title_standard']=d['standard_title']
   r['status']={'image_verified':'Đã đối chiếu ảnh trang','ocr_agreement':'Hai lượt OCR trùng — chưa đối chiếu ảnh','needs_review':'Cần hiệu đính OCR'}[r['review_status']]
 return old,dict(stats)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('original');p.add_argument('second');p.add_argument('author_index');p.add_argument('manual');p.add_argument('dates');p.add_argument('out');args=p.parse_args()
 read=lambda path:json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
 data,stats=reconcile(read(args.original),read(args.second),read(args.manual),read(args.dates),args.author_index)
 out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
 assert len(data)==932 and [r['number'] for r in data]==list(range(1,933))
 (out/'catalog.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (out/'catalog.js').write_text('window.CATALOG='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 fields=list(dict.fromkeys(k for r in data for k in r))
 with (out/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
 (out/'review-summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
 print(stats)
