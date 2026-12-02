/* ID8-derived shared UI primitives for the Native Shell.
 * Contracts are mapped from recovered PBW/PBA resources. Values/artwork not resolved from OEM payloads stay explicitly provisional.
 */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;if(root)root.MGU22OEM=factory();})(typeof globalThis!=="undefined"?globalThis:this,function(){
"use strict";
function esc(v){return String(v==null?"":v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
const textClasses=Object.freeze({
 widgetHeader:{source:"TextClass_Widget_Header",evidence:"PBW reference",resolved:false},
 widgetSubhead:{source:"TextClass_Widget_Subhead",evidence:"PBW reference",resolved:false},
 listPrimaryActivated:{source:"TextClass_List_Primary_Activated",evidence:"PBW reference",resolved:false},
 standardSmall:{font:"Global_FontSize_StandardSmall",lineHeight:"Global_LineHeight_StandardSmall",baseline:"Global_BaseLineOffset_StandardSmall",evidence:"ImportCustomTextclass references",resolved:false}
});
const systemColors=Object.freeze(["COLOR_BLACK","COLOR_BLACK_TRANSLUCENT","COLOR_BLUE","COLOR_GREEN","COLOR_RED","COLOR_WHITE","COLOR_YELLOW","COLOR_GRAY25","COLOR_GRAY50","COLOR_GRAY75"]);
const ambientSets=Object.freeze({
 standard:Array.from({length:15},(_,i)=>({id:"ColorSet"+String(i+1).padStart(2,"0"),content:"Content_AmbientLight_Set"+(i+1),channels:3})),
 mSport:{id:"ColorSet16",content:"Content_AmbientLight_SetMSport",channels:3},
 mTrack:{id:"ColorSetMTrack",content:"Content_AmbientLight_SetMTrack",channels:3},
 rueko:Array.from({length:11},(_,i)=>({id:"ColorSetRueko"+String(i+1).padStart(2,"0"),content:"Content_AmbientLight_RUEKO_Set"+(i+1),channels:3})),
 myMode:{id:"ColorSetMyMode",content:"Content_AmbientLight_ColorTag_SetMyMode",channels:3}
});
function renderDirectTouchButton(m){m=m||{};return '<button type="button" class="oem-dtb '+(m.selected?"is-selected ":"")+(m.disabled?"is-disabled":"")+'" '+(m.disabled?"disabled":"")+' aria-pressed="'+Boolean(m.selected)+'"><span class="oem-dtb-icon">'+esc(m.icon||"")+'</span><span class="oem-dtb-copy"><strong>'+esc(m.title||"")+'</strong>'+(m.subtitle?'<small>'+esc(m.subtitle)+'</small>':"")+'</span>'+(m.checked?'<span class="oem-checkmark" aria-hidden="true">✓</span>':"")+'</button>';}
function renderCheckbox(label,checked){return '<label class="oem-choice"><input type="checkbox" '+(checked?"checked":"")+'><span class="oem-checkbox" aria-hidden="true"></span><span>'+esc(label)+'</span></label>';}
function renderRadio(label,checked,name){return '<label class="oem-choice"><input type="radio" name="'+esc(name||"oem-radio")+'" '+(checked?"checked":"")+'><span class="oem-radio" aria-hidden="true"></span><span>'+esc(label)+'</span></label>';}
function renderSwitch(label,checked){return '<label class="oem-switch-row"><span>'+esc(label)+'</span><input type="checkbox" role="switch" '+(checked?"checked":"")+'><span class="oem-switch" aria-hidden="true"><i></i></span></label>';}
function renderColorCard(title,colors,selected){const c=(colors||["#53636a","#a0a9a7","#d1c5ad"]).slice(0,3);while(c.length<3)c.push("#454b4f");return '<button type="button" class="oem-color-card '+(selected?"is-selected":"")+'" aria-pressed="'+Boolean(selected)+'"><span class="oem-color-strip">'+c.map(x=>'<i style="--swatch:'+esc(x)+'"></i>').join("")+'</span><strong>'+esc(title)+'</strong><span class="oem-card-check">✓</span></button>';}
function renderAmbientPreview(colors){const c=(colors||["#34444b","#71817e","#c1a68d","#4b5960"]).slice(0,4);while(c.length<4)c.push("#454b4f");return '<div class="oem-ambient-preview" style="--c1:'+esc(c[0])+';--c2:'+esc(c[1])+';--c3:'+esc(c[2])+';--c4:'+esc(c[3])+'"><div class="oem-preview-glow"></div><span>AMBIENT LIGHT PREVIEW</span></div>';}
function renderTile3(title,items){return '<section class="oem-tile3"><header>'+esc(title)+'</header><div>'+items.slice(0,3).map((x,i)=>renderDirectTouchButton({title:x.title,subtitle:x.subtitle,icon:x.icon,selected:!!x.selected})).join("")+'</div></section>';}
function renderTextflat(title,body){return '<div class="oem-textflat"><strong>'+esc(title)+'</strong><span>'+esc(body)+'</span></div>';}
function mount(root){if(!root)return;root.querySelectorAll(".oem-dtb,.oem-color-card").forEach(b=>b.addEventListener("click",()=>{const group=b.parentElement;group.querySelectorAll(":scope > .oem-dtb,:scope > .oem-color-card").forEach(x=>{x.classList.remove("is-selected");x.setAttribute("aria-pressed","false");});b.classList.add("is-selected");b.setAttribute("aria-pressed","true");}));}
return Object.freeze({textClasses:textClasses,systemColors:systemColors,ambientSets:ambientSets,renderDirectTouchButton:renderDirectTouchButton,renderCheckbox:renderCheckbox,renderRadio:renderRadio,renderSwitch:renderSwitch,renderColorCard:renderColorCard,renderAmbientPreview:renderAmbientPreview,renderTile3:renderTile3,renderTextflat:renderTextflat,mount:mount,evidence:"ID8 PBW/PBA structural contracts; unresolved OEM values and artwork remain provisional"});
});
