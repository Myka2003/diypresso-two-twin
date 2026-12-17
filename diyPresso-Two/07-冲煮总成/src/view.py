from pathlib import Path
import base64,subprocess,tempfile
r=Path(__file__).resolve().parents[1]; vendor=r.parents[1]/'vendor'
page=(r/'src/view.html').read_text().replace('@@LIB@@',base64.b64encode((vendor/'three.module.min.js').read_bytes()).decode()).replace('@@LICENSE@@',(vendor/'THREE-LICENSE.txt').read_text()).replace('@@DATA@@',(r/'out/scene.json').read_text())
(r/'接口复核.html').write_text(page)
with tempfile.TemporaryDirectory() as d:
    t=Path(d)/'test.html';t.write_text(page.replace('</script>',";for(let b of document.querySelectorAll('button')){b.click();if(!textContentOK())throw Error('empty')}function textContentOK(){return $('text').innerHTML.length>25}if(!objects.length)throw Error('empty model');show(0);document.body.dataset.ok='yes';</script>"))
    p=subprocess.run(['chromium','--headless','--user-data-dir='+d+'/profile','--no-first-run','--disable-background-networking','--use-angle=swiftshader','--enable-unsafe-swiftshader','--window-size=1250,810','--virtual-time-budget=1200','--dump-dom','--screenshot='+str(r/'out/孔位.png'),t.as_uri()],timeout=35,capture_output=True)
    assert b'<body data-ok="yes">' in p.stdout,p.stderr[-500:]
    print('07 overlay and three 3D views OK')
