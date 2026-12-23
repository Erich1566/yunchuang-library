"""Fetch only page thumbnails. Run in this directory."""
import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

import cv2
import numpy as np
from PIL import Image, ImageDraw

from detect import detect


def url(title, page):
    title = title.replace(' ', '_')
    digest = hashlib.md5(title.encode()).hexdigest()
    name = quote(title, safe='')
    return (f'https://upload.wikimedia.org/wikipedia/commons/thumb/'
            f'{digest[0]}/{digest[:2]}/{name}/page{page}-1920px-{name}.jpg')


def read_page(args, page):
    name = f'kxzd-{args.volume}-p{page}-1920.jpg'
    source = args.source / name
    cached = Path('cache') / name
    remote = url(args.title, page) if args.title else None
    downloaded = 0
    if source.exists():
        data = source.read_bytes()
    elif cached.exists():
        data = cached.read_bytes()
        if remote != cached.with_suffix('.url').read_text():
            raise ValueError('cache origin mismatch')
    else:
        if not remote:
            raise ValueError(f'{name} missing, specify --title CommonsFile.pdf')
        time.sleep(2)
        req = urllib.request.Request(remote, headers={'User-Agent':'YunchuangKangxi/0.1 (page review)'})
        with urllib.request.urlopen(req, timeout=45) as response:
            if response.headers.get_content_type() != 'image/jpeg':
                raise ValueError('unexpected response')
            data = response.read(5_000_001)
        downloaded = len(data)
        if downloaded > 5_000_000:
            raise ValueError('page too large')
    image = cv2.imdecode(np.frombuffer(data,np.uint8), cv2.IMREAD_COLOR)
    if image is None or image.shape[1] != 1920:
        raise ValueError(name)
    if downloaded:
        cached.parent.mkdir(exist_ok=True)
        cached.with_suffix('.url').write_text(remote)
        cached.write_bytes(data)
    return image, dict(source=name, url=None if source.exists() else remote,
                       page=page, bytes=len(data), downloaded=downloaded,
                       sha256=hashlib.sha256(data).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('pages', nargs='+', type=int)
    parser.add_argument('--source',type=Path,default=Path('../../research/wuyingdian-sample'))
    parser.add_argument('--volume', default='zi')
    parser.add_argument('--title')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    out = args.out
    (out/'crops').mkdir(parents=True,exist_ok=True)
    pages, rows = [], []
    for page in sorted(set(args.pages)):
        image, info = read_page(args,page)
        pages.append(info)
        print(info,flush=True)
        candidates = list(detect(image))
        extra = json.loads(Path('extra.json').read_text()).get(f'{args.volume}{page}', [])
        candidates.extend((box,'manual') for box in extra)
        for i,(box,rule) in enumerate(candidates,1):
            key = f'{args.volume}{page}-{i:02}'
            x,y,w,h = box
            path = out/'crops'/f'{key}.png'
            if not cv2.imwrite(str(path),image[y:y+h,x:x+w]):
                raise IOError(path)
            rows.append(dict(id=key,page=page,source=info['source'],box=box,rule=rule))
    (out/'scan.json').write_text(json.dumps(dict(pages=pages,rows=rows),indent=2))
    for start in range(0,len(rows),80):
        group = rows[start:start+80]
        sheet = Image.new('RGB',(8*132,165*((len(group)+7)//8)),'white')
        draw = ImageDraw.Draw(sheet)
        for i,row in enumerate(group):
            x,y = i%8*132,i//8*165
            crop = Image.open(out/'crops'/(row['id']+'.png'))
            sheet.paste(crop,(x+(132-crop.width)//2,y+5))
            draw.text((x+10,y+132),row['id']+' '+row['rule'],
                      fill='#075d58' if row['rule']=='pass' else '#a43e27')
        sheet.save(out/f'sheet-{start//80+1}.png')
    print('Downloaded JPEG bytes',sum(p['downloaded'] for p in pages))


if __name__ == '__main__':
    main()
