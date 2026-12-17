"""Headless interaction check. Only temporary copies include test code."""
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from subprocess import run
from PIL import Image
root=Path(__file__).resolve().parents[1]
page=(root/'预览.html').read_text()
checks="""
function verify(b,msg){if(!b)throw Error(msg)}
verify(renderer&&nodes.length===items.length,'webgl');
for(let i=0;i<6;i++){
 panel.querySelectorAll('.stage')[i].click();verify(nodes.filter(x=>x.visible).length===audit.stages[i].count,'chapter '+i);
}
$('explode').click();$('c1').click();$('query').value='EX5';$('query').oninput();$('list').firstChild.click();verify(explode===0&&selected==='1507','BOM moved part');$('seeJoint').click();verify(tab===3,'joint');
for(let i=0;i<8;i++){panel.querySelectorAll('[data-pre]')[i].click();verify(cluster.size>=2,'preset');panel.querySelector('[data-mate]').click();verify(cluster.size===2,'pair');}
$('return').click();$('c2').click();$('trace').children[8].click();verify(!explode&&focus.includes('1508')&&nodes.every(m=>m.position.length()===0),'trace');$('trace').children[9].click();verify(focus.length===0,'empty');$('c0').click();$('home').click();
"""
with TemporaryDirectory() as tmp:
    work=Path(tmp)
    shots={'Two':checks,'Inside':"panel.querySelectorAll('.stage')[2].click();yaw=-.6;pitch=.38;zoom=1.07;render();",'Mount':"$('c3').click();panel.querySelectorAll('[data-pre]')[2].click();"}
    for name,test in shots.items():
        file=work/'test.html';file.write_text(page.replace('</script>',test+";document.body.dataset.ok='yes';</script>"))
        p=run(['chromium','--headless','--disable-background-networking','--user-data-dir='+str(work/'profile'),'--no-first-run','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars','--window-size=1400,900','--virtual-time-budget=1000','--dump-dom','--screenshot='+str(work/'test.png'),file.as_uri()],capture_output=True,timeout=42)
        if b'<body data-ok="yes">' not in p.stdout:raise RuntimeError((name,p.stderr[-1000:]))
        dest=root/'out'/(name+'.png');copyfile(work/'test.png',dest);print(dest)
        im=Image.open(dest);im.thumbnail((860,554));im.save(root.parent/'.local'/('check-'+name+'.png'))
