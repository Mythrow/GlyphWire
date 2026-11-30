export type Accent = "normal" | "primary" | "secondary" | "alert" | "muted";
export type Span = { text: string; accent?: Accent };
export type Line = Span[];
export type Block = { lines: Line[] };
export type Shape = { kind:"path"; d:string; fill?:Accent; stroke?:Accent; width?:number } | {kind:"rect"; x:number;y:number;w:number;h:number;rx?:number;fill:Accent;stroke?:Accent} | {kind:"circle";x:number;y:number;r:number;fill:Accent;stroke?:Accent};
export type Hero = {id:string;kind:"vector"|"map";shapes:Shape[]; provenance:string} | {id:string;kind:"calendar"} | {id:string;kind:"custom";module:"belgium-map"|"belgium-facility";provenance:string};
export type Beat = {id:string;start:number;heroId:string;topic?:Block;subtext?:Block;bottom?:Block;quote?:Block;attribution?:Block;quoteSource?:string};
export type Story = {storyId:string;category:string;theme:"dark"|"light";durationSeconds:number;headline:Block;shrinkAt:number;heroes:Hero[];beats:Beat[];timingStatus:"provisional"|"aligned";audioPath?:string;alignmentSha256?:string};
export const colors=(theme:Story["theme"],palette:{background:string;text:string;primary:string;secondary:string;alert:string;muted:string})=>({normal:theme==="light"?palette.background:palette.text,primary:palette.primary,secondary:palette.secondary,alert:palette.alert,muted:palette.muted,bg:theme==="light"?palette.text:palette.background});
export const clamp=(v:number)=>Math.max(0,Math.min(1,v));
export function ease(v:number){const x=clamp(v);let lo=0,hi=1;for(let i=0;i<22;i++){const t=(lo+hi)/2,u=1-t;const xx=3*u*u*t*.2+3*u*t*t*.2+t*t*t;if(xx<x)lo=t;else hi=t;}const t=(lo+hi)/2,u=1-t;return x===0||x===1?x:3*u*u*t*.8+3*u*t*t+t*t*t;}
export const reveal=(f:number,start:number,index:number,count:number,end?:number)=>{const a=ease((f-start-index*2)/16);const z=end===undefined?1:1-ease((f-(end-16-index*2))/16);return {opacity:a*z,dy:18*(1-a)-18*(1-z)}};
export const lineGlyphs=(line:Line)=>line.flatMap(s=>Array.from(s.text).map(ch=>({ch,accent:s.accent??"normal" as Accent})));
export const count=(block:Block)=>block.lines.reduce((n,l)=>n+lineGlyphs(l).length,0);
export const beatsFor=(s:Story,f:number)=>{let i=0;for(let j=1;j<s.beats.length&&s.beats[j].start<=f;j++)i=j;const beat=s.beats[i],end=s.beats[i+1]?.start;let a=i,z=i;while(a>0&&s.beats[a-1].heroId===beat.heroId)a--;while(z+1<s.beats.length&&s.beats[z+1].heroId===beat.heroId)z++;const start=s.beats[a].start,stop=s.beats[z+1]?.start;return {beat,end,heroStart:start,heroEnd:stop,heroProgress:ease((f-start)/36)*(stop===undefined?1:1-ease((f-(stop-20))/20)),scale:1-.5*ease((f-s.shrinkAt)/60),progress:clamp(f/(s.durationSeconds*60-1))};};
const validAccent=(a:unknown)=>["normal","primary","secondary","alert","muted"].includes(String(a));
function must(x:unknown,msg:string):asserts x{if(!x)throw Error(msg)}
export function validateNativeStory(s:Story){
 must(typeof s.storyId==="string"&&/^[a-z0-9-]+$/.test(s.storyId),"story ID");
 must(typeof s.category==="string"&&s.category.trim(),"category");
 must(["dark","light"].includes(s.theme),"theme");
 must(Number.isInteger(s.durationSeconds*60)&&s.durationSeconds>=15&&s.durationSeconds<=60,"duration");
 must(["provisional","aligned"].includes(s.timingStatus),"timing status");
 must(s.timingStatus!=="aligned"||(/^[a-f0-9]{64}$/i.test(s.alignmentSha256??"")&&s.audioPath),"aligned timing evidence");
 must(!s.audioPath||(/^private\/[a-zA-Z0-9_./-]+\.(wav|mp3)$/.test(s.audioPath)&&!s.audioPath.split("/").includes("..")),"private audio path");
 const checkBlock=(b:Block)=>{must(Array.isArray(b.lines)&&b.lines.length>0&&b.lines.length<=2,"one or two explicit lines");for(const l of b.lines){must(Array.isArray(l)&&l.length>0,"empty line");for(const x of l)must(typeof x.text==="string"&&x.text.length>0&&!/[\r\n]/.test(x.text)&&(!x.accent||validAccent(x.accent)),"invalid text span");must(l.map(x=>x.text).join("").trim(),"blank line");}};
 checkBlock(s.headline);must(Number.isInteger(s.shrinkAt)&&s.shrinkAt>=count(s.headline)*2+16&&s.shrinkAt+60<s.durationSeconds*60,"headline shrink timing");
 must(Array.isArray(s.heroes)&&s.heroes.length>0,"heroes required");const ids=new Set<string>();for(const h of s.heroes){must(h.id&&!ids.has(h.id),"duplicate hero ID");ids.add(h.id);must(["vector","map","calendar","custom"].includes(h.kind),"hero kind");if(h.kind==="custom"){must(["belgium-map","belgium-facility"].includes(h.module)&&h.provenance,"custom hero module and provenance");}else if(h.kind!=="calendar"){must(h.provenance&&Array.isArray(h.shapes)&&h.shapes.length>0,"vector provenance");for(const p of h.shapes){must(["path","rect","circle"].includes(p.kind),"shape kind");must(!p.fill||validAccent(p.fill),"shape fill");must(!p.stroke||validAccent(p.stroke),"shape stroke");if(p.kind==="path")must(typeof p.d==="string"&&/^[Mm][MmLlHhVvCcSsQqTtAaZz0-9.,+ eE\-]+$/.test(p.d),"invalid SVG path");else {const nums=p.kind==="rect"?[p.x,p.y,p.w,p.h,p.rx??0]:[p.x,p.y,p.r];must(nums.every(Number.isFinite)&&(p.kind==="rect"?p.w>0&&p.h>0:p.r>0),"invalid geometry");}}}}
 must(Array.isArray(s.beats)&&s.beats.length>0&&s.beats[0].start===0,"opening beat must start at frame 0");let prev=-1;const bid=new Set<string>();
 for(let i=0;i<s.beats.length;i++){const b=s.beats[i];must(b.id&&!bid.has(b.id),"duplicate beat ID");bid.add(b.id);must(Number.isInteger(b.start)&&b.start>prev&&b.start<s.durationSeconds*60,"ordered beat frames");prev=b.start;must(ids.has(b.heroId),"missing hero");must(!b.quote||(b.attribution&&typeof b.quoteSource==="string"&&/^https?:\/\//.test(b.quoteSource)),"quote attribution and source required");must(!b.attribution||b.quote,"attribution without quote");must(!(b.bottom&&b.quote),"choose quote or bottom");let span=(s.beats[i+1]?.start??s.durationSeconds*60)-b.start;for(const [k,v] of Object.entries(b)){if(["topic","subtext","bottom","quote","attribution"].includes(k)&&v){checkBlock(v as Block);let n=count(v as Block);let offset=k==="topic"?0:k==="subtext"?12:k==="attribution"?32:20;if(i===0&&(k==="topic"||k==="subtext"))offset+=s.shrinkAt+60;must(span>=offset+2*n+16+(i<s.beats.length-1?2*n+16:0)+24,"insufficient readable beat time: "+b.id+" "+k);}}}
 return true;
}
