/* Round Slider Lab migrated from the backup app.
 * Curve control points and division-mask equations are retained from the source.
 * SVG geometry and runtime presentation remain provisional; no vehicle I/O.
 */
(function(){
"use strict";
const byId=id=>document.getElementById(id);
const curves={
 p:[[0,0,0,0,.2150000334,50],[.2199999988,50,.2150000334,50,.200000003,50],[.4250000119,100,.200000003,50,.1800000221,50],[.59799999,150,.1800000221,50,.1499999911,50],[.7490000129,200,.1499999911,50,.0649999901,25],[.8130000234,225,.0649999901,25,.05999998,25],[.8730000257,250,.05999998,25,.1019298658,50],[.9739999771,300,.1019298658,50,.028070163,20],[1,320,.028070163,20,0,0]],
 o:[[0,0,0,0,.4175438583,100],[.4175438583,100,.3953216672,100,.1976608038,50],[.59298247099,150,.1637280732,50,.1637280881,50],[.7450000048,200,.1520175487,50,.0649999753,25],[.8100000024,225,.0625876859,25,.0625876859,25],[.8701754212,250,.0539999977,25,.1079999954,50],[.9720000029,300,.1018245965,50,.0280000083,20],[1,320,.0280000083,20,0,0]]
};
const state={temp:22,sizeX:0,opacity:1,reflection:.4,segments:48,divisionScale:.5,divisionOpacity:1,edit:false};
const bezier=(a,b,c,d,t)=>{const m=1-t;return m*m*m*a+3*m*m*t*b+3*m*t*t*c+t*t*t*d};
function evaluate(points,x){
 if(x<=points[0][1])return points[0][0];
 for(let i=0;i<points.length-1;i++){
  const a=points[i],b=points[i+1];if(x>b[1])continue;
  let lo=0,hi=1,t=.5;
  for(let n=0;n<36;n++){t=(lo+hi)/2;const q=bezier(a[1],a[1]+a[5],b[1]-b[3],b[1],t);if(q<x)lo=t;else hi=t;}
  return bezier(a[0],a[0]+a[4],b[0]-b[2],b[0],t);
 }
 return 1;
}
function buildTicks(count,scale){
 const host=byId("roundlabTicks"),nodes=[],widthFactor=.007+(.002-.007)*scale,hardness=800/count;
 for(let i=0;i<count;i++){
  const a=i/count*Math.PI*2-Math.PI/2,edge=Math.min(1,Math.max(0,(1/count-widthFactor*count)*hardness)),len=5+3*edge;
  const line=document.createElementNS("http://www.w3.org/2000/svg","line");
  line.setAttribute("x1",160+Math.cos(a)*103);line.setAttribute("y1",160+Math.sin(a)*103);
  line.setAttribute("x2",160+Math.cos(a)*(103+len));line.setAttribute("y2",160+Math.sin(a)*(103+len));
  line.setAttribute("class","roundlab-tick");line.setAttribute("opacity",String(.35+.65*edge));nodes.push(line);
 }
 host.replaceChildren(...nodes);
}
function drawDivisionPlot(){
 const host=byId("roundlabDivisionBars"),nodes=[],num=state.segments,scale=state.divisionScale,op=state.divisionOpacity;
 const hard=800/num,w=(.007+(.002-.007)*scale)*num;
 for(let i=0;i<160;i++){
  const u=(i+.5)/160,fract=(u*num)%1,sep=Math.max(0,Math.min(1,(fract-w)*hard))*Math.max(0,Math.min(1,((1-fract)-w)*hard)),alpha=op-sep;
  const r=document.createElementNS("http://www.w3.org/2000/svg","rect");
  r.setAttribute("x",i*2);r.setAttribute("y",27-Math.max(0,alpha)*24);r.setAttribute("width",1.65);
  r.setAttribute("height",Math.max(0,alpha)*24);r.setAttribute("fill","#aeb0b0");r.setAttribute("opacity",String(Math.max(0,Math.min(1,alpha))));nodes.push(r);
 }
 host.replaceChildren(...nodes);
 byId("roundlabWidth").textContent=(.007+(.002-.007)*scale).toFixed(4);
 byId("roundlabHardness").textContent=hard.toFixed(3);byId("roundlabMaskWidth").textContent=w.toFixed(3);
}
function update(){
 const p=evaluate(curves.p,state.sizeX),o=evaluate(curves.o,state.sizeX),circ=2*Math.PI*112,tp=(state.temp-16)/12;
 const progress=byId("roundlabProgress"),glow=byId("roundlabGlow");
 progress.setAttribute("stroke-dasharray",(circ*tp*p)+" "+circ);progress.setAttribute("transform","rotate(-90 160 160)");
 progress.setAttribute("opacity",String(state.opacity));progress.setAttribute("stroke-width",String(5+4*p));
 byId("roundlabOutline").setAttribute("r",String(96+30*o));byId("roundlabOutline").setAttribute("stroke-width",String(.7+o*.5));byId("roundlabOutline").setAttribute("opacity",String(state.opacity));
 glow.setAttribute("opacity",String(state.edit?state.opacity*.8:0));glow.setAttribute("stroke-width",String(10+8*p));
 byId("roundlabReflection").setAttribute("opacity",String(state.reflection*state.opacity));
 byId("roundlabReflectionFrame").setAttribute("opacity",String(state.reflection*state.opacity*.7));
 byId("roundlabReflectionMid").setAttribute("opacity",String(state.reflection*state.opacity));
 byId("roundlabProgressBg").setAttribute("opacity",String(.3*state.opacity));
 byId("roundlabValue").textContent=state.temp.toFixed(1).replace(/\.0$/,"")+"°";
 byId("roundlabTempLabel").textContent=state.temp.toFixed(1)+" °C";
 byId("roundlabSizeText").textContent="SIZE X "+state.sizeX+" / 320";
 byId("roundlabCurveValue").textContent=p.toFixed(3)+" / "+o.toFixed(3);
 byId("roundlabProgressScale").textContent=p.toFixed(6);byId("roundlabOutlineScale").textContent=o.toFixed(6);
 byId("roundlabOpacityValue").textContent=state.opacity.toFixed(2);
 byId("roundlabReflectionValue").textContent=state.reflection.toFixed(2);
 byId("roundlabReflectionOutput").textContent=(state.reflection*state.opacity).toFixed(3);
 byId("roundlabSegmentsValue").textContent=String(state.segments);
 byId("roundlabDivisionScaleValue").textContent=state.divisionScale.toFixed(2);
 byId("roundlabDivisionOpacityValue").textContent=state.divisionOpacity.toFixed(2);
 drawDivisionPlot();buildTicks(state.segments,state.divisionScale);
}
const controls={roundlabTemp:"temp",roundlabSizeX:"sizeX",roundlabOpacity:"opacity",roundlabReflectionOpacity:"reflection",roundlabSegments:"segments",roundlabDivisionScale:"divisionScale",roundlabDivisionOpacity:"divisionOpacity"};
Object.entries(controls).forEach(([id,key])=>{const el=byId(id);if(!el)return;el.addEventListener("input",()=>{state[key]=Number(el.value);update();});});
const edit=byId("roundlabEditMode");if(edit)edit.addEventListener("change",()=>{state.edit=edit.checked;update();});
update();
window.MGU22RoundSliderLab={getState:()=>({...state}),evaluateCurves:x=>({progress:evaluate(curves.p,x),outline:evaluate(curves.o,x)})};
})();