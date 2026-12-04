/* 2–5 Zone Climate behavior migrated from web-preview/index.html.
 * Browser-side simulation only. No SOME/IP, UDS, actuator, or vehicle writes.
 */
(function(root){
  "use strict";
  const MIN=16,MAX=28,STEP=.5;
  const state={temp:22,frontTemp:22,sync:false,systemOn:true,ac:true,maxAc:false,inside:21.4,compressor:35};
  const $=id=>document.getElementById(id);
  const fmt=n=>Number(n).toFixed(1);
  function temperatureToFlapPosition(value){
    const t=Number(value);
    if(!Number.isFinite(t)||t<MIN||t>MAX)throw new RangeError("Temperature must be between 16 and 28 °C");
    const steps=(t-MIN)/STEP;
    if(Math.abs(steps-Math.round(steps))>1e-8)throw new RangeError("Temperature must use 0.5 °C increments");
    return Math.round((t-MIN)*70/(MAX-MIN));
  }
  function renderTemperature(){
    const scale=$("climateScale"),range=$("climateTemp"),readout=$("climateTempReadout"),knob=$("climateScaleKnob"),mode=$("climateFlapPosition"),sync=$("climateSync");
    if(!scale||!range)return;
    const pct=(state.temp-MIN)/(MAX-MIN)*100;
    range.value=String(state.temp);
    readout.textContent=fmt(state.temp);
    knob.style.left=pct+"%";
    scale.dataset.flapPosition=String(state.sync?100:temperatureToFlapPosition(state.temp));
    scale.dataset.flapMode=state.sync?"sync":"temperature";
    scale.classList.toggle("is-synced",state.sync);
    mode.textContent=state.sync?"SYNC · 100%":temperatureToFlapPosition(state.temp)+"%";
    const setpoint=$("climateStatus_rearSetpoint"),flap=$("climateStatus_rearFlap");
    if(setpoint)setpoint.textContent=fmt(state.temp)+" °C";
    if(flap)flap.textContent=(state.sync?100:temperatureToFlapPosition(state.temp))+"%";
    sync.setAttribute("aria-pressed",String(state.sync));
    sync.classList.toggle("active",state.sync);
  }
  function renderStatus(){
    const values={
      climateSystem:state.systemOn?"ON":"OFF",
      acState:state.ac?"ACTIVE":"INACTIVE",
      maxAcState:state.maxAc?"ACTIVE":"INACTIVE",
      cabinTemperature:fmt(state.inside)+" °C",
      compressor:state.compressor+"%"
    };
    Object.keys(values).forEach(k=>{const node=$("climateStatus_"+k);if(node)node.textContent=values[k];});
    ["systemOn","ac","maxAc"].forEach(k=>{const node=$("climate_"+k);if(node)node.checked=state[k];});
    const inside=$("climateInside"),insideValue=$("climateInsideValue");
    if(inside&&insideValue){inside.value=String(state.inside);insideValue.textContent=fmt(state.inside)+" °C";}
    const ac=state.ac&&state.systemOn;
    state.compressor=!state.systemOn?0:(state.maxAc?90:(ac?35:0));
    const compressor=$("climateStatus_compressor");
    if(compressor)compressor.textContent=state.compressor+"%";
  }
  function setToggle(key,value){
    state[key]=Boolean(value);
    if(key==="maxAc"&&state.maxAc)state.ac=true;
    if(key==="systemOn"&&!state.systemOn)state.compressor=0;
    renderStatus();
    root.dispatchEvent(new CustomEvent("mgu22:climate-state",{detail:{...state}}));
  }
  function init(){
    if(!$("climateTemp"))return;
    $("climateTemp").addEventListener("input",e=>{
      state.temp=Number(e.target.value);
      state.sync=false;
      renderTemperature();
      root.dispatchEvent(new CustomEvent("mgu22:climate-state",{detail:{...state}}));
    });
    $("climateSync").addEventListener("click",()=>{
      state.sync=!state.sync;
      if(state.sync)state.temp=state.frontTemp;
      renderTemperature();
      root.dispatchEvent(new CustomEvent("mgu22:climate-state",{detail:{...state}}));
    });
    [["systemOn","systemOn"],["ac","ac"],["maxAc","maxAc"]].forEach(([id,key])=>{
      $("climate_"+id).addEventListener("change",e=>setToggle(key,e.target.checked));
    });
    $("climateInside").addEventListener("input",e=>{
      state.inside=Number(e.target.value);
      $("climateInsideValue").textContent=fmt(state.inside)+" °C";
      $("climateStatus_cabinTemperature").textContent=fmt(state.inside)+" °C";
    });
    $("climateInside").addEventListener("change",()=>renderStatus());
    renderTemperature();
    renderStatus();
    root.MGU22Climate=Object.freeze({
      getState:()=>Object.freeze({...state}),
      temperatureToFlapPosition,
      setFrontTemperature:value=>{
        const v=Number(value);
        if(!Number.isFinite(v)||v<MIN||v>MAX||Math.abs((v-MIN)/STEP-Math.round((v-MIN)/STEP))>1e-8)throw new RangeError("Front temperature must be 16–28 °C in 0.5 °C steps");
        state.frontTemp=v;if(state.sync){state.temp=v;renderTemperature();}
      }
    });
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})(window);
