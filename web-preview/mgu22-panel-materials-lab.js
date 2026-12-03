(() => {
  "use strict";
  const ROOT = "assets/id8-panel-materials";
  const $ = (id) => document.getElementById(id);
  const canvases = { basic: $("panel-basic"), selection: $("selectionbar"), functionbar: $("functionbar") };
  const programs = {}, resources = {};
  let palette;
  const say = (s) => { $("status").textContent = s; };

  async function textFile(path) {
    const r = await fetch(path);
    if (!r.ok) throw new Error(r.status + " " + path);
    return r.text();
  }
  async function jsonFile(path) {
    const r = await fetch(path);
    if (!r.ok) throw new Error(r.status + " " + path);
    return r.json();
  }
  async function imageFile(path) {
    return new Promise((resolve, reject) => {
      const im = new Image();
      im.onload = () => resolve(im);
      im.onerror = () => reject(new Error("Image load failed: " + path));
      im.src = path;
    });
  }
  async function bytesFile(path) {
    const r = await fetch(path);
    if (!r.ok) throw new Error(r.status + " " + path);
    return r.arrayBuffer();
  }
  function shader(gl, type, source, label) {
    const s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(s);
      gl.deleteShader(s);
      throw new Error(label + ": " + log);
    }
    return s;
  }
  function program(gl, vertex, fragment, label) {
    const vs = shader(gl, gl.VERTEX_SHADER, vertex, label + " vertex");
    const fs = shader(gl, gl.FRAGMENT_SHADER, fragment, label + " fragment");
    const p = gl.createProgram();
    gl.attachShader(p, vs); gl.attachShader(p, fs); gl.linkProgram(p);
    gl.deleteShader(vs); gl.deleteShader(fs);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(label + " link: " + gl.getProgramInfoLog(p));
    return p;
  }
  function texture(gl, image, repeat) {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE);
    return t;
  }
  function rawTexture(gl, data, w, h) {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, w, h, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, new Uint8Array(data));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
    return t;
  }
  function meshBuffers(gl, p, geometry, meshHint) {
    const mesh = geometry.attributes.find(a => a.mesh.includes(meshHint)).mesh;
    const entries = geometry.attributes.filter(a => a.mesh === mesh);
    const attrs = {};
    let indices = [];
    entries.forEach(a => {
      if (a.name === "indexArray") { indices = a.data; return; }
      const match = a.type.match(/Vector([234])fArray/);
      if (!match) return;
      const size = Number(match[1]);
      const loc = gl.getAttribLocation(p, a.name);
      if (loc < 0) return;
      const b = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(a.data.flat()), gl.STATIC_DRAW);
      attrs[a.name] = { b, loc, size };
    });
    const indexBuffer = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, indexBuffer);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(indices), gl.STATIC_DRAW);
    return { attrs, indexBuffer, indexCount: indices.length };
  }
  function bindBuffers(gl, data) {
    Object.values(data.attrs).forEach(a => {
      gl.bindBuffer(gl.ARRAY_BUFFER, a.b);
      gl.enableVertexAttribArray(a.loc);
      gl.vertexAttribPointer(a.loc, a.size, gl.FLOAT, false, 0, 0);
    });
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, data.indexBuffer);
  }
  function mat(width, height) {
    const sx = 1.6 / width, sy = 1.2 / height;
    return new Float32Array([sx,0,0,0, 0,sy,0,0, 0,0,1,0, -0.8,-0.6,0,1]);
  }
  function set(gl, p, name, fn, ...args) {
    const loc = gl.getUniformLocation(p, name);
    if (loc !== null) fn.call(gl, loc, ...args);
  }
  function rgba(hex) {
    const s = hex.slice(1);
    return [parseInt(s.slice(0,2),16)/255, parseInt(s.slice(2,4),16)/255, parseInt(s.slice(4,6),16)/255, parseInt(s.slice(6,8),16)/255];
  }
  function colors() {
    const m = palette.modes[$("color-mode").value] || palette.modes.Adaptive;
    return { a: rgba(m.Content_Panel_P1), b: rgba(m.Content_Panel_P2), c: rgba(m.Content_Panel_P3) };
  }
  function sampler(gl, p, name, tex, unit) {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    set(gl, p, name, gl.uniform1i, unit);
  }
  function draw(kind) {
    const gl = resources[kind].gl, p = programs[kind], canvas = canvases[kind], c = colors();
    const x = kind === "basic" ? +$("panel-x").value : kind === "selection" ? +$("selection-x").value : 605;
    const z = kind === "basic" ? +$("panel-z").value : kind === "selection" ? +$("selection-z").value : 60;
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.clearColor(8/255,13/255,19/255,1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(p); bindBuffers(gl, resources[kind].buffers);
    if (kind === "basic") {
      sampler(gl,p,"tex0",resources.basic.mask,0); sampler(gl,p,"texNoise",resources.basic.noise,1);
      set(gl,p,"u_MVPMatrix",gl.uniformMatrix4fv,false,mat(x,z));
      set(gl,p,"u_SizeX",gl.uniform1f,x); set(gl,p,"u_SizeZ",gl.uniform1f,z);
      set(gl,p,"u_Opacity",gl.uniform1f,1); set(gl,p,"u_ContainerActive",gl.uniform1f,1);
      set(gl,p,"u_NavigationsTransparency",gl.uniform1f,0);
      set(gl,p,"u_ColorA",gl.uniform4fv,c.a); set(gl,p,"u_ColorB",gl.uniform4fv,c.b); set(gl,p,"u_ColorC",gl.uniform4fv,c.c);
    } else if (kind === "selection") {
      sampler(gl,p,"tex0",resources.selection.mask,0); sampler(gl,p,"texNoise",resources.selection.noise,1);
      set(gl,p,"u_MVPMatrix",gl.uniformMatrix4fv,false,mat(x,z));
      set(gl,p,"u_SizeX",gl.uniform1f,x); set(gl,p,"u_SizeZ",gl.uniform1f,z);
      set(gl,p,"noiseSize",gl.uniform1f,64); set(gl,p,"u_Opacity",gl.uniform1f,1);
      set(gl,p,"u_NavigationTransparency",gl.uniform1f,0); set(gl,p,"correctionSteps",gl.uniform1f,2.118067);
      set(gl,p,"gamma",gl.uniform1f,2.2);
      set(gl,p,"u_ColorA",gl.uniform4fv,c.a); set(gl,p,"u_ColorB",gl.uniform4fv,c.b); set(gl,p,"u_ColorC",gl.uniform4fv,c.c);
    } else {
      sampler(gl,p,"tex0",resources.functionbar.mask0,0); sampler(gl,p,"tex1",resources.functionbar.mask1,1);
      set(gl,p,"u_MVPMatrix",gl.uniformMatrix4fv,false,mat(x,z));
      set(gl,p,"u_sizeX1",gl.uniform1f,x); set(gl,p,"u_sizeX2",gl.uniform1f,0); set(gl,p,"u_sizeZ",gl.uniform1f,z);
      set(gl,p,"u_ContainerActive",gl.uniform1f,1); set(gl,p,"u_opaSecPanel",gl.uniform1f,1);
      set(gl,p,"u_opacity",gl.uniform1f,1); set(gl,p,"u_NavigationsTransparency",gl.uniform1f,0);
      set(gl,p,"u_ColorA",gl.uniform4fv,c.a); set(gl,p,"u_ColorB",gl.uniform4fv,c.b); set(gl,p,"u_ColorC",gl.uniform4fv,c.c);
    }
    gl.drawElements(gl.TRIANGLES,resources[kind].buffers.indexCount,gl.UNSIGNED_SHORT,0);
  }
  function swatches() {
    const c = colors();
    [["panel-swatches",[c.a,c.b,c.c]],["selection-swatches",[c.a,c.b,c.c]],["function-swatches",[c.a,c.b,c.c]]].forEach(([id,values]) => {
      $(id).replaceChildren(...values.map(v => {
        const d=document.createElement("div"); d.className="swatch";
        d.style.background="rgba("+Math.round(v[0]*255)+","+Math.round(v[1]*255)+","+Math.round(v[2]*255)+","+v[3]+")";
        return d;
      }));
    });
  }
  function drawAll() {
    Object.keys(canvases).forEach(draw);
    [["panel-x-value","panel-x"],["panel-z-value","panel-z"],["selection-x-value","selection-x"],["selection-z-value","selection-z"]]
      .forEach(([out,input]) => { $(out).textContent=$(input).value; });
    swatches();
  }
  async function init(kind, vertName, fragName, maskName, noise, meshHint) {
    const canvas=canvases[kind], gl=canvas.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:false});
    if(!gl) throw new Error(kind+": WebGL unavailable");
    const dir=kind==="basic"?"id8_panel_basic":kind==="selection"?"id8_panel_selectionbar":"id8_panel_functionbar";
    const base=ROOT+"/"+dir;
    const loaded=await Promise.all([textFile(base+"/shaders/"+vertName),textFile(base+"/shaders/"+fragName),imageFile(base+"/bitmaps/"+maskName),jsonFile(base+"/geometry.json")]);
    const p=program(gl,loaded[0],loaded[1],kind);
    let noiseTexture;
    if(noise.raw) noiseTexture=rawTexture(gl,await bytesFile(base+"/bitmaps/"+noise.path),noise.width,noise.height);
    else noiseTexture=texture(gl,await imageFile(base+"/bitmaps/"+noise.path),true);
    const mask=texture(gl,loaded[2],kind!=="functionbar");
    programs[kind]=p;
    resources[kind]={gl,mask,noise:noiseTexture,buffers:meshBuffers(gl,p,loaded[3],meshHint),mask0:mask,mask1:mask};
  }
  async function start() {
    try {
      say("Loading original OEM PTC palette, panel masks and GLSL…");
      const r=await fetch(ROOT+"/palette.json"); if(!r.ok) throw new Error("Palette "+r.status);
      palette=await r.json();
      await Promise.all([
        init("basic","fx_panel.vert","fx_panel.frag","tex_panel_bitmap.png",{raw:true,path:"tex_panelNoise_bitmap.raw",width:32,height:32},"panelShape"),
        init("selection","fx_tile.vert","fx_tile.frag","tex_tile_bitmap.png",{raw:false,path:"tex_noise_tile_bitmap.png"},"selectionbarShape"),
        init("functionbar","fx_panels.vert","fx_panels.frag","tex_panel_bitmap.png",{raw:false,path:"tex_panel_bitmap.png"},"panelsShape")
      ]);
      ["panel-x","panel-z","selection-x","selection-z","color-mode"].forEach(id=>{
        $(id).addEventListener("input",drawAll); $(id).addEventListener("change",drawAll);
      });
      drawAll();
      say("Ready · decoded RGB masks and original OEM vertex/fragment shader sources are loaded. PanelBasic/SelectionBar dimensions remain preview inputs; Functionbar uses PBW defaults. Runtime ConstRegistry constants, auxiliary mesh branches and SelectionBar fader outputs are not yet wired.");
    } catch(e) { console.error(e); say("Material lab error: "+e.message); }
  }
  start();
})();