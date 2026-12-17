from pathlib import Path
import base64, sys, subprocess, tempfile, shutil
from PIL import Image
root=Path(__file__).resolve().parents[1];out=root/'out';vendor=root.parents[1]/'vendor'
lib=base64.b64encode((vendor/'three.module.min.js').read_bytes()).decode()
models='['+(out/'old.json').read_text()+','+(out/'joint.json').read_text()+']'
page=(root/'src/view.html').read_text().replace('@@LIB@@',lib).replace('@@LICENSE@@',(vendor/'THREE-LICENSE.txt').read_text()).replace('@@DATA@@',models)
(root/'双泵联装.html').write_text(page)
if '--check' in sys.argv:
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        checks='''function verify(b){if(!b)throw Error('failed UI assertion')}
        for(let i of [0,1,2,3]){$('b'+i).click();verify(mode===i&&set.children.length>40);$('lines').click();$('show').click();$('top').click();$('reset').click()}
        verify(cases[0].hits.length===11&&cases[1].hits.length===0);'''
        for index,shot in [(1,'双泵候选'),(0,'原位干涉'),(3,'整机')]:
            file=temp/'page.html';file.write_text(page.replace('</script>',(checks if index==1 else '')+f"show({index});document.body.dataset.ok='yes';</script>"))
            p=subprocess.run(['chromium','--headless','--disable-background-networking','--user-data-dir='+tmp+'/chrome','--no-first-run','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars','--window-size=1400,900','--virtual-time-budget=1500','--dump-dom','--screenshot='+tmp+'/shot.png',file.as_uri()],capture_output=True,timeout=46)
            assert b'<body data-ok="yes">' in p.stdout, p.stderr[-550:]
            shutil.copyfile(temp/'shot.png',out/(shot+'.png'));print(shot,'OK')
            im=Image.open(out/(shot+'.png'));im.thumbnail((850,580));im.save(root.parents[1]/'.local/two'/('06-'+str(index)+'.png'))
