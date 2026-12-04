/* Source-backed scene contract audit for the Native Shell.
 * Geometry, effect names and mesh->scene-slot joins come from the recovered
 * MGU22 scene.pbx / meshes.res / effects.res corpus. This validates the source
 * inventory and GLSL programs; it deliberately does not claim a full render.
 */
(() => {
  "use strict";
  const ROOT = "assets/id8-panel-materials";
  const DELIVERIES = [
    { id: "id8_panel_basic", key: "panelBasic" },
    { id: "id8_panel_selectionbar", key: "selectionBar" },
    { id: "id8_panel_functionbar", key: "functionBar" }
  ];
  const $ = (s) => document.querySelector(s);
  async function json(path) {
    const r = await fetch(path);
    if (!r.ok) throw new Error("HTTP " + r.status + " " + path);
    return r.json();
  }
  async function source(path) {
    const r = await fetch(path);
    if (!r.ok) throw new Error("HTTP " + r.status + " " + path);
    return r.text();
  }
  function compileProgram(gl, vertex, fragment, label) {
    function compile(type, text, stage) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, text);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
        const message = gl.getShaderInfoLog(shader) || "unknown GLSL error";
        gl.deleteShader(shader);
        throw new Error(label + " " + stage + ": " + message);
      }
      return shader;
    }
    const vs = compile(gl.VERTEX_SHADER, vertex, "vertex");
    const fs = compile(gl.FRAGMENT_SHADER, fragment, "fragment");
    const program = gl.createProgram();
    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);
    gl.deleteShader(vs);
    gl.deleteShader(fs);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      const message = gl.getProgramInfoLog(program) || "unknown link error";
      gl.deleteProgram(program);
      throw new Error(label + " link: " + message);
    }
    gl.deleteProgram(program);
  }
  function basename(path) { return String(path).split("/").pop(); }

  async function auditDelivery(gl, delivery, joins) {
    const base = ROOT + "/" + delivery.id;
    const [geometry, meshManifest] = await Promise.all([
      json(base + "/geometry.json"),
      json(base + "/mesh-manifest.json")
    ]);
    const bindings = joins.deliveries[delivery.id] || [];
    const meshNames = new Set(geometry.attributes.map((a) => basename(a.mesh)));
    const effects = new Map(meshManifest.effects.map((e) => [e.name, e]));
    const checks = [];
    for (const binding of bindings) {
      const effect = effects.get(binding.effect);
      const meshPresent = meshNames.has(binding.mesh);
      const effectPresent = Boolean(effect);
      let shaderCompiled = false;
      let shaderError = null;
      if (effect) {
        try {
          const [vertex, fragment] = await Promise.all([
            source(base + "/" + effect.vertex_shader),
            source(base + "/" + effect.fragment_shader)
          ]);
          compileProgram(gl, vertex, fragment, delivery.id + "/" + effect.name);
          shaderCompiled = true;
        } catch (error) {
          shaderError = String(error && error.message || error);
        }
      }
      checks.push({
        mesh: binding.mesh,
        sceneSlot: binding.scene_slot,
        effect: binding.effect,
        meshPresent,
        effectPresent,
        shaderCompiled,
        shaderError
      });
    }
    const uniqueMeshes = new Set(bindings.map((x) => x.mesh)).size;
    const uniqueEffects = new Set(bindings.map((x) => x.effect)).size;
    return {
      id: delivery.id,
      sourceMeshCount: meshNames.size,
      joinCount: checks.length,
      uniqueJoinedMeshes: uniqueMeshes,
      uniqueEffects,
      joinsValid: checks.length === 7 && uniqueMeshes === 7 &&
        checks.every((x) => x.meshPresent && x.effectPresent),
      shadersCompiled: checks.filter((x) => x.shaderCompiled).length,
      checks
    };
  }

  async function start() {
    const root = document.documentElement;
    const label = $("[data-scene-audit-label]");
    try {
      const joins = await json(ROOT + "/scene-material-bindings.json");
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl", { alpha: true, antialias: false });
      if (!gl) throw new Error("WebGL unavailable; source joins were not shader-compiled");
      const results = [];
      for (const delivery of DELIVERIES) results.push(await auditDelivery(gl, delivery, joins));
      const joinTotal = results.reduce((n, x) => n + x.joinCount, 0);
      const shaderTotal = results.reduce((n, x) => n + x.shadersCompiled, 0);
      const valid = results.every((x) => x.joinsValid);
      const rendered = {
        panelBasic: document.querySelector(".mgu22-panelbasic-material")?.dataset.meshCoverage || "0-of-7",
        selectionBar: document.querySelector(".mgu22-selectionbar-material")?.dataset.meshCoverage || "0-of-7",
        functionBar: "0-of-7"
      };
      const report = {
        source: "scene.pbx + meshes.res + effects.res",
        coordinateUnits: joins.coordinate_units,
        pbwLogicEvidence: {
          panelBasicCornerSizeMultiplier: 1.8333333730697632,
          selectionBarCornerSizeMultiplier: 0.903333306312561,
          selectionBarGamma: 2.2,
          functionBarCornerSizeMultiplier: 1.8300000429153442,
          selectionBarFaders: ["Player", "List"],
          selectionBarMenubarBranches: ["MenubarLeft", "MenubarRight"],
          functionBarShadowBranches: ["first-level", "second-level"],
          functionBarSecondLevelRouting: ["Functionbar_Width", "Functionbar_Width_SecondLevel"],
          functionBarSecondLevelPanelTypes: ["functionbar", "functionbarNoShadowEars"]
        },
        sourceJoinCount: joinTotal,
        sourceJoinExpected: 21,
        shaderProgramsCompiled: shaderTotal,
        shaderProgramsExpected: 21,
        sourceJoinsValid: valid,
        deliveries: results,
        browserRenderCoverage: rendered,
        unresolved: [
          "PanelBackground per-instance runtime inputs",
          "PBX sampler-to-bitmap bindings and per-slot transforms",
          "blend/depth state and draw order",
          "unresolved external color-registry V4 values"
        ]
      };
      window.MGU22SceneAudit = Object.freeze(report);
      root.dataset.mgu22SceneAudit = valid ? "21-source-joins-validated" : "source-join-errors";
      root.dataset.mgu22SceneShaders = shaderTotal + "-of-21";
      if (label) label.textContent = valid
        ? "OEM SOURCE MAP · 21/21 MESH/EFFECT JOINS · " + shaderTotal + "/21 SHADERS COMPILED · COMPOSITE INCOMPLETE"
        : "OEM SOURCE MAP · VALIDATION ERRORS · COMPOSITE INCOMPLETE";
      console.info("[MGU22 scene audit]", report);
    } catch (error) {
      root.dataset.mgu22SceneAudit = "unavailable";
      if (label) label.textContent = "OEM SOURCE MAP · AUDIT UNAVAILABLE";
      console.error("[MGU22 scene audit]", error);
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start, { once: true });
  else start();
})();
