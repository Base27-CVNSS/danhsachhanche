#!/usr/bin/env python3
"""OCR tiếng Việt có thể tiếp tục; tạo TXT, JSON và báo cáo theo trang PDF."""
import argparse, concurrent.futures, hashlib, json, os, pathlib, subprocess, tempfile, unicodedata
import fitz

def export(pdf, out, dpi=240, workers=4, lang='vie+eng', tessdata=None, start=1, end=None):
    pdf=pathlib.Path(pdf); out=pathlib.Path(out); out.mkdir(parents=True,exist_ok=True)
    digest=hashlib.file_digest(pdf.open('rb'),'sha256').hexdigest()
    with fitz.open(pdf) as doc: total=len(doc)
    cache=out/'pages'; cache.mkdir(exist_ok=True)
    config=dict(source=pdf.name,sha256=digest,pages=total,dpi=dpi,language=lang)
    cfg=out/'source.json'
    if cfg.exists() and json.loads(cfg.read_text(encoding='utf-8'))!=config:
        raise ValueError('Nguồn hoặc cấu hình thay đổi; hãy chọn thư mục đầu ra mới.')
    cfg.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    def work(n):
        file=cache/f'{n:04}.txt'
        if file.exists(): return
        with fitz.open(pdf) as doc:
            page=doc[n-1]; native=page.get_text().strip()
            if len(native)>20: value=native
            else:
                args=['tesseract','stdin','stdout','-l',lang,'--psm','3']
                if tessdata: args.extend(['--tessdata-dir',tessdata])
                pix=page.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY)
                value=subprocess.run(args,input=pix.tobytes('png'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,env=dict(os.environ,OMP_THREAD_LIMIT='1')).stdout.decode()
        tmp=file.with_suffix('.tmp'); tmp.write_text(unicodedata.normalize('NFC',value),encoding='utf-8'); tmp.replace(file)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for n,_ in zip(range(start,min(total,end or total)+1),pool.map(work,range(start,min(total,end or total)+1))):
            if n%10==0: print(f'Đã xử lý trang {n}/{total}',flush=True)
    rows=[dict(page=int(p.stem),text=p.read_text(encoding='utf-8')) for p in sorted(cache.glob('*.txt'))]
    bundle=dict(**config,processed=len(rows),pages_data=rows,notice='OCR tự động; phải đối chiếu bản scan.')
    (out/'corpus.json').write_text(json.dumps(bundle,ensure_ascii=False),encoding='utf-8')
    (out/'corpus.txt').write_text('\n\n'.join(f'===== PDF {x["page"]:04} =====\n{x["text"]}' for x in rows),encoding='utf-8')
    print(f'{len(rows)}/{total} trang; {sum(not x["text"].strip() for x in rows)} trang không có chữ.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('pdf'); p.add_argument('--out',default='private-data'); p.add_argument('--dpi',type=int,default=240); p.add_argument('--workers',type=int,default=4);p.add_argument('--lang',default='vie+eng');p.add_argument('--tessdata');p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int)
    a=p.parse_args(); export(a.pdf,a.out,a.dpi,a.workers,a.lang,a.tessdata,a.start,a.end)
