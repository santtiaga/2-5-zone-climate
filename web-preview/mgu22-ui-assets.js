/* Canonical MGU22 visual asset catalogue. Entries without an OEM resource join are project-authored placeholders. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;if(root)root.MGU22AssetCatalog=api;})(typeof globalThis!=="undefined"?globalThis:this,function(){
"use strict";
const roles={list:"list-navigation",settings:"vehicle-settings",assist:"driver-assistance",light:"lighting",seat:"driver-seat",passenger:"passenger-seat",media:"media-player",equalizer:"audio-equalizer",efficiency:"efficiency",modes:"driving-modes",doors:"doors-access",display:"display-settings",play:"playback",chevron:"navigation-forward"};
const records={};
Object.keys(roles).forEach(function(name){const id="icon.generic."+name;records[id]=Object.freeze({id:id,kind:"vector-placeholder",semanticRole:roles[name],provenance:"project-placeholder",confidence:"not-oem",sourcePackage:null,resourceId:null,evidenceRef:null,variants:Object.freeze(["default"]),states:Object.freeze(["default","selected","disabled"]),scaleMode:"vector",themeBinding:"currentColor",replacementRule:"Replace only after resource ID, source package and evidence reference are joined."});});
records["artwork.media-default"]=Object.freeze({id:"artwork.media-default",kind:"artwork-placeholder",semanticRole:"media-artwork",provenance:"project-placeholder",confidence:"not-oem",sourcePackage:null,resourceId:null,evidenceRef:null,variants:Object.freeze(["default"]),states:Object.freeze(["default"]),scaleMode:"cover",themeBinding:"none",replacementRule:"Use source artwork only after player-state binding and media resource are identified."});
Object.freeze(records);
function get(id){return Object.prototype.hasOwnProperty.call(records,id)?records[id]:null;}
function list(){return Object.keys(records).map(function(id){return records[id];});}
function validateOEMAsset(asset){return Boolean(asset&&asset.provenance==="oem-resource"&&typeof asset.resourceId==="string"&&asset.resourceId.trim()&&typeof asset.sourcePackage==="string"&&asset.sourcePackage.trim()&&typeof asset.evidenceRef==="string"&&asset.evidenceRef.trim()&&typeof asset.kind==="string"&&asset.kind.trim());}
return {records:records,get:get,list:list,validateOEMAsset:validateOEMAsset};
});
