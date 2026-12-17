"""Build the Two digital review pack, not fabrication files. See README.md for provenance."""
from collections import Counter
from pathlib import Path
import base64, csv, json, re, subprocess
import machine, interfaces
import FreeCAD as App
import Part, MeshPart
from parts import Item, interference

root=Path(__file__).resolve().parents[1]
out=root/'out'
out.mkdir(exist_ok=True)
manual=root/'refs/Assembly-1.1.2.pdf'
stages=[(36,'框架'),(40,'电控板'),(54,'泵与热块'),(70,'前板与锅炉'),(88,'后盖电气'),(98,'外壳与接水盘')]

def check(condition,desc):
    if not condition: raise RuntimeError(desc)


def catalogue(codes):
    with (root/'src/parts.psv').open() as f:
        rows=list(csv.reader(f,delimiter='|'))
    head,rows=rows[0],rows[1:]
    check(len({r[0] for r in rows})==158 and len(rows)==158,'条目缺失或重号')
    pages=subprocess.check_output(['pdftotext','-layout',manual,'-']).decode().split('\f')
    for n in range(12,20):
        counts=Counter(map(int,re.findall(r'\b(\d+)x\s+',pages[n-1])))
        check(counts==Counter(int(r[2]) for r in rows if r[0][:2]==str(n)),f'p{n} 数量分布不符')
    def level(code):
        return '长度及截面外廓标称，槽形简化' if 1201<=code<=1206 else ('简化占位/局部' if code in codes else '仅清单')
    with (out/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(head+['来源页','三维状态','分册'])
        for r in rows:
            check(len(r)==6,r)
            w.writerow([*r,r[0][:2],level(int(r[0])),'附件' if r[0].startswith('19') else '套件'])
    with (out/'2020.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['构件','名义长度 mm','根数','净长 mm','装配手册','非加工图'])
        total=0
        for code,_,qty,name,spec,note in rows[:6]:
            L=int(spec.split('×')[-1].split()[0]);total+=L*int(qty)
            w.writerow([name,L,qty,L*int(qty),note,'须复核槽形、端孔、攻丝及公差'])
        check(total==2630,'净长不一致')
    return rows


def build():
    items,data=machine.make(); codes={b.code for b in items}; rows=catalogue(codes)
    check(codes.issubset({int(r[0]) for r in rows}),'几何缺少 BOM 对应')
    n=len(items)
    for b in items:
        check(b.shape.isValid() and len(b.shape.Solids)==1 and b.shape.Volume>0,b.name)
    hits=interference([Item(f'{b.name}·{i}',b.shape,'') for i,b in enumerate(items)])
    check(not hits,hits)
    audit=interfaces.validate(items,out)
    report=[f'清单 p12–19：{len(rows)} 条；逐页条数和数量频次与 PDF 一致（非逐件配对证明）。',
            f'已关联 {len(codes)} 个清单编号，含附件、子件和局部占位。12 根型材净长 {data["net"]} mm，未计锯缝。',
            f'静态装配 {n} 个有效实体，{n*(n-1)//2} 对经包围盒排除或 OCCT 求交，未见 > 0.0001 mm³ 的体积重叠。',
            f'接触图：共 {len(audit["links"])} 对面积 ≥ {interfaces.AREA} mm² 的接触，排除 {audit["marginal"]} 对点、线或微小接触。',
            *[f'第 {s["n"]} 章：{s["count"]} 实体，{s["faces"]} 对面接触，机架外游离组 0。' for s in audit['stages']],
            f'{audit["expected"]} 类指定界面满足最低接触对数；排除管线和外侧盖板后，指定主要总成仍连通底脚。',
            '仅标称静态几何；接触不代表可靠固定。未评估力、变形、螺纹、公差、装配路径、弯管半径、线束、热态和电气/承压安全。']
    doc=App.newDocument('Two'); doc.Label='diyPresso Two · 02 安装面复核（非加工图）'
    groups=[]
    for j,(_,label) in enumerate(stages):
        group=doc.addObject('App::DocumentObjectGroup',f'Stage{j+1}'); group.Label=f'{j+1} · {label}'; groups.append(group)
    preview=[]
    for i,b in enumerate(items):
        idx=next(k for k,(end,_) in enumerate(stages) if b.page<=end)
        obj=doc.addObject('Part::Feature',f'Piece{i+1:03}')
        obj.Label=f'{b.code} · {b.name} / {i+1:02}'
        obj.Shape=b.shape;groups[idx].addObject(obj)
        obj.addProperty('App::PropertyInteger','ManualPage','Reference'); obj.ManualPage=b.page
        obj.addProperty('App::PropertyString','Scope','Reference'); obj.Scope='外形与长度标称，槽形及端孔未核' if 1201<=b.code<=1206 else '示意占位，不可用于加工'
        obj.addProperty('App::PropertyString','ContactIDs','Reference');obj.ContactIDs=', '.join(f'{(a if b2==i else b2)+1:03}' for a,b2,_ in audit['links'] if i in (a,b2))
        pts,faces=MeshPart.meshFromShape(Shape=b.shape,LinearDeflection=.09,AngularDeflection=.19,Relative=False).Topology
        preview.append(dict(title=b.name,code=str(b.code),page=b.page,stage=idx+1,mat=b.mat,offset=b.offset,cover=b.cover,
            v=[round(float(v),4) for p in pts for v in p],f=[v for f in faces for v in f]))
    doc.recompute(); target=out/'Two.FCStd'; tmp=out/'_Two.FCStd'
    doc.saveAs(str(tmp));App.closeDocument(doc.Name);tmp.replace(target)
    reopened=App.openDocument(str(target));check(len([o for o in reopened.Objects if o.TypeId=='Part::Feature'])==n,'FreeCAD 回读失败');App.closeDocument(reopened.Name)
    for name,subset in [('Two',items),('Frame',[b for b in items if b.code<=1208])]:
        compound=Part.makeCompound([b.shape for b in subset]); dest=str(out/(name+'.step')); compound.exportStep(dest)
        back=Part.read(dest);delta=abs(compound.Volume-back.Volume)
        check(back.isValid() and len(back.Solids)==len(subset) and delta<.2,(name,len(back.Solids),delta))
        report.append(f'{name}.step 回读：{len(back.Solids)} 个有效实体，体积差 {delta:.6f} mm³。')
    trace=list(csv.reader((out/'trace.csv').open()))[1:];check(len(trace)==12,'请运行 bench.sh')
    report+=['Two.FCStd 已回读。离线状态机回归：12 个检查点通过，未运行整机固件或控制真实硬件。']
    (out/'checks.txt').write_text('\n'.join(report)+'\n');print(*report,sep='\n')
    (out/'review.json').write_text(json.dumps(dict(rows=rows,items=preview,trace=trace,audit=audit),ensure_ascii=False,separators=(',',':')))


def html():
    vendor=root.parent/'vendor'
    template=(root/'src/review.html').read_text()
    lib=base64.b64encode((vendor/'three.module.min.js').read_bytes()).decode()
    page=template.replace('@@LIB@@',lib).replace('@@DATA@@',(out/'review.json').read_text()).replace('@@LICENSE@@',(vendor/'THREE-LICENSE.txt').read_text())
    (root/'预览.html').write_text(page)

if __name__=='__main__':
    import sys
    if '--html-only' not in sys.argv: build()
    if (root/'src/review.html').exists(): html()
