"""Compile reviewed crops into an audit-only PUA font."""
import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from hanfont.vision import trace_glyphs_from_image_detailed


def compile_font(paths, output):
    shapes = {'.notdef': TTGlyphPen(None).glyph()}
    cmap = {}
    for code, outlines in paths.items():
        name = f'uni{code:04X}'
        cmap[code] = name
        pen = TTGlyphPen(None)
        svg = TransformPen(Cu2QuPen(pen, 1), (1,0,0,-1,0,880))
        for d in outlines:
            parse_path(d, svg)
        shapes[name] = pen.glyph()
    font = FontBuilder(1000,isTTF=True)
    font.setupGlyphOrder(list(shapes))
    font.setupCharacterMap(cmap)
    font.setupGlyf(shapes)
    font.setupHorizontalMetrics({n:(1000,getattr(g,'xMin',0)) for n,g in shapes.items()})
    font.setupHorizontalHeader(ascent=880,descent=-120)
    font.setupNameTable(dict(familyName='Kangxi Proof Only',styleName='Regular'))
    font.setupOS2(sTypoAscender=880,sTypoDescender=-120,usWinAscent=880,usWinDescent=120)
    font.setupPost()
    font.save(output)


def main(out):
    targets = ''.join(Path('targets.txt').read_text().split())
    assert len(targets)==len(set(targets))==500
    rows = json.loads((out/'scan.json').read_text())['rows']
    labels = {}
    for line in (out/'labels.txt').read_text().splitlines():
        prefix,*codes = line.split()
        for i,code in enumerate(codes,1):
            labels[f'{prefix}-{i:02}'] = code
    assert set(labels)=={r['id'] for r in rows}
    rejects = dict(注框='注文',圈框='圈号',标题='标题',残框='残框',古文='附列古文')
    paths = {}
    hits = set()
    directory = out/'glyphs'
    directory.mkdir(exist_ok=True)
    for row in rows:
        key = row['id']
        label = labels[key]
        assert len(label)==1 or label in rejects
        row.update(reason=rejects.get(label,'字头'),char='unknown',confidence='低',
                   variant='待核',pua='',hit=False)
        if label in rejects:
            if label=='古文':
                row['variant']='古文'
            continue
        if label!='?':
            row.update(char=label,confidence='中',hit=label in targets)
            if label in targets:
                hits.add(label)
        if label in ('?', '亂','乾'):
            row['variant']='疑似异体或旧字形'
        code = 0xe000+len(paths)
        assert code<=0xf8ff
        row['pua']=f'U+{code:04X}'
        w,h = row['box'][2:]
        result = trace_glyphs_from_image_detailed(
            items=[dict(box=[0,0,w,h],chars=chr(code))],
            image_path=str(out/'crops'/f'{key}.png'))
        record, = result['records']
        assert record.svg_paths and record.svg_viewbox == [0,0,1000,1000]
        paths[code] = record.svg_paths
        d = ' '.join(record.svg_paths)
        (directory/f'{key}.svg').write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><path d="{d}"/></svg>\n')
        (directory/f'{key}.json').write_text(json.dumps(row,ensure_ascii=False,indent=2))
    with (out/'review.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(Counter((r['rule'],r['reason']) for r in rows),len(paths),hits)
    compile_font(paths,out/'proof.ttf')
    audit = subprocess.run([sys.executable,'-m','hanfont','inspect','--audit','--strict',
                            str(out/'proof.ttf')],capture_output=True)
    (out/'audit.txt').write_bytes(audit.stdout+audit.stderr+f'\nexit={audit.returncode}\n'.encode())
    sys.exit(audit.returncode)


if __name__=='__main__':
    main(Path(sys.argv[1]))
