// Mide el recuadro real de cada logo de concesión (sin fondos) y los colores de relleno
const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage(); const out={};
 for(const f of process.argv.slice(2)){
  let svg=fs.readFileSync(f,'utf8');
  await p.setContent('<body style="margin:0">'+svg+'</body>');
  const r=await p.evaluate(()=>{ const s=document.querySelector('svg'); const vb=s.viewBox.baseVal;
    // quitar grupos ocultos y rectángulos de fondo (anchos casi como el lienzo)
    s.querySelectorAll('g').forEach(g=>{ if(/fondo/i.test(g.id)||getComputedStyle(g).display==='none') g.remove(); });
    s.querySelectorAll('rect').forEach(r=>{ if(r.width.baseVal.value>=0.8*vb.width) r.remove(); });
    const fills=new Set(); s.querySelectorAll('path,rect,polygon,circle,ellipse,polyline').forEach(e=>fills.add(getComputedStyle(e).fill));
    const bb=s.getBBox(); return {vb:[vb.x,vb.y,vb.width,vb.height], bbox:[bb.x,bb.y,bb.width,bb.height], fills:[...fills], n:s.querySelectorAll('path,rect,polygon').length}; });
  out[path.basename(f)]=r; }
 fs.writeFileSync('conc_bbox.json', JSON.stringify(out,null,1)); await b.close(); })();
