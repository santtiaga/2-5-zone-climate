(() => {
  "use strict";

  // Source-backed PanelBasic material pass. The mask, noise, shader and
  // panelShape vertex/index arrays are decoded OEM inputs. Runtime panel
  // dimensions are taken from the rendered applet content box; this does
  // not claim that browser CSS pixels are the MGU world-coordinate units.
  const ROOT = "assets/id8-panel-materials/id8_panel_basic";
  const PALETTE = "assets/id8-panel-materials/palette.json";
  const $ = (s, root = document) => root.querySelector(s);
  let state = null;
  let activeHost = null;
  let resizeObserver = null;
  let mutationObserver = null;

  async function fetchText(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error("HTTP " + response.status + " for " + path);
    return response.text();
  }
  async function fetchJSON(path) {
    return JSON.parse(await fetchText(path));
  }
  async function loadImage(path) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => resolve(image);
      image.onerror = () => reject(new Error("Image load failed: " + path));
      image.src = path;
    });
  }
  async function loadBytes(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error("HTTP " + response.status + " for " + path);
    return new Uint8Array(await response.arrayBuffer());
  }
  function compile(gl, type, source, name) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(shader);
      gl.deleteShader(shader);
      throw new Error(name + " shader compile failed: " + log);
    }
    return shader;
  }
  function link(gl, vertex, fragment) {
    const vs = compile(gl, gl.VERTEX_SHADER, vertex, "PanelBasic vertex");
    const fs = compile(gl, gl.FRAGMENT_SHADER, fragment, "PanelBasic fragment");
    const program = gl.createProgram();
    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);
    gl.deleteShader(vs);
    gl.deleteShader(fs);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      throw new Error("PanelBasic program link failed: " + gl.getProgramInfoLog(program));
    }
    return program;
  }
  function uploadImage(gl, image) {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return texture;
  }
  function uploadNoise(gl, bytes) {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, 32, 32, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, bytes);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
    return texture;
  }
  function meshFor(gl, program, geometry) {
    const meshName = geometry.attributes.find(a => a.mesh.includes("panelShape.ctm")).mesh;
    const entries = geometry.attributes.filter(a => a.mesh === meshName);
    const buffers = {};
    let indices = [];
    for (const entry of entries) {
      if (entry.name === "indexArray") { indices = entry.data; continue; }
      const match = entry.type.match(/Vector([234])fArray/);
      if (!match) continue;
      const location = gl.getAttribLocation(program, entry.name);
      if (location < 0) continue;
      const buffer = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(entry.data.flat()), gl.STATIC_DRAW);
      buffers[entry.name] = { buffer, location, size: Number(match[1]) };
    }
    const indexBuffer = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, indexBuffer);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(indices), gl.STATIC_DRAW);
    return { buffers, indexBuffer, count: indices.length };
  }
  function color(hex) {
    return [
      parseInt(hex.slice(1, 3), 16) / 255,
      parseInt(hex.slice(3, 5), 16) / 255,
      parseInt(hex.slice(5, 7), 16) / 255,
      parseInt(hex.slice(7, 9), 16) / 255
    ];
  }
  function uniform(gl, program, name, method, ...values) {
    const location = gl.getUniformLocation(program, name);
    if (location !== null) gl[method](location, ...values);
  }
  function matrix(width, height) {
    return new Float32Array([
      1.6 / width, 0, 0, 0,
      0, 1.2 / height, 0, 0,
      0, 0, 1, 0,
      -0.8, -0.6, 0, 1
    ]);
  }
  async function initialize() {
    const [vertex, fragment, geometry, palette, mask, noise] = await Promise.all([
      fetchText(ROOT + "/shaders/fx_panel.vert"),
      fetchText(ROOT + "/shaders/fx_panel.frag"),
      fetchJSON(ROOT + "/geometry.json"),
      fetchJSON(PALETTE),
      loadImage(ROOT + "/bitmaps/tex_panel_bitmap.png"),
      loadBytes(ROOT + "/bitmaps/tex_panelNoise_bitmap.raw")
    ]);
    const canvas = document.createElement("canvas");
    canvas.className = "mgu22-panelbasic-material";
    canvas.dataset.materialStatus = "verified-base-pass-only";
    canvas.dataset.meshCoverage = "1-of-7";
    canvas.setAttribute("aria-hidden", "true");
    const gl = canvas.getContext("webgl", {
      alpha: true, antialias: true, premultipliedAlpha: false
    });
    if (!gl) throw new Error("WebGL is unavailable");
    const program = link(gl, vertex, fragment);
    state = {
      canvas, gl, program, geometry, palette,
      mask: uploadImage(gl, mask),
      noise: uploadNoise(gl, noise),
      mesh: meshFor(gl, program, geometry)
    };
  }
  function render() {
    if (!state || !activeHost || !activeHost.isConnected) return;
    const rect = activeHost.getBoundingClientRect();
    if (rect.width < 2 || rect.height < 2) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(1, Math.round(rect.width * dpr));
    const height = Math.max(1, Math.round(rect.height * dpr));
    if (state.canvas.width !== width || state.canvas.height !== height) {
      state.canvas.width = width;
      state.canvas.height = height;
    }
    const gl = state.gl, program = state.program;
    gl.viewport(0, 0, width, height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(program);
    for (const attribute of Object.values(state.mesh.buffers)) {
      gl.bindBuffer(gl.ARRAY_BUFFER, attribute.buffer);
      gl.enableVertexAttribArray(attribute.location);
      gl.vertexAttribPointer(attribute.location, attribute.size, gl.FLOAT, false, 0, 0);
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, state.mesh.indexBuffer);
    const mode = state.palette.modes.Adaptive;
    const sx = rect.width, sz = rect.height;
    uniform(gl, program, "u_MVPMatrix", "uniformMatrix4fv", false, matrix(sx, sz));
    uniform(gl, program, "u_SizeX", "uniform1f", sx);
    uniform(gl, program, "u_SizeZ", "uniform1f", sz);
    uniform(gl, program, "u_Opacity", "uniform1f", 1);
    uniform(gl, program, "u_ContainerActive", "uniform1f", 1);
    uniform(gl, program, "u_NavigationsTransparency", "uniform1f", 0);
    uniform(gl, program, "u_ColorA", "uniform4fv", color(mode.Content_Panel_P1));
    uniform(gl, program, "u_ColorB", "uniform4fv", color(mode.Content_Panel_P2));
    uniform(gl, program, "u_ColorC", "uniform4fv", color(mode.Content_Panel_P3));
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, state.mask);
    uniform(gl, program, "tex0", "uniform1i", 0);
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, state.noise);
    uniform(gl, program, "texNoise", "uniform1i", 1);
    gl.drawElements(gl.TRIANGLES, state.mesh.count, gl.UNSIGNED_SHORT, 0);
  }
  function attachToActiveApplet() {
    const next = $(".screen.active .workspace");
    if (next === activeHost) { render(); return; }
    if (activeHost && resizeObserver) resizeObserver.unobserve(activeHost);
    if (activeHost && state) state.canvas.remove();
    activeHost = next;
    if (!activeHost || !state) return;
    activeHost.prepend(state.canvas);
    if (resizeObserver) resizeObserver.observe(activeHost);
    render();
  }
  async function start() {
    try {
      await initialize();
      document.documentElement.dataset.panelBasicRenderer = "partial-base-pass-1-of-7";
      resizeObserver = new ResizeObserver(render);
      mutationObserver = new MutationObserver(attachToActiveApplet);
      mutationObserver.observe(document.body, {
        subtree: true, attributes: true, attributeFilter: ["class", "hidden"]
      });
      if (activeHost) resizeObserver.observe(activeHost);
      attachToActiveApplet();
      window.addEventListener("resize", render, { passive: true });
    } catch (error) {
      console.error("[MGU22 PanelBasic]", error);
      document.documentElement.dataset.panelBasicRenderer = "unavailable";
    }
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
