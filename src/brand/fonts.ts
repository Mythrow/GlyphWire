import React,{useEffect,useState} from "react";
import {delayRender,continueRender,cancelRender,staticFile} from "remotion";
import manifest from "../../brand/fonts.json";
export const fontFamily={display:"Space Grotesk",body:"Montserrat",quote:"Montserrat",label:"Oxanium"};
let loading:Promise<void>|undefined;
export function loadPinnedFonts(){if(!loading)loading=Promise.all(manifest.map(async f=>{const face=new FontFace(f.family,`url("${staticFile(f.file)}")`,{weight:String(f.weight),style:f.style});await face.load();document.fonts.add(face);if(face.status!=="loaded")throw Error("Font not loaded: "+f.file);})).then(()=>undefined);return loading;}
export const FontGate:React.FC<{children:React.ReactNode}>=({children})=>{const [handle]=useState(()=>delayRender("Load pinned GlyphWire fonts"));const [ready,setReady]=useState(false);useEffect(()=>{loadPinnedFonts().then(()=>{setReady(true);}).catch(e=>cancelRender(e));},[handle]);useEffect(()=>{if(ready)continueRender(handle);},[ready,handle]);return ready?React.createElement(React.Fragment,null,children):null;};
