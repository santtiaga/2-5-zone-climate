/* iDrive-style controller keyboard behavior migrated from the preserved app.
 * Navigation and local controls only; no vehicle command path is exposed.
 */
(function(root){
  "use strict";
  function mount(doc){
    const nav=Array.from(doc.querySelectorAll(".appnav [data-screen]"));
    if(!nav.length)return null;
    const history=[];
    let previous=nav.find(b=>b.classList.contains("active"))||nav[0];
    nav.forEach(button=>button.addEventListener("click",()=>{
      if(button!==previous){history.push(previous.getAttribute("data-screen"));previous=button;}
    }));
    function currentIndex(){return Math.max(0,nav.findIndex(b=>b.classList.contains("active")));}
    function activate(index){
      const next=(index+nav.length)%nav.length;
      nav[next].click();
      nav[next].focus({preventScroll:true});
    }
    function back(){
      const target=history.pop();
      if(!target)return false;
      const button=nav.find(b=>b.getAttribute("data-screen")===target);
      if(!button)return false;
      previous=button;
      button.click();button.focus({preventScroll:true});return true;
    }
    function onKey(event){
      if(event.altKey||event.ctrlKey||event.metaKey)return;
      const target=event.target;
      const editing=target.matches("input:not([type=range]):not([type=checkbox]),textarea,select,[contenteditable=true]");
      if(editing)return;
      if(event.key==="ArrowDown"||event.key==="ArrowUp"){
        event.preventDefault();activate(currentIndex()+(event.key==="ArrowDown"?1:-1));return;
      }
      if(event.key==="ArrowLeft"||event.key==="ArrowRight"){
        const range=target.matches('input[type="range"]')?target:doc.querySelector(".screen.active input[type=range]");
        if(!range)return;
        event.preventDefault();
        const min=Number(range.min||0),max=Number(range.max||100),step=Number(range.step||1);
        range.value=String(Math.max(min,Math.min(max,Number(range.value)+(event.key==="ArrowRight"?step:-step))));
        range.dispatchEvent(new Event("input",{bubbles:true}));
        range.dispatchEvent(new Event("change",{bubbles:true}));
        range.focus({preventScroll:true});return;
      }
      if(event.key==="Backspace"){
        event.preventDefault();back();return;
      }
      if(event.key==="Escape"&&target.matches('input[type="range"],input[type="checkbox"]')){
        event.preventDefault();const active=nav.find(b=>b.classList.contains("active"));if(active)active.focus({preventScroll:true});
      }
    }
    doc.addEventListener("keydown",onKey);
    return Object.freeze({back:back,activate:activate,destroy:()=>doc.removeEventListener("keydown",onKey)});
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",()=>{root.MGU22Controller=mount(document);},{once:true});
  else root.MGU22Controller=mount(document);
})(window);
