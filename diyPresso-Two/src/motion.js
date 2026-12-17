// Display exactly the ordered waypoint segments exported by fitcheck.py. No explode offsets.
let pathIndex=1,progress=0,pathFrame=0,motionCase=null;
function stopPath(){cancelAnimationFrame(pathFrame);pathFrame=0;if($('playPath'))$('playPath').textContent='播放'}
function leavePath(){
 stopPath();document.querySelector('.slider').hidden=false;
 origin();yaw=.65;pitch=.39;zoom=1;hide=false;explode=0;stage=6;
 for(const node of nodes)node.position.set(0,0,0);
}
function runPath(){
 if(pathFrame){stopPath();return}
 if(progress>=1)progress=0;
 const begin=performance.now()-progress*4200;$('playPath').textContent='暂停';
 function advance(now){if(tab!==4)return;progress=Math.min(1,Math.max(0,(now-begin)/4200));drawPath();if(progress<1)pathFrame=requestAnimationFrame(advance);else stopPath()}
 pathFrame=requestAnimationFrame(advance);
}
function drawPath(){
 const r=motionCase,n=r.points.length-1,k=Math.min(n-1,Math.floor(progress*n));
 const u=progress*n-k,pos=new T.Vector3(...r.points[k]).lerp(new T.Vector3(...r.points[k+1]),u);
 for(const i of r.move)nodes[i].position.copy(pos);
 $('distance').textContent=pos.toArray().map(x=>Math.abs(x)<.01?'0':x.toFixed(1)).join(' / ')+' mm';
 $('pathProgress').value=String(Math.round(progress*1000));
 $('leg').textContent=progress===1?'结束':r.key==='tank'?(k===0?'① 从右侧进入':'② 竖直落座'):'平移 · '+Math.round(progress*100)+'%';
 render();
}
function selectPath(i,reset=true){
 stopPath();pathIndex=i;motionCase=inspection.routes[i];const r=motionCase;
 if(reset){progress=0;[yaw,pitch,zoom]=({tray:[.85,.34,.86],tank:[1.07,.34,1.02],left:[-1.02,.31,.98],right:[1.02,.31,.98],top:[.62,.65,.93],rear:[2.58,.27,.99],blocks:[-.57,.55,1.08]})[r.key];origin();if(r.key==='tray')target.y=-250;if(r.key==='tank')target.x=50}
 const moving=new Set(r.move),stationary=new Set(r.fixed);
 for(const [j,m] of nodes.entries()){
   const d=items[j],hot=moving.has(j);m.visible=hot||stationary.has(j);m.position.set(0,0,0);
   const ghost=hide&&!hot;const op=hot?(d.mat==='glass'?.68:1):ghost?.13:opacity(d);
   m.material.color.setHex(hot?0xf39246:palette[d.mat]);m.material.emissive.setHex(hot?0x472011:0);
   m.material.opacity=op;m.material.transparent=op<1;m.material.depthWrite=op===1;m.children[0].material.opacity=ghost?.11:hot?.8:.38;
 }
 $('index').textContent='TWO  /  PATH 0'+(i+1);$('title').textContent=r.title;$('note').textContent='橙色为移动件 · 模型实距';$('note').classList.remove('alert');
 $('cut').classList.toggle('on',hide);$('cut').textContent=hide?'显示定件':'透视定件';$('cut').disabled=false;$('explode').disabled=true;document.querySelector('.slider').hidden=true;
 panel.innerHTML=`<div class="count"><h2>装配路径</h2>${pdf(r.page,'手册 p'+r.page)}</div>
 <div class="preset">${inspection.routes.map((v,j)=>`<button data-path="${j}" class="${i===j?'on':''}">${v.title}</button>`).join('')}</div>
 <div class="card"><div class="count"><strong id="leg"></strong><button id="playPath">播放</button></div>
 <input id="pathProgress" aria-label="装配路径进度" style="width:100%;margin:15px 0;accent-color:#bd5922" type="range" min="0" max="1000" value="0">
 <div class="count"><small>相对位移 XYZ</small><b class="mono" id="distance"></b></div>
 <div class="count" style="margin-top:12px">${r.points.map((v,k)=>`<button data-stop="${k}">${k===0?'起点':k===r.points.length-1?'终点':'转折点'}</button>`).join('')}</div></div>
 <div class="contact"><strong>${r.metric}</strong><br>分段扫掠未见干涉 · ${r.move.length} 移动 / ${r.fixed.length} 固定</div><p>${r.note}</p>
 ${r.key==='tank'?`<p class="muted">${r.negative} 本版称台和箱体后移 8 mm，非原厂孔位。</p>`:''}
 <small>仅验证所列平移。橙色件按指定路径运动，不代表能自行承重。拖动视图观察不同角度。</small><p><a href="out/paths.csv" download>路径表 ↓</a>　<a href="out/fasteners.csv" download>螺钉与工具复核 ↓</a></p>
 <small>${inspection.bolts.length} 颗直轴螺钉 · Ø5×45 mm 量规。未验证手柄、扭矩和螺纹强度。</small>`;
 panel.querySelectorAll('[data-path]').forEach(b=>b.onclick=()=>selectPath(+b.dataset.path));
 panel.querySelectorAll('[data-stop]').forEach(b=>b.onclick=()=>{stopPath();progress=+b.dataset.stop/(r.points.length-1);drawPath()});
 $('pathProgress').oninput=e=>{stopPath();progress=e.target.valueAsNumber/1000;drawPath()};$('playPath').onclick=runPath;drawPath();
}
