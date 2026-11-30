import {readFileSync,writeFileSync,mkdirSync,existsSync,mkdtempSync,readdirSync,linkSync} from "node:fs";
import {createHash} from "node:crypto";
import {resolve,relative,dirname} from "node:path";
import {spawnSync} from "node:child_process";
import {validateNativeStory,beatsFor,lineGlyphs} from "../src/news/model.ts";
const root=resolve(import.meta.dirname,"..");
const json=p=>JSON.parse(readFileSync(resolve(root,p),"utf8"));
const hash=(x,alg="sha256")=>createHash(alg).update(x).digest("hex");
const run=(cmd,args)=>{const p=spawnSync(cmd,args,{cwd:root,encoding:"utf8",maxBuffer:32*1024*1024});if(p.status!==0)throw Error(cmd+" "+args.join(" ")+" failed: "+(p.stderr||p.error||""));return p.stdout.trim()};
const git=(...args)=>run("git",args);
const [propsArg,outArg]=process.argv.slice(2);
if(!propsArg||!outArg)throw Error("Usage: npm run render:native -- stories/design-proof.json out/design-proof.mp4");
const propsPath=relative(root,resolve(root,propsArg)),out=resolve(root,outArg);
if(!/^stories\/[a-z0-9-]+\.json$/.test(propsPath)||!out.startsWith(resolve(root,"out")+"/")||!out.endsWith(".mp4"))throw Error("Use tracked story props and an out/ MP4");
if(git("status","--porcelain","--untracked-files=normal"))throw Error("Commit source before rendering; working tree must be clean");
git("ls-files","--error-unmatch",propsPath);
const s=json(propsPath);validateNativeStory(s);
const tokens=json("brand/tokens.json"),fonts=json("brand/fonts.json");
function hasGlyph(buf,cp){
 const u=o=>buf.readUInt16BE(o),l=o=>buf.readUInt32BE(o);let cmap=0;for(let i=0;i<u(4);i++){let p=12+16*i;if(buf.toString("ascii",p,p+4)==="cmap")cmap=l(p+8);}if(!cmap)throw Error("missing cmap");
 for(let i=0;i<u(cmap+2);i++){let p=cmap+4+i*8,base=cmap+l(p+4),fmt=u(base);if(fmt===12){let n=l(base+12);for(let j=0;j<n;j++){let q=base+16+j*12,a=l(q),b=l(q+4);if(cp>=a&&cp<=b&&l(q+8)+cp-a!==0)return true;}}else if(fmt===4&&cp<=65535){let n=u(base+6)/2,e=base+14,st=e+2*n+2,d=st+2*n,ra=d+2*n;for(let j=0;j<n;j++){if(cp<u(st+2*j)||cp>u(e+2*j))continue;let range=u(ra+2*j),g=range?u(ra+2*j+range+2*(cp-u(st+2*j))):cp;if(g&&((g+u(d+2*j))&65535))return true;}}}return false;
}
const fontRecords=fonts.map(f=>{let p="public/"+f.file;git("ls-files","--error-unmatch",p);let bytes=readFileSync(resolve(root,p));let blob=hash(Buffer.concat([Buffer.from("blob "+bytes.length+"\0"),bytes]),"sha1");if(blob!==f.gitBlob)throw Error("font bytes differ: "+p);return {...f,sha256:hash(bytes)}});
const check=(role,block)=>{if(!block)return;let r=tokens.typography.roles[role],font=fontRecords.find(f=>f.family===r.family&&f.weight===r.weight&&f.style===r.style);if(!font)throw Error("missing role font: "+role);let bytes=readFileSync(resolve(root,"public",font.file));for(const line of block.lines)for(const {ch} of lineGlyphs(line))if(ch.trim()&&!hasGlyph(bytes,ch.codePointAt(0)))throw Error("missing glyph "+ch+" in "+font.file)};
check("header",{lines:[[{text:s.category}]]});check("openingHeadline",s.headline);for(const b of s.beats){check("topic",b.topic);check("topicSubtext",b.subtext);check("bottomText",b.bottom);check("directQuote",b.quote);check("quoteAttribution",b.attribution);}
const assetRecords=[];
if(s.heroes.some(h=>h.kind==="custom"&&h.module==="belgium-map")){
  for(const p of ["assets/belgium/geography.json","assets/belgium/provenance.json","stories/gw-002-belgium-data-centre.sources.json"]){git("ls-files","--error-unmatch",p);const bytes=readFileSync(resolve(root,p));assetRecords.push({path:p,sha256:hash(bytes)});}
  check("secondaryLabel",{lines:[[{text:"FRANCE NETHERLANDS GERMANY UK Charleroi"}]]});
}
let prev=-1;const frames=s.durationSeconds*60;for(let f=0;f<frames;f++){let p=beatsFor(s,f);if(p.progress<prev||p.heroProgress<0||p.heroProgress>1||s.heroes.filter(h=>h.id===p.beat.heroId).length!==1)throw Error("frame model regression at "+f);prev=p.progress;}
let audio=null;if(s.audioPath){const file=resolve(root,"public",s.audioPath);audio={path:s.audioPath,sha256:hash(readFileSync(file))};}
const deps=JSON.parse(run("npm",["ls","--all","--json"]));
run("npm",["run","validate"]);run("npm",["run","typecheck"]);
mkdirSync(dirname(out),{recursive:true});
const framesDir=mkdtempSync(resolve(root,"out/native-frames-"));
const cli=resolve(root,"node_modules/.bin/remotion"),args=["render","NativeShort",framesDir,"--props="+propsPath,"--sequence","--image-format=png"];
const render=spawnSync(cli,args,{cwd:root,stdio:"inherit"});if(render.status!==0)throw Error("native render failed");
const pngs=readdirSync(framesDir).filter(p=>p.endsWith(".png")).map(p=>({p,n:Number(p.match(/(\d+)\.png$/)?.[1])})).sort((a,b)=>a.n-b.n);
if(pngs.length!==frames||pngs.some((p,i)=>!Number.isInteger(p.n)||p.n!==pngs[0].n+i))throw Error("missing or misordered PNG frames");
const sequenceDir=resolve(framesDir,"ordered");mkdirSync(sequenceDir);
for(let i=0;i<pngs.length;i++){const src=resolve(framesDir,pngs[i].p),bytes=readFileSync(src);if(bytes.readUInt32BE(16)!==1080||bytes.readUInt32BE(20)!==1920)throw Error("PNG dimensions differ at "+i);linkSync(src,resolve(sequenceDir,String(i).padStart(6,"0")+".png"))}
const input=resolve(sequenceDir,"%06d.png"),vf="scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p";
const enc=["-v","error","-y","-framerate","60","-i",input];
if(s.audioPath){const af=resolve(root,"public",s.audioPath);const duration=Number(run("ffprobe",["-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",af]));if(!Number.isFinite(duration)||Math.abs(duration-s.durationSeconds)>.05)throw Error("mixed audio duration differs from video");enc.push("-i",af,"-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","192k")}else enc.push("-an");
enc.push("-vf",vf,"-c:v","libx264","-profile:v","high","-crf","14","-preset","slow","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-movflags","+faststart","-frames:v",String(frames),"-t",String(s.durationSeconds),out);
run("ffmpeg",enc);
const probe=JSON.parse(run("ffprobe",["-v","error","-count_frames","-show_streams","-show_format","-of","json",out]));const v=probe.streams.find(x=>x.codec_type==="video");if(!v||v.width!==1080||v.height!==1920||v.avg_frame_rate!=="60/1"||Number(v.nb_read_frames)!==frames||v.codec_name!=="h264"||v.profile!=="High"||v.pix_fmt!=="yuv420p"||v.color_space!=="bt709")throw Error("export metadata mismatch");if(s.audioPath&&!probe.streams.some(x=>x.codec_type==="audio"))throw Error("audio missing");
run("ffmpeg",["-v","error","-xerror","-i",out,"-f","null","-"]);
const mp4=readFileSync(out);let pos=0,moov=-1,mdat=-1;while(pos+8<=mp4.length){let size=mp4.readUInt32BE(pos);const type=mp4.toString("ascii",pos+4,pos+8);if(type==="moov")moov=pos;if(type==="mdat")mdat=pos;if(size===1){size=Number(mp4.readBigUInt64BE(pos+8));}if(size<8)break;pos+=size;}if(moov<0||mdat<0||moov>mdat)throw Error("MP4 faststart metadata missing");
const stat=relative(root,resolve(framesDir,"psnr.log")).replaceAll("\\","/");
run("ffmpeg",["-v","error","-framerate","60","-i",input,"-i",out,"-filter_complex","[0:v]"+vf+"[reference];[1:v][reference]psnr=stats_file="+stat,"-an","-f","null","-"]);
const stats=readFileSync(resolve(root,stat),"utf8").trim().split("\n");if(stats.length!==frames)throw Error("PSNR coverage mismatch");
const values=stats.map(l=>Number(l.match(/psnr_avg:([\d.]+|inf)/)?.[1]?.replace("inf","Infinity")));
if(values.some(v=>Number.isNaN(v)||v<32))throw Error("compression quality regression (PSNR below 32 dB); inspect PNG and encoded frames");
const minPSNR=Math.min(...values);
const report={storyId:s.storyId,sourceCommit:git("rev-parse","HEAD"),propsPath,propsSha256:hash(readFileSync(resolve(root,propsPath))),fontRecords,assetRecords,audio,dependencies:deps,node:process.version,renderCommand:[cli,...args],encodeCommand:["ffmpeg",...enc],losslessFrames:framesDir,compressionQA:{frames:stats.length,minPSNR:Number.isFinite(minPSNR)?minPSNR:"infinite",thresholdDb:32,metric:"YUV420 reference PSNR, not a visual approval"},outputSha256:hash(readFileSync(out)),frameModelChecked:frames,decodedFrames:Number(v.nb_read_frames),probe,visualInspection:"PENDING: inspect actual encoded frames, transition intervals, gradient and text edges; no owner approval implied"};
writeFileSync(out+".qa.json",JSON.stringify(report,null,2)+"\n");console.log("Technical checks passed; visual review remains mandatory: "+out+".qa.json");
