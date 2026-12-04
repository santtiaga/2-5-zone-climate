(() => {
  "use strict";
  // SelectionBar base-material pass: exact decoded fx_tile shader, selectionbar
  // main mesh, tile RGB mask, noise bitmap and ColorRegistry palette inputs.
  // Active/focus button transitions remain a separate PBW state branch.
  const ROOT="assets/id8-panel-materials/id8_panel_selectionbar";
  const $=(s)=>document.querySelector(s);
  let state=null,host=null,resizeObserver=null,mutationObserver=null;
  async function getText(path){const r=await fetch(path);if(!r.ok)throw new Error(r.status+" "+path);return r.text();}
  async function getJSON(path){return JSON.parse(await getText(path));}
  async function getImage(path){return new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error("Image load failed: "+path));i.src=path;});}
  function compile(gl,type,source,label){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){const e=gl.getShaderInfoLog(s);gl.deleteShader(s);throw new Error(label+": "+e);}return s;}
  function link(gl,v,f){const vs=compile(gl,gl.VERTEX_SHADER,v,"SelectionBar vertex"),fs=compile(gl,gl.FRAGMENT_SHADER,f,"SelectionBar fragment"),p=gl.createProgram();gl.attachShader(p,vs);gl.attachShader(p,fs);gl.linkProgram(p);gl.deleteShader(vs);gl.deleteShader(fs);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error("SelectionBar link: "+gl.getProgramInfoLog(p));return p;}
  function imageTexture(gl,image,repeat){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);return t;}
  function mesh(gl,p,g){const name=g.attributes.find(a=>a.mesh.includes("selectionbarShape.ctm")).mesh,attrs={};let indices=[];for(const a of g.attributes.filter(x=>x.mesh===name)){if(a.name==="indexArray"){indices=a.data;continue;}const m=a.type.match(/Vector([234])fArray/);if(!m)continue;const loc=gl.getAttribLocation(p,a.name);if(loc<0)continue;const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a.data.flat()),gl.STATIC_DRAW);attrs[a.name]={b,loc,size:+m[1]};}const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW);return{attrs,ib,count:indices.length};}
  function rgba(h){return[parseInt(h.slice(1,3),16)/255,parseInt(h.slice(3,5),16)/255,parseInt(h.slice(5,7),16)/255,parseInt(h.slice(7,9),16)/255];}
  function u(gl,p,n,fn,...v){const l=gl.getUniformLocation(p,n);if(l!==null)gl[fn](l,...v);}
  function matrix(w,h){return new Float32Array([1.6/w,0,0,0,0,1.2/h,0,0,0,0,1,0,-.8,-.6,0,1]);}
  async function init(){
    const [v,f,g,palette,mask,noise]=await Promise.all([
      getText(ROOT+"/shaders/fx_tile.vert"),getText(ROOT+"/shaders/fx_tile.frag"),
      getJSON(ROOT+"/geometry.json"),getJSON("assets/id8-panel-materials/palette.json"),
      getImage(ROOT+"/bitmaps/tex_tile_bitmap.png"),getImage(ROOT+"/bitmaps/tex_noise_tile_bitmap.png")
    ]);
    const canvas=document.createElement("canvas");canvas.className="mgu22-selectionbar-material";canvas.dataset.materialStatus="verified-base-pass-only";canvas.dataset.meshCoverage="1-of-7";canvas.setAttribute("aria-hidden","true");
    const gl=canvas.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:false});if(!gl)throw new Error("WebGL unavailable");
    const program=link(gl,v,f);
    state={canvas,gl,program,mesh:mesh(gl,program,g),mask:imageTexture(gl,mask,true),noise:imageTexture(gl,noise,true),palette};
  }
  function draw(){
    if(!state||!host||!host.isConnected)return;
    const r=host.getBoundingClientRect();if(r.width<2||r.height<2)return;
    const dpr=Math.min(window.devicePixelRatio||1,2),w=Math.max(1,Math.round(r.width*dpr)),h=Math.max(1,Math.round(r.height*dpr));
    if(state.canvas.width!==w||state.canvas.height!==h){state.canvas.width=w;state.canvas.height=h;}
    const gl=state.gl,p=state.program;gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.useProgram(p);
    for(const a of Object.values(state.mesh.attrs)){gl.bindBuffer(gl.ARRAY_BUFFER,a.b);gl.enableVertexAttribArray(a.loc);gl.vertexAttribPointer(a.loc,a.size,gl.FLOAT,false,0,0);}
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,state.mesh.ib);
    const c=state.palette.modes.Adaptive;
    u(gl,p,"u_MVPMatrix","uniformMatrix4fv",false,matrix(r.width,r.height));
    u(gl,p,"u_SizeX","uniform1f",r.width);u(gl,p,"u_SizeZ","uniform1f",r.height);
    u(gl,p,"u_Opacity","uniform1f",1);u(gl,p,"u_NavigationTransparency","uniform1f",0);
    // PBW graph confirms gamma=2.2. The current recovered evidence does not
    // resolve noiseSize or correctionSteps, so leave both explicitly unbound.
    u(gl,p,"gamma","uniform1f",2.2);
    state.canvas.dataset.unboundUniforms="noiseSize,correctionSteps";
    u(gl,p,"u_ColorA","uniform4fv",rgba(c.Content_Panel_P1));u(gl,p,"u_ColorB","uniform4fv",rgba(c.Content_Panel_P2));u(gl,p,"u_ColorC","uniform4fv",rgba(c.Content_Panel_P3));
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,state.mask);u(gl,p,"tex0","uniform1i",0);
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,state.noise);u(gl,p,"texNoise","uniform1i",1);
    gl.drawElements(gl.TRIANGLES,state.mesh.count,gl.UNSIGNED_SHORT,0);
  }
  function attach(){
    const next=$(".appnav.selectionbar");
    if(next===host){draw();return;}
    if(host&&resizeObserver)resizeObserver.unobserve(host);
    if(host&&state)state.canvas.remove();
    host=next;if(!host||!state)return;
    host.prepend(state.canvas);if(resizeObserver)resizeObserver.observe(host);draw();
  }
  async function start(){try{await init();document.documentElement.dataset.selectionBarRenderer="partial-base-pass-1-of-7";resizeObserver=new ResizeObserver(draw);mutationObserver=new MutationObserver(attach);mutationObserver.observe(document.body,{subtree:true,attributes:true,attributeFilter:["class","hidden"]});attach();window.addEventListener("resize",draw,{passive:true});}catch(e){console.error("[MGU22 SelectionBar]",e);document.documentElement.dataset.selectionBarRenderer="unavailable";}}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
