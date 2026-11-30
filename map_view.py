"""Mô hình 3D Đồng bằng sông Cửu Long – Smooth Cartoon 3D."""
import json
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from data import ROOT

STAT_COLS = ["yield_ta_ha", "production_t", "yield_anomaly", "worst_anomaly", "neg_share",
             "rain_anom_pct", "temp_anom_c", "risk_score"]

HTML = r"""<style>
html,body{margin:0;overflow:hidden;font-family:'Segoe UI',system-ui,sans-serif;background:#93c5fd}
#c{position:absolute;inset:0}
#prov-badge{position:absolute;pointer-events:none;display:none;background:#fffffffa;color:#14532d;padding:7px 16px;border-radius:20px;box-shadow:0 8px 24px rgba(0,0,0,0.16);font-size:13.5px;font-weight:700;z-index:5;border:2px solid #22c55e;transform:translate(-50%,-100%);margin-top:-14px;backdrop-filter:blur(6px)}
#card{position:absolute;top:10px;right:10px;width:250px;max-height:calc(100% - 60px);overflow:auto;background:#fffffffa;border-radius:20px;border:3px solid #f59e0b;box-shadow:0 12px 30px rgba(0,0,0,0.18);padding:10px 14px;display:none;z-index:6;font-size:12.5px;line-height:1.55;color:#292524;backdrop-filter:blur(8px)}
#card h3{margin:0 0 2px;font-size:20px;color:#b45309} #card small{color:#78716c} #card table{width:100%;margin-top:8px;border-collapse:collapse}
#card td{padding:3px 0;border-bottom:1px dashed #fde68a} #card td+td{text-align:right;font-weight:700;color:#15803d}
#x{position:absolute;top:8px;right:12px;cursor:pointer;font-size:18px;color:#78716c} #x:hover{color:#ef4444}
#hint{position:absolute;left:10px;bottom:8px;max-width:55%;background:#ffffffeb;border-radius:14px;padding:6px 14px;font-size:12px;color:#1e3a1e;z-index:4;box-shadow:0 4px 14px rgba(0,0,0,0.10);border:1px solid #bbf7d0;backdrop-filter:blur(4px)}
#note-badge{position:absolute;right:10px;bottom:8px;max-width:42%;background:#fffbebf0;border-radius:14px;padding:6px 14px;font-size:11.5px;font-weight:600;color:#92400e;z-index:4;box-shadow:0 4px 14px rgba(0,0,0,0.10);border:1.5px solid #fcd34d;backdrop-filter:blur(4px)}
.npc-bubble{position:absolute;pointer-events:none;display:none;z-index:7;background:#fffffffa;border:2px solid #f59e0b;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,0.16);padding:6px 11px;max-width:255px;font-size:11.5px;color:#292524;line-height:1.35;transform:translate(-50%,-100%);margin-top:-10px}
.npc-bubble:after{content:'';position:absolute;bottom:-7px;left:50%;transform:translateX(-50%);border-width:7px 7px 0;border-style:solid;border-color:#f59e0b transparent;display:block;width:0}
.npc-bubble .bh{font-weight:700;color:#b45309;font-size:11.5px;margin-bottom:2px}
.npc-bubble .ba{font-size:10.5px;font-weight:600;color:#0284c7;margin-bottom:2px}
.npc-bubble .bq{color:#44403c}
#stork-alert{position:absolute;top:14px;left:50%;transform:translateX(-50%);background:#fffffffa;border:2px solid #0284c7;border-radius:20px;box-shadow:0 6px 20px rgba(0,0,0,0.14);padding:6px 18px;font-size:13px;font-weight:700;color:#0284c7;display:none;z-index:6;pointer-events:none}
#tools{position:absolute;top:10px;left:10px;z-index:6;display:flex;gap:6px;flex-wrap:wrap;max-width:60%}
#tools button{border:2px solid #f59e0b;background:#fffffff2;color:#92400e;font-weight:700;font-size:12.5px;border-radius:14px;padding:5px 11px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.12)}
#tools button:hover{background:#fef3c7} #tools button.on{background:#f59e0b;color:#fff}
#lens{position:absolute;display:none;width:96px;height:96px;margin:-48px 0 0 -48px;border-radius:50%;border:4px solid #f59e0b;background:radial-gradient(circle,rgba(255,255,255,.28),rgba(255,255,255,0) 70%);box-shadow:0 0 0 2px #fff,0 6px 18px rgba(0,0,0,.3);pointer-events:none;z-index:5}
#lens:after{content:'';position:absolute;right:-16px;bottom:-14px;width:8px;height:26px;background:#92400e;border-radius:5px;transform:rotate(-45deg)}
.npc-bubble .bq:after{content:' (hình minh họa)';color:#a8a29e;font-size:10px}
</style>
<div id="c"></div><div id="prov-badge"></div>
<div id="b0" class="npc-bubble"><div class="bh"></div><div class="bq"></div></div>
<div id="stork-alert">🕊️ Đàn cò trắng tung cánh bay lên từ cánh đồng!</div>
<div id="hint">🖱️ Rê chuột: xem tỉnh &amp; câu chuyện nông dân · Bấm: số liệu tỉnh · Kéo: xoay · Cuộn: thu phóng</div>
<div id="note-badge">📌 Hình ảnh, nhân vật &amp; hoạt động chỉ mang tính minh họa · Phần trên mặt đất là hư cấu</div>
<div id="tools"><button id="t-mag" title="Kính lúp: bấm vào bản đồ để phóng to nhanh">🔍 Kính lúp</button><button id="t-tour" title="Bay tới từng hoạt động văn hóa">🎬 Xem hoạt động</button><button id="t-in" title="Phóng to">＋</button><button id="t-out" title="Thu nhỏ">－</button><button id="t-home" title="Về toàn cảnh">🏠</button></div>
<div id="lens"></div>
<div id="card"><span id="x">✕</span><div id="cb"></div></div>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const GEO=__GEO__, RIV=__RIV__, TITLE=__TITLE__;
__LIB__

/* ---------- DỮ LIỆU & HẰNG SỐ TỈ LỆ ĐỒNG BỘ ---------- */
const EXAG = 0.78;
const F=buildField(GEO,RIV), N=NX*NY;

// NPC trên sông có chiều cao thực tế ~4.55 đơn vị -> thu nhỏ toàn bộ chi tiết trên bờ theo đúng tỉ lệ này
const RIVER_NPC_HEIGHT = 6.5;
const SHORE_NPC_BASE_H = 1.04;
const OLD_SHORE_NPC_SCALE = 11.4;
const SHORE_NPC_SCALE = RIVER_NPC_HEIGHT / SHORE_NPC_BASE_H; // ~4.375 (bằng đúng NPC trên sông)
const SCALE_RATIO = SHORE_NPC_SCALE / OLD_SHORE_NPC_SCALE;   // ~0.384

const WORLD_SCALE = {
  ratio:      SCALE_RATIO,
  shoreNpc:   SHORE_NPC_SCALE,
  cottage:    9.2 * SCALE_RATIO,
  warehouse:  9.4 * SCALE_RATIO,
  riceH:      1.85 * SCALE_RATIO,
  riceW:      SCALE_RATIO,
  plowRice:   1.9 * SCALE_RATIO,
  tractor:    10.2 * SCALE_RATIO,
  stork:      7.6 * SCALE_RATIO,
  ferry:      6.8,
  boat:       7.2,
  fish:       5.4
};

const U={
  uTime:{value:0},
  uStage:{value:.90},
  uLift:{value:new Float32Array(16)},
  uHov:{value:-1},
  uExag:{value:EXAG},
  uShowRice:{value:1.0},
  uYield:{value:new Float32Array(16).fill(1)},
  uCamPos:{value:new THREE.Vector3()},
  uSunDir:{value:new THREE.Vector3(-0.42, 0.82, 0.38).normalize()}
};
const data={}; GEO.features.forEach(f=>data[f.properties.province]=f.properties);
{const ys=GEO.features.map(f=>f.properties.yield_ta_ha),v=ys.filter(y=>y!=null),m=v.reduce((a,b)=>a+b,0)/(v.length||1);
 ys.forEach((y,i)=>U.uYield.value[i]=y==null?1:Math.min(1.2,Math.max(.8,y/m)))}
const lin=c=>c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4);

const STAGE=`vec3 stageCol(float s){
  vec3 c0=vec3(.24,.78,.14);
  vec3 c1=vec3(.07,.54,.12);
  vec3 c2=vec3(.72,.74,.06);
  vec3 c3=vec3(.92,.62,.02);
  vec3 c4=vec3(.84,.46,.01);
  if(s<.25) return mix(c0,c1,s/.25);
  if(s<.50) return mix(c1,c2,(s-.25)/.25);
  if(s<.78) return mix(c2,c3,(s-.50)/.28);
  return mix(c3,c4,(s-.78)/.22);
}`;

/* ---------- CẢNH, CAMERA, BẦU TRỜI & HẬU KỲ ---------- */
const box=document.getElementById('c'), provBadge=document.getElementById('prov-badge'), card=document.getElementById('card');
const bubbleEl=document.getElementById('b0');
const storkAlert=document.getElementById('stork-alert');

const scene=new THREE.Scene();
scene.fog=new THREE.FogExp2('#bae6fd', 0.00022);

const cam=new THREE.PerspectiveCamera(34,1,.5,7500);
const ren=new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
ren.setPixelRatio(Math.min(devicePixelRatio,2));
ren.shadowMap.enabled=true;
ren.shadowMap.type=THREE.PCFSoftShadowMap;
ren.toneMapping=THREE.ACESFilmicToneMapping;
ren.toneMappingExposure=1.08;
box.appendChild(ren.domElement);

{
  const skyGeo=new THREE.SphereGeometry(3500, 32, 24);
  const skyMat=new THREE.ShaderMaterial({
    side:THREE.BackSide, depthWrite:false,
    uniforms:{uSunDir:U.uSunDir},
    vertexShader:`varying vec3 vDir; void main(){vDir=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform vec3 uSunDir; varying vec3 vDir;
      void main(){
        float h=clamp(vDir.y, 0.0, 1.0);
        vec3 horizon=vec3(0.95, 0.96, 0.88);
        vec3 midSky =vec3(0.42, 0.80, 0.99);
        vec3 topSky =vec3(0.10, 0.52, 0.92);
        vec3 col=mix(horizon, midSky, smoothstep(0.0, 0.22, h));
        col=mix(col, topSky, smoothstep(0.22, 0.80, h));
        float sunAmt=max(dot(vDir, uSunDir), 0.0);
        col+=vec3(1.0, 0.92, 0.65)*pow(sunAmt, 14.0)*0.30;
        col+=vec3(1.0, 0.98, 0.88)*smoothstep(0.996, 0.9995, sunAmt)*0.85;
        gl_FragColor=vec4(col, 1.0);
      }`
  });
  scene.add(new THREE.Mesh(skyGeo, skyMat));
}

scene.add(new THREE.HemisphereLight('#ffffff','#4ade80',1.22));
const sun=new THREE.DirectionalLight('#fffbeb',2.35);
sun.position.set(-200, 340, 185);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.near=30; sun.shadow.camera.far=980;
const dCam=360;
sun.shadow.camera.left=-dCam; sun.shadow.camera.right=dCam;
sun.shadow.camera.top=dCam; sun.shadow.camera.bottom=-dCam;
sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.03;
scene.add(sun);

const fillLight=new THREE.DirectionalLight('#7dd3fc',0.82);
fillLight.position.set(200, 140, -170);
scene.add(fillLight);

const composer=new EffectComposer(ren);
composer.addPass(new RenderPass(scene, cam));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(800, 600), 0.10, 0.60, 0.92));
composer.addPass(new ShaderPass({
  uniforms:{tDiffuse:{value:null}},
  vertexShader:`varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform sampler2D tDiffuse; varying vec2 vUv;
    void main(){
      vec4 tex=texture2D(tDiffuse, vUv);
      float vig=smoothstep(0.88, 0.35, length(vUv-0.5));
      tex.rgb=mix(tex.rgb*vec3(0.92,0.94,0.97), tex.rgb, vig);
      gl_FragColor=tex;
    }`
}));
composer.addPass(new OutputPass());

const matCache=new Map();
function toonMat(hex, opts={}){
  const key=hex+'_'+JSON.stringify(opts);
  if(matCache.has(key)) return matCache.get(key);
  const m=new THREE.MeshStandardMaterial({
    color:hex, roughness:opts.roughness ?? 0.68, metalness:opts.metalness ?? 0.02, side:opts.side ?? THREE.FrontSide
  });
  matCache.set(key,m);
  return m;
}
function enableShadows(obj){
  obj.traverse(ch=>{if(ch.isMesh){ch.castShadow=true; ch.receiveShadow=true;}});
  return obj;
}

const world=new THREE.Group(); world.scale.y=EXAG; scene.add(world);
const propsGroup=new THREE.Group(); scene.add(propsGroup);

const lift=new Float32Array(16), tgt=new Float32Array(16);
function cellAt(x,z){const i=Math.round((LON0+x/(COS*K)-REG.lon0)/REG.cell), j=Math.round((LAT0-z/K-REG.lat0)/REG.cell); return (i<0||j<0||i>=NX||j>=NY)?-1:j*NX+i}

function getGroundY(x,z){
  const k=cellAt(x,z);
  const pid=(k>=0&&F.pid[k]<13)?F.pid[k]:15;
  return (sampleXZ(F.H,x,z)+lift[pid])*EXAG;
}

function getWaterSurfaceY(x,z){
  const k=cellAt(x,z);
  const pid=(k>=0&&F.pid[k]<13)?F.pid[k]:15;
  const lon=LON0+x/(COS*K), lat=LAT0-z/K;
  const s=sampleXZ(F.sd,x,z);
  const groundH=sampleXZ(F.H,x,z);
  const surfH=Math.max(waterLevel(lon,lat,s)+0.045, groundH+0.065);
  return (surfH + lift[pid]) * EXAG;
}

function getHouseAnchorY(x,z, radius=6.4){
  let yCenter = getGroundY(x,z);
  let yMin = yCenter, yMax = yCenter;
  for(let a=0; a<16; a++){
    const ang=(a/16)*Math.PI*2;
    const gy=getGroundY(x+Math.cos(ang)*radius, z+Math.sin(ang)*radius);
    if(gy < yMin) yMin = gy;
    if(gy > yMax) yMax = gy;
  }
  return mix(yMin, yMax, 0.35);
}

function isSafeDryLand(x,z, minRiverDist=0.038){
  const sd=sampleXZ(F.sd,x,z);
  const rd=sampleXZ(F.rd,x,z);
  const k=cellAt(x,z);
  return k>=0 && F.pid[k]<13 && sd>0.045 && rd>minRiverDist;
}

function findSafeDrySpot(lon, lat, placedList=[], minHouseGap=14.0, provIdx=null){
  const x0=wx(lon), z0=wz(lat);
  const inProv=(x,z)=>{ if(provIdx==null) return true; const k=cellAt(x,z); return k>=0 && F.pid[k]===provIdx; };
  const passes=[
    {r:6.5, rc:0.055, rr:0.045, strict:true,  gap:minHouseGap},
    {r:5.0, rc:0.045, rr:0.036, strict:true,  gap:minHouseGap*0.85},
    {r:3.5, rc:0.032, rr:0.026, strict:true,  gap:minHouseGap*0.7},
    {r:2.5, rc:0.022, rr:0.018, strict:false, gap:minHouseGap*0.6}
  ];
  for(const P of passes){
    const ok=(x,z)=>{
      if(!isSafeDryLand(x,z,P.rc) || !inProv(x,z)) return false;
      for(let a=0; a<12; a++){
        const ang=(a/12)*Math.PI*2, px=x+Math.cos(ang)*P.r, pz=z+Math.sin(ang)*P.r;
        if(!isSafeDryLand(px,pz,P.rr)) return false;
        if(P.strict && !inProv(px,pz)) return false;
      }
      for(let i=0;i<placedList.length;i++) if(Math.hypot(x-placedList[i].x, z-placedList[i].z)<P.gap) return false;
      return true;
    };
    if(ok(x0,z0)) return {x:x0, z:z0};
    for(let rad=1.8; rad<=160; rad+=1.8){
      for(let a=0; a<24; a++){
        const ang=(a/24)*Math.PI*2, nx=x0+Math.cos(ang)*rad, nz=z0+Math.sin(ang)*rad;
        if(ok(nx,nz)) return {x:nx, z:nz};
      }
    }
  }
  return {x:x0, z:z0};
}

/* ---------- 1. ĐỊA HÌNH 13 TỈNH ĐBSCL ---------- */
const pos=new Float32Array(N*3), colA=new Float32Array(N*3), pidf=new Float32Array(N), sdf=new Float32Array(N);
for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){
  const k=j*NX+i;
  pos[3*k]=wx(REG.lon0+i*REG.cell); pos[3*k+1]=F.H[k]; pos[3*k+2]=wz(REG.lat0+j*REG.cell);
  pidf[k]=F.pid[k]; sdf[k]=F.sd[k];
  for(let q=0;q<3;q++)colA[3*k+q]=lin(F.col[3*k+q]);
}
const idxAll=[];
for(let j=0;j<NY-1;j++)for(let i=0;i<NX-1;i++){
  const a=j*NX+i,b=a+1,c=a+NX,d=c+1;
  idxAll.push(a,b,c,b,d,c);
}
const tg=new THREE.BufferGeometry();
tg.setAttribute('position',new THREE.BufferAttribute(pos,3));
tg.setAttribute('color',new THREE.BufferAttribute(colA,3));
tg.setAttribute('pidf',new THREE.BufferAttribute(pidf,1));
tg.setAttribute('sdf',new THREE.BufferAttribute(sdf,1));
tg.setAttribute('pad',new THREE.BufferAttribute(F.pad,2));
tg.setIndex(idxAll); tg.computeVertexNormals();

const tMat=new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.78, metalness:0.0});
tMat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,{uLift:U.uLift,uHov:U.uHov,uStage:U.uStage,uShowRice:U.uShowRice});
  sh.vertexShader=sh.vertexShader
   .replace('#include <common>','#include <common>\nattribute float pidf; attribute float sdf; attribute vec2 pad; uniform float uLift[16]; uniform float uHov; varying vec2 vPad; varying float vHi; varying float vPid; varying float vSd; varying vec3 vWPos;')
   .replace('#include <begin_vertex>','#include <begin_vertex>\nint pidI=int(pidf+.5); transformed.y+=uLift[pidI]; vPad=pad; vHi=1.-step(.5,abs(pidf-uHov)); vPid=pidf; vSd=sdf; vWPos=transformed;');
  sh.fragmentShader=sh.fragmentShader
   .replace('#include <common>','#include <common>\nvarying vec2 vPad; varying float vHi; varying float vPid; varying float vSd; varying vec3 vWPos; uniform float uStage; uniform float uShowRice;\n'+STAGE)
   .replace('#include <color_fragment>','#include <color_fragment>\n'
     +'vec2 grid=abs(fract(vWPos.xz*0.32)-0.5);\n'
     +'float bund=smoothstep(0.46,0.495,max(grid.x,grid.y))*vPad.x;\n'
     +'float patchTone=fract(vPad.y*5.7);\n'
     +'vec3 cleanPaddy=mix(vec3(0.10,0.52,0.12),vec3(0.22,0.68,0.18),patchTone);\n'
     +'vec3 pc=pow(stageCol(clamp(uStage+(vPad.y-.5)*.22,0.,1.))*(.88+.22*fract(vPad.y*7.3)),vec3(2.2));\n'
     +'vec3 fieldCol=mix(cleanPaddy,pc,uShowRice*0.92);\n'
     +'fieldCol=mix(fieldCol,vec3(0.32,0.20,0.08),bund*0.58);\n'
     +'diffuseColor.rgb=mix(diffuseColor.rgb,fieldCol,vPad.x);\n'
     +'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.96,.48),vHi*.25);\n');
};
const terrainMesh=new THREE.Mesh(tg,tMat); terrainMesh.receiveShadow=true; world.add(terrainMesh);

/* ---------- KHỐI BÁNH ĐẤT BO TRÒN DÀY DẶN ---------- */
{
  const X0=wx(REG.lon0), X1=wx(REG.lon1), Z0=wz(REG.lat1), Z1=wz(REG.lat0), BOT=-24.0;
  const wp=[], wc=[], wi=[], ring=[];
  for(let i=0;i<NX-1;i++) ring.push({i, j:NY-1, x:wx(REG.lon0+i*REG.cell), z:Z0});
  for(let j=NY-1;j>0;j--) ring.push({i:NX-1, j, x:X1, z:wz(REG.lat0+j*REG.cell)});
  for(let i=NX-1;i>0;i--) ring.push({i, j:0, x:wx(REG.lon0+i*REG.cell), z:Z1});
  for(let j=0;j<NY-1;j++) ring.push({i:0, j, x:X0, z:wz(REG.lat0+j*REG.cell)});

  const cx=(X0+X1)*0.5, cz=(Z0+Z1)*0.5, rx=(X1-X0)*0.5, rz=(Z1-Z0)*0.5;
  const bevelCorner=(x,z)=>{
    const nx=(x-cx)/rx, nz=(z-cz)/rz, p=14.0;
    const f=Math.min(1.0, 1.0/Math.pow(Math.pow(Math.abs(nx),p)+Math.pow(Math.abs(nz),p), 1.0/p));
    return [cx+(x-cx)*f, cz+(z-cz)*f];
  };
  const layers=[
    {dy: 0.00, out: 0.00, col:[0.22, 0.72, 0.18]},
    {dy:-0.35, out: 1.05, col:[0.28, 0.76, 0.22]},
    {dy:-1.20, out: 1.40, col:[0.56, 0.31, 0.12]},
    {dy:-4.20, out: 1.40, col:[0.76, 0.45, 0.20]},
    {dy:-10.5, out: 1.25, col:[0.55, 0.31, 0.15]},
    {dy:-18.0, out: 1.05, col:[0.36, 0.21, 0.11]},
    {dy: BOT,  out: 0.65, col:[0.18, 0.11, 0.07]}
  ];
  const M=ring.length;
  for(let idx=0; idx<=M; idx++){
    const pt=ring[idx%M], [bx, bz]=bevelCorner(pt.x, pt.z);
    const vx=bx-cx, vz=bz-cz, vl=Math.hypot(vx,vz)||1, nx=vx/vl, nz=vz/vl, topH=F.H[pt.j*NX+pt.i];
    layers.forEach((ly, li)=>{
      wp.push(bx + nx*ly.out, (li===layers.length-1)?ly.dy:(topH+ly.dy), bz + nz*ly.out);
      wc.push(...ly.col);
    });
  }
  const L=layers.length;
  for(let idx=0; idx<M; idx++) for(let li=0; li<L-1; li++){
    const a=idx*L+li, b=(idx+1)*L+li, c=a+1, d=b+1; wi.push(a,c,b, b,c,d);
  }
  const botStart=wp.length/3; wp.push(cx, BOT, cz); wc.push(0.16, 0.10, 0.06);
  for(let idx=0; idx<=M; idx++){const a=idx*L+(L-1); wp.push(wp[3*a], BOT, wp[3*a+2]); wc.push(0.18, 0.11, 0.07);}
  for(let idx=0; idx<M; idx++) wi.push(botStart, botStart+1+idx+1, botStart+1+idx);

  const skirtGeo=new THREE.BufferGeometry();
  skirtGeo.setAttribute('position',new THREE.Float32BufferAttribute(wp,3));
  skirtGeo.setAttribute('color',new THREE.Float32BufferAttribute(wc,3));
  skirtGeo.setIndex(wi); skirtGeo.computeVertexNormals();
  world.add(new THREE.Mesh(skirtGeo,new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.80, metalness:0.0, side:THREE.DoubleSide})));
}

/* ---------- MẶT BIỂN MƯỢT MÀ ---------- */
{
  const sPos=new Float32Array(N*3), sDep=new Float32Array(N), sSd=new Float32Array(N);
  for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){
    const k=j*NX+i;
    sPos[3*k]=wx(REG.lon0+i*REG.cell); sPos[3*k+1]=0.015; sPos[3*k+2]=wz(REG.lat0+j*REG.cell);
    sDep[k]=F.dep[k]; sSd[k]=F.sd[k];
  }
  const seaGeo=new THREE.BufferGeometry();
  seaGeo.setAttribute('position',new THREE.BufferAttribute(sPos,3));
  seaGeo.setAttribute('aDep',new THREE.BufferAttribute(sDep,1));
  seaGeo.setAttribute('aSd',new THREE.BufferAttribute(sSd,1));
  seaGeo.setIndex(idxAll);

  const seaMat=new THREE.ShaderMaterial({
    transparent:true, depthWrite:false,
    uniforms:{uTime:U.uTime},
    vertexShader:`attribute float aDep; attribute float aSd; varying float vDep; varying float vSd; varying vec3 vWPos;
      void main(){vDep=aDep; vSd=aSd; vec4 wp=modelMatrix*vec4(position,1.0); vWPos=wp.xyz; gl_Position=projectionMatrix*viewMatrix*wp;}`,
    fragmentShader:`uniform float uTime; varying float vDep; varying float vSd; varying vec3 vWPos;
      void main(){
        if(vSd > 0.015) discard;
        float shore=smoothstep(-0.015, 0.015, vSd);
        vec3 shallowCol=vec3(0.08, 0.80, 0.92);
        vec3 midCol    =vec3(0.02, 0.52, 0.86);
        vec3 deepCol   =vec3(0.01, 0.30, 0.68);
        vec3 col=mix(shallowCol, midCol, smoothstep(0.0, 0.8, vDep));
        col=mix(col, deepCol, smoothstep(0.8, 2.6, vDep));

        float warp = sin(vWPos.x*0.05 + vWPos.z*0.04)*2.4;
        float swell1 = sin(vWPos.z*0.18 + vWPos.x*0.11 + warp - uTime*1.35);
        float swell2 = sin(vWPos.z*0.32 - vWPos.x*0.14 - warp*0.6 - uTime*1.05);
        float waveBand = smoothstep(0.35, 0.92, swell1*0.65 + swell2*0.35);
        col += vec3(0.06, 0.14, 0.18) * waveBand;
        col += vec3(0.18, 0.24, 0.26) * smoothstep(0.82, 0.98, swell1) * (1.0 - shore) * 0.45;

        float distCoast=max(0.0, -vSd);
        float foamWave=sin(distCoast*85.0 - uTime*2.4 + warp*0.5);
        float foamBand=(1.0-smoothstep(0.0, 0.055, distCoast))*smoothstep(0.20, 0.88, foamWave);
        float edgeFoam=1.0-smoothstep(0.0, 0.014, distCoast);
        col=mix(col, vec3(1.0), clamp(foamBand*0.65 + edgeFoam*0.85, 0.0, 1.0));

        gl_FragColor=vec4(col, mix(0.95, 0.25, shore));
      }`
  });
  const seaMesh=new THREE.Mesh(seaGeo, seaMat); seaMesh.renderOrder=2; world.add(seaMesh);
}

/* ---------- SÔNG MÊ KÔNG ---------- */
const riverMat=new THREE.ShaderMaterial({
  transparent:true, depthWrite:false, side:THREE.DoubleSide,
  polygonOffset:true, polygonOffsetFactor:-4, polygonOffsetUnits:-4,
  uniforms:{uTime:U.uTime,uLift:U.uLift},
  vertexShader:`attribute float aA; attribute vec4 aP; attribute vec4 aW; varying vec2 vUv; varying float vA; varying float vCrest;
    uniform float uTime; uniform float uLift[16];
    void main(){
      vUv = uv;
      vA = aA;
      float side = abs(uv.x - 0.5) * 2.0;
      float midMask = 1.0 - side * side;
      float phase1 = uv.y * 0.30 - side * 0.30 - uTime * 1.1;
      float phase2 = uv.y * 0.55 - side * 0.20 - uTime * 1.4;
      float crest = (sin(phase1 * 3.14159) * 0.65 + sin(phase2 * 3.14159) * 0.35);
      vCrest = crest * midMask;
      vec3 pos = position;
      pos.y += max(0.0, vCrest) * 0.025 * aA;
      pos.y += aW.x*uLift[int(aP.x+.5)] + aW.y*uLift[int(aP.y+.5)] + aW.z*uLift[int(aP.z+.5)] + aW.w*uLift[int(aP.w+.5)];
      gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
    }`,
  fragmentShader:`uniform float uTime; varying vec2 vUv; varying float vA; varying float vCrest;
    void main(){
      float side = abs(vUv.x - 0.5) * 2.0;
      vec3 bankWater = vec3(.14, .82, .94);
      vec3 midWater  = vec3(.02, .45, .86);
      vec3 crestCol  = vec3(.65, .96, 1.00);
      vec3 foamCol   = vec3(.98, 1.00, 1.00);

      vec3 c = mix(midWater, bankWater, smoothstep(.18, .92, side));
      float waveHighlight = smoothstep(0.0, 1.0, vCrest);
      c = mix(c, crestCol, waveHighlight * 0.16);

      float shoreLine = smoothstep(0.76, 0.90, side) * (1.0 - smoothstep(0.90, 0.99, side));
      float shorePulse = 0.8 + 0.2 * sin(vUv.y * 0.5 - uTime * 1.2);
      c = mix(c, foamCol, shoreLine * shorePulse * 0.30);

      float edgeAlpha = 1.0 - smoothstep(0.62, 1.0, side);
      gl_FragColor = vec4(c, vA * edgeAlpha * 0.98);
    }`
});

function addLiftAttrs(g,P){
  const n=P.length/3, aP=new Float32Array(n*4), aW=new Float32Array(n*4);
  for(let v=0;v<n;v++){
    const lon=LON0+P[3*v]/(COS*K), lat=LAT0-P[3*v+2]/K;
    const fx=clamp((lon-REG.lon0)/REG.cell,0,NX-1.001), fy=clamp((lat-REG.lat0)/REG.cell,0,NY-1.001), i=Math.floor(fx), j=Math.floor(fy), u=fx-i, w=fy-j, k=j*NX+i;
    const ks=[k,k+1,k+NX,k+NX+1], ws=[(1-u)*(1-w),u*(1-w),(1-u)*w,u*w];
    for(let q=0;q<4;q++){const p=F.pid[ks[q]]; aP[4*v+q]=p<13?p:15; aW[4*v+q]=ws[q]}
  }
  g.setAttribute('aP',new THREE.BufferAttribute(aP,4)); g.setAttribute('aW',new THREE.BufferAttribute(aW,4));
}
const riverGroup=new THREE.Group(); world.add(riverGroup);
F.smoothRivers.forEach(f=>{
  const r=buildRibbon(f,F), g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(r.pos,3)); g.setAttribute('uv',new THREE.BufferAttribute(r.uv,2));
  g.setAttribute('aA',new THREE.BufferAttribute(r.al,1)); g.setIndex(new THREE.BufferAttribute(r.idx,1)); addLiftAttrs(g,r.pos);
  const m=new THREE.Mesh(g,riverMat); m.renderOrder=3; m.frustumCulled=false; riverGroup.add(m);
});

const bGroups=borderLines(GEO,F).map(a=>{
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(a,3));
  const l=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:'#fef08a',transparent:true,opacity:.85}));
  l.frustumCulled=false; const grp=new THREE.Group(); grp.add(l); world.add(grp); return grp;
});

// Vẽ ranh giới quốc gia Việt Nam – Campuchia
if (typeof countryBorderLines === 'function') {
  const cbSegs = countryBorderLines(F);
  if (cbSegs.length > 0) {
    const cbGeo = new THREE.BufferGeometry();
    cbGeo.setAttribute('position', new THREE.BufferAttribute(cbSegs, 3));
    const cbLine = new THREE.LineSegments(cbGeo, new THREE.LineBasicMaterial({color:'#ef4444', transparent:true, opacity:0.95}));
    cbLine.frustumCulled = false;
    cbLine.renderOrder = 5;
    world.add(cbLine);
  }
}

/* ---------- ĐỊA ĐIỂM NHÀ: MỖI TỈNH ĐÚNG 1 NGÔI NHÀ (13 TỈNH = 13 NHÀ) ---------- */
const PROVINCE_SEED_HINTS = {
  'Cần Thơ':    {lon:105.62, lat:10.06, rot: 0.45, style:'cottage'},
  'Đồng Tháp':  {lon:105.54, lat:10.52, rot:-0.35, style:'cottage'},
  'An Giang':   {lon:105.16, lat:10.48, rot: 0.70, style:'cottage'},
  'Tiền Giang': {lon:106.32, lat:10.46, rot:-0.55, style:'cottage'},
  'Kiên Giang': {lon:105.12, lat:9.95,  rot: 0.25, style:'cottage'},
  'Sóc Trăng':  {lon:105.82, lat:9.58,  rot:-0.40, style:'cottage'},
  'Long An':    {lon:106.15, lat:10.62, rot: 0.50, style:'cottage'},
  'Vĩnh Long':  {lon:105.98, lat:10.12, rot:-0.25, style:'cottage'},
  'Cà Mau':     {lon:105.15, lat:9.18,  rot: 0.30, style:'cottage'},
  'Bến Tre':    {lon:106.46, lat:10.16, rot: 0.40, style:'cottage'},
  'Hậu Giang':  {lon:105.58, lat:9.78,  rot:-0.45, style:'cottage'},
  'Trà Vinh':   {lon:106.26, lat:9.84,  rot: 0.35, style:'warehouse'},
  'Bạc Liêu':   {lon:105.62, lat:9.32,  rot:-0.30, style:'warehouse'}
};

function getProvinceCentroidLonLat(provIdx) {
  let sumLon = 0, sumLat = 0, cnt = 0;
  for (let j = 1; j < NY - 1; j++) {
    for (let i = 1; i < NX - 1; i++) {
      const k = j * NX + i;
      if (F.pid[k] === provIdx && F.sd[k] > 0.03) {
        sumLon += REG.lon0 + i * REG.cell;
        sumLat += REG.lat0 + j * REG.cell;
        cnt++;
      }
    }
  }
  return cnt > 0 ? {lon: sumLon / cnt, lat: sumLat / cnt} : {lon: 105.75, lat: 9.85};
}

const SAFE_HOUSES=[];
GEO.features.forEach((feat, pIdx) => {
  const provName = feat.properties.province;
  const hint = PROVINCE_SEED_HINTS[provName] || {
    ...getProvinceCentroidLonLat(pIdx),
    rot: (pIdx % 5 - 2) * 0.3,
    style: 'cottage'
  };
  const pt = findSafeDrySpot(hint.lon, hint.lat, SAFE_HOUSES, 14.0, pIdx);
  const label = (hint.style === 'warehouse' ? 'Kho lúa ' : 'Nhà lá ') + provName;
  SAFE_HOUSES.push({
    provIdx: pIdx,
    province: provName,
    name: label,
    style: hint.style,
    rot: hint.rot,
    x: pt.x,
    z: pt.z
  });
});

/* ---------- LÚA VÀNG ĐẬM (THU NHỎ THEO TỈ LỆ NPC) ---------- */
function createPuffyRiceGeometry() {
  const geom=new THREE.BufferGeometry(), pos=[], uvs=[], idx=[];
  const stalks=[
    {x:0,    z:0,     r0:0.095, r1:0.160, h:1.25, leanX:0.02,  leanZ:0.01},
    {x:0.15, z:0.09,  r0:0.080, r1:0.140, h:1.02, leanX:0.20,  leanZ:0.15},
    {x:-0.14,z:-0.09, r0:0.080, r1:0.140, h:1.00, leanX:-0.18, leanZ:-0.16}
  ];
  const SEGS=8, rings=5;
  stalks.forEach(st=>{
    const baseV=pos.length/3;
    for(let r=0;r<=rings;r++){
      const v=r/rings, curH=v*st.h;
      const headBulge=smooth(0.55, 0.88, v)*(1.0 - smooth(0.88, 1.0, v))*0.075;
      const curR=(st.r0*(1-v)+st.r1*(1-v*0.35))+headBulge;
      const curX=st.x+st.leanX*v*v, curZ=st.z+st.leanZ*v*v;
      for(let s=0;s<SEGS;s++){
        const ang=(s/SEGS)*Math.PI*2;
        pos.push(curX+Math.cos(ang)*curR, curH, curZ+Math.sin(ang)*curR);
        uvs.push(s/SEGS, v);
      }
    }
    for(let r=0;r<rings;r++) for(let s=0;s<SEGS;s++){
      const nxt=(s+1)%SEGS, a=baseV+r*SEGS+s, b=baseV+r*SEGS+nxt, c=baseV+(r+1)*SEGS+s, d=baseV+(r+1)*SEGS+nxt;
      idx.push(a,b,c, b,d,c);
    }
  });
  geom.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  geom.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));
  geom.setIndex(idx); geom.computeVertexNormals();
  return geom;
}

const RAW_RICE=buildRice(F,5);
const RICE={pos:[], rnd:[], n:0};
{
  const pArr=[], rArr=[];
  const houseBlockR = 19.0 * WORLD_SCALE.ratio;
  for(let i=0;i<RAW_RICE.n;i++){
    const rx=RAW_RICE.pos[3*i], ry=RAW_RICE.pos[3*i+1], rz=RAW_RICE.pos[3*i+2];
    let blocked=false;
    for(let z=0;z<SAFE_HOUSES.length;z++) if(Math.hypot(rx-SAFE_HOUSES[z].x, rz-SAFE_HOUSES[z].z)<houseBlockR){blocked=true; break;}
    if(!blocked){
      pArr.push(rx,ry,rz);
      rArr.push(RAW_RICE.rnd[4*i], RAW_RICE.rnd[4*i+1], RAW_RICE.rnd[4*i+2], RAW_RICE.rnd[4*i+3]);
    }
  }
  RICE.pos=new Float32Array(pArr); RICE.rnd=new Float32Array(rArr); RICE.n=pArr.length/3;
}

const riceU={
  uTime:U.uTime, uStage:U.uStage, uLift:U.uLift, uYield:U.uYield, uWind:{value:1},
  uInvExag:{value:1/EXAG}, uRiceH:{value:WORLD_SCALE.riceH}, uRiceW:{value:WORLD_SCALE.riceW},
  uPush:{value:0}, uMouse:{value:new THREE.Vector3(0,0,12.0)},
  uMouseDrag:{value:new THREE.Vector2(0,0)},
  uRip:{value:new THREE.Vector4(0,0,-99,0)},
  uCamPos:U.uCamPos
};

const riceMat=new THREE.ShaderMaterial({
  uniforms:riceU, side:THREE.DoubleSide,
  vertexShader:`uniform float uTime,uStage,uWind,uInvExag,uRiceH,uRiceW,uPush;
    uniform vec3 uMouse, uCamPos; uniform vec2 uMouseDrag; uniform vec4 uRip;
    uniform float uLift[16]; uniform float uYield[16];
    attribute vec3 iPos; attribute vec4 iRnd; varying vec3 vCol;\n`+STAGE+`
    void main(){
      int pid=int(iRnd.w+.5);
      vec2 base=iPos.xz;
      vec3 worldBase=vec3(base.x, (iPos.y+uLift[pid])*0.78, base.y);

      float camDist=distance(worldBase, uCamPos);
      float lodKeep=1.0 - smoothstep(560.0, 920.0, camDist)*0.5;
      if(iRnd.y > lodKeep){gl_Position=vec4(2.0, 2.0, 2.0, 0.0); return;}

      float stage=clamp(uStage+(iRnd.z-.5)*.22,0.,1.);
      float grow=mix(.65,1.32,smoothstep(0.,.45,stage));
      float hgt=uRiceH*(.90+.42*iRnd.y)*grow*uYield[pid];
      float ang=iRnd.x, c=cos(ang), s=sin(ang);
      vec3 p=position; float h=p.y;
      vec2 xz=vec2(c*p.x-s*p.z, s*p.x+c*p.z)*(1.05+.55*grow)*uRiceW;

      float ph=base.x*.32 + base.y*.28;
      float gust=0.68 + 0.32*sin(uTime*0.75 + base.x*0.05);
      float sway=uWind*gust*(sin(uTime*1.9+ph)*.45 + sin(uTime*3.2+ph*1.6)*.20)*.14;
      vec2 bend=vec2(sway, sway*.62);
      bend+=vec2(cos(ang*3.),sin(ang*3.))*smoothstep(.5,1.,stage)*.16;

      vec2 d=base-uMouse.xy; float dist=length(d);
      float f=(1.-smoothstep(0., uMouse.z, dist))*uPush;
      float rippleRing=sin(dist*1.2 - uTime*8.0)*exp(-dist*0.20)*uPush*0.28;
      vec2 dragClamped = clamp(uMouseDrag, vec2(-0.45), vec2(0.45));
      bend += dragClamped * f * 0.85;
      bend += normalize(d+vec2(1e-4))*(f*0.45 + rippleRing*0.18);

      float rt=uTime-uRip.z, wv=0.;
      if(rt>0.&&rt<3.5){float x=length(base-uRip.xy)-rt*16.0; wv=sin(x*1.0)*exp(-x*x*.10)*(1.-rt/3.5);}
      bend+=normalize(base-uRip.xy+vec2(1e-4))*wv*.32;

      float bendMag = length(bend);
      vec2 bendDir = bendMag > 1e-4 ? (bend / bendMag) : vec2(0.0);
      float tiltAngle = clamp(bendMag * h * 1.15, 0.0, 0.92);
      float arcH = h * hgt;
      vec2 off = bendDir * sin(tiltAngle) * arcH;
      float yy = cos(tiltAngle) * arcH * uInvExag;
      vec3 wp=vec3(base.x+xz.x+off.x, iPos.y+uLift[pid]+yy, base.y+xz.y+off.y);

      vec3 sc=stageCol(stage);
      vec3 col=mix(sc*.44, sc*1.05, smoothstep(0., .88, h));
      col*=.88+.22*iRnd.y;
      if(stage>.45 && h>.50){
        vec3 deepGold=mix(vec3(.92,.64,.02), vec3(.82,.45,.01), smoothstep(.72,1.,stage));
        col=mix(col, deepGold, smoothstep(.50,.88,h)*smoothstep(.45,.82,stage)*.95);
      }
      vec3 viewDir=normalize(uCamPos - vec3(wp.x, wp.y*0.78, wp.z));
      float rim=pow(1.0 - abs(dot(viewDir, vec3(0.0,1.0,0.0))), 2.2)*smoothstep(0.35, 0.9, h);
      col += vec3(0.18, 0.12, 0.01)*rim;
      col += f*.10;

      vCol=col; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(wp,1.);
    }`,
  fragmentShader:`varying vec3 vCol; void main(){gl_FragColor=vec4(vCol,1.);}`
});

const rg=new THREE.InstancedBufferGeometry();
rg.copy(createPuffyRiceGeometry());
rg.setAttribute('iPos',new THREE.InstancedBufferAttribute(RICE.pos,3));
rg.setAttribute('iRnd',new THREE.InstancedBufferAttribute(RICE.rnd,4));
rg.instanceCount=Math.floor(RICE.n*0.95);
const riceMesh=new THREE.Mesh(rg,riceMat); riceMesh.frustumCulled=false; world.add(riceMesh);

/* ---------- KIẾN TRÚC NHÀ LÁ & KHO LÚA (THU NHỎ THEO TỈ LỆ NPC) ---------- */
function createThatchedCottage() {
  const grp=new THREE.Group();
  const plinth=new THREE.Mesh(new THREE.CylinderGeometry(1.95, 2.35, 1.45, 24), toonMat(0x65a30d));
  plinth.position.y=-0.62; grp.add(plinth);

  const yard=new THREE.Mesh(new THREE.CylinderGeometry(1.85, 2.00, 0.16, 24), toonMat(0xd97706)); yard.position.y=0.06; grp.add(yard);
  const deck=new THREE.Mesh(new THREE.BoxGeometry(1.48, 0.24, 1.28), toonMat(0x78350f)); deck.position.y=0.16; grp.add(deck);
  const wall=new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.86, 0.96), toonMat(0xd97706)); wall.position.y=0.66; grp.add(wall);
  const postMat=toonMat(0x78350f);
  [[-0.58,-0.47],[0.58,-0.47],[-0.58,0.47],[0.58,0.47],[-0.58,0.62],[0.58,0.62]].forEach(([px,pz])=>{
    const post=new THREE.Mesh(new THREE.CylinderGeometry(0.048,0.055,0.90,10), postMat); post.position.set(px, 0.66, pz); grp.add(post);
  });
  const door=new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.60, 0.06), toonMat(0x451a03)); door.position.set(0, 0.54, 0.49); grp.add(door);
  const win=new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.26, 0.06), toonMat(0xfef08a)); win.position.set(0.38, 0.70, 0.49); grp.add(win);

  const thatchColors=[0xb45309, 0xd97706, 0xeab308];
  for(let tier=0; tier<3; tier++){
    const rBot = 1.08 - tier*0.24, hTier = 0.36;
    const roofGeo=new THREE.CylinderGeometry(rBot*0.42, rBot, hTier, 4); roofGeo.rotateY(Math.PI/4);
    const roof=new THREE.Mesh(roofGeo, toonMat(thatchColors[tier]));
    roof.scale.set(1.22, 1.0, 1.15); roof.position.set(0, 1.18 + tier*0.21, 0.04); grp.add(roof);
  }
  const ridge=new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.045,0.70,10), toonMat(0x713f12));
  ridge.rotation.z=Math.PI/2; ridge.position.set(0, 1.76, 0.04); grp.add(ridge);

  const porchRoof=new THREE.Mesh(new THREE.BoxGeometry(1.28, 0.08, 0.46), toonMat(0xca8a04));
  porchRoof.position.set(0, 1.02, 0.62); porchRoof.rotation.x=0.22; grp.add(porchRoof);

  const jar=new THREE.Mesh(new THREE.SphereGeometry(0.17, 14, 14), toonMat(0x9a3412, {roughness:0.35}));
  jar.scale.set(1.0, 1.28, 1.0); jar.position.set(-0.76, 0.28, 0.46); grp.add(jar);

  const hayBase=new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.36, 0.38, 16), toonMat(0xeab308)); hayBase.position.set(1.06, 0.26, -0.35); grp.add(hayBase);
  const hayTop=new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.40, 16), toonMat(0xf59e0b)); hayTop.position.set(1.06, 0.64, -0.35); grp.add(hayTop);

  const trunk=new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.115, 1.75, 10), toonMat(0x78350f));
  trunk.position.set(-1.08, 0.90, -0.42); trunk.rotation.z=0.14; grp.add(trunk);
  const leafMat=toonMat(0x16a34a, {side:THREE.DoubleSide});
  for(let i=0;i<6;i++){
    const ang=(i/6)*Math.PI*2;
    const lf=new THREE.Mesh(new THREE.SphereGeometry(0.38, 8, 8), leafMat); lf.scale.set(0.35, 0.06, 1.48);
    lf.position.set(-1.20+Math.cos(ang)*0.18, 1.76, -0.42+Math.sin(ang)*0.18); lf.rotation.y=ang; lf.rotation.x=0.35; grp.add(lf);
  }
  grp.scale.setScalar(WORLD_SCALE.cottage);
  return enableShadows(grp);
}

function createRiceWarehouse() {
  const grp=new THREE.Group();
  const plinth=new THREE.Mesh(new THREE.CylinderGeometry(2.00, 2.40, 1.45, 24), toonMat(0x65a30d));
  plinth.position.y=-0.62; grp.add(plinth);

  const yard=new THREE.Mesh(new THREE.CylinderGeometry(1.90, 2.05, 0.16, 24), toonMat(0xd6d3d1)); yard.position.y=0.06; grp.add(yard);
  const deck=new THREE.Mesh(new THREE.BoxGeometry(1.58,0.24,1.28),toonMat(0x78350f)); deck.position.y=0.16; grp.add(deck);
  const wall=new THREE.Mesh(new THREE.BoxGeometry(1.36,0.96,1.04),toonMat(0xdc2626)); wall.position.y=0.72; grp.add(wall);
  const roofGeo=new THREE.CylinderGeometry(0.02,0.84,0.62,4); roofGeo.rotateY(Math.PI/4);
  const roof=new THREE.Mesh(roofGeo,toonMat(0xd97706)); roof.scale.set(1.38,1.0,1.06); roof.position.y=1.48; grp.add(roof);
  const door=new THREE.Mesh(new THREE.BoxGeometry(0.44,0.58,0.06),toonMat(0xfef3c7)); door.position.set(0,0.52,0.53); grp.add(door);
  const sackMat=toonMat(0xeab308), sackGeo=new THREE.CapsuleGeometry(0.13,0.24,8,14); sackGeo.rotateZ(Math.PI/2);
  [[0.52,0.30,0.68],[0.52,0.30,0.90],[0.52,0.50,0.79]].forEach(p=>{const s=new THREE.Mesh(sackGeo,sackMat); s.position.set(...p); grp.add(s);});
  grp.scale.setScalar(WORLD_SCALE.warehouse);
  return enableShadows(grp);
}

/* ---------- NHÂN VẬT NÔNG DÂN CHIBI (BẰNG ĐÚNG KÍCH CỠ NPC TRÊN SÔNG) ---------- */
function createFarmerModel(opts={}) {
  const {shirtColor, hasSickle=false, scale=WORLD_SCALE.shoreNpc} = opts;
  const grp=new THREE.Group(), rootPivot=new THREE.Group(); grp.add(rootPivot);
  const legGeo=new THREE.CapsuleGeometry(0.064,0.28,8,12), legMat=toonMat(0x1e293b);
  const leftLegPivot=new THREE.Group(); leftLegPivot.position.set(-0.088,0.32,0);
  const leftLeg=new THREE.Mesh(legGeo,legMat); leftLeg.position.y=-0.12; leftLegPivot.add(leftLeg); grp.add(leftLegPivot);
  const rightLegPivot=new THREE.Group(); rightLegPivot.position.set(0.088,0.32,0);
  const rightLeg=new THREE.Mesh(legGeo,legMat); rightLeg.position.y=-0.12; rightLegPivot.add(rightLeg); grp.add(rightLegPivot);

  rootPivot.position.y=0.32;
  const body=new THREE.Mesh(new THREE.CapsuleGeometry(0.165,0.28,10,18),toonMat(shirtColor)); body.position.y=0.18; rootPivot.add(body);
  const headPivot=new THREE.Group(); headPivot.position.set(0,0.40,0); rootPivot.add(headPivot);
  const head=new THREE.Mesh(new THREE.SphereGeometry(0.155,18,18),toonMat(0xfed7aa)); head.position.y=0.08; headPivot.add(head);
  const hat=new THREE.Mesh(new THREE.ConeGeometry(0.27,0.18,24),toonMat(0xfef08a)); hat.position.set(0,0.23,-0.04); hat.rotation.x=-0.18; headPivot.add(hat);

  const armGeo=new THREE.CapsuleGeometry(0.058,0.24,8,12), armMat=toonMat(shirtColor), handMat=toonMat(0xfed7aa);
  const rightArmPivot=new THREE.Group(); rightArmPivot.position.set(0.19,0.30,0);
  const rightArm=new THREE.Mesh(armGeo,armMat); rightArm.position.y=-0.12;
  const rightHand=new THREE.Mesh(new THREE.SphereGeometry(0.06,10,10),handMat); rightHand.position.y=-0.24;
  rightArmPivot.add(rightArm, rightHand); rootPivot.add(rightArmPivot);

  const leftArmPivot=new THREE.Group(); leftArmPivot.position.set(-0.19,0.30,0);
  const leftArm=new THREE.Mesh(armGeo,armMat); leftArm.position.y=-0.12;
  const leftHand=new THREE.Mesh(new THREE.SphereGeometry(0.06,10,10),handMat); leftHand.position.y=-0.24;
  leftArmPivot.add(leftArm, leftHand); rootPivot.add(leftArmPivot);

  if(hasSickle){
    const h=new THREE.Mesh(new THREE.CylinderGeometry(0.018,0.018,0.15,8),toonMat(0x78350f)); h.position.set(0,-0.24,0.06); h.rotation.x=Math.PI/2;
    const b=new THREE.Mesh(new THREE.TorusGeometry(0.11,0.016,8,16,Math.PI*1.15),toonMat(0xf1f5f9,{roughness:0.3,metalness:0.4})); b.position.set(0,-0.24,0.18); b.rotation.x=Math.PI/2;
    rightArmPivot.add(h,b);
  }
  const carriedSheaf=new THREE.Mesh(new THREE.CylinderGeometry(0.14,0.17,0.38,14),toonMat(0xeab308));
  carriedSheaf.position.set(0, 0.18, 0.26); carriedSheaf.rotation.z=0.35; carriedSheaf.visible=false; rootPivot.add(carriedSheaf);

  grp.scale.setScalar(scale); enableShadows(grp);
  return {grp,rootPivot,headPivot,rightArmPivot,leftArmPivot,leftLegPivot,rightLegPivot,carriedSheaf,hat,head,baseScale:scale};
}

/* ---------- ĐÒ CHỞ KHÁCH CHẠY DỌC SÔNG (GIỮ NGUYÊN KÍCH CỠ CHUẨN) ---------- */
function createRiverFerryModel() {
  const grp=new THREE.Group();
  const hullGeo=new THREE.CylinderGeometry(0.25, 0.31, 2.35, 16);
  hullGeo.rotateZ(Math.PI/2); hullGeo.scale(1.0, 0.44, 0.80);
  const hull=new THREE.Mesh(hullGeo, toonMat(0x92400e)); hull.position.y=0.13; grp.add(hull);

  const prow=new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.48, 12), toonMat(0xb45309));
  prow.rotation.z=-Math.PI/2.3; prow.position.set(1.22, 0.24, 0); grp.add(prow);
  const stern=prow.clone(); stern.rotation.z=Math.PI/2.3; stern.position.set(-1.22, 0.24, 0); grp.add(stern);

  const bench1=new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.05, 0.56), toonMat(0xf59e0b));
  bench1.position.set(0.45, 0.25, 0); grp.add(bench1);
  const bench2=bench1.clone(); bench2.position.x=-0.05; grp.add(bench2);

  const rowerPivot=new THREE.Group(); rowerPivot.position.set(-0.75, 0.24, 0); grp.add(rowerPivot);
  const rowerBody=new THREE.Mesh(new THREE.CapsuleGeometry(0.145, 0.24, 8, 12), toonMat(0x0284c7));
  rowerBody.position.y=0.28; rowerPivot.add(rowerBody);
  const rowerHead=new THREE.Mesh(new THREE.SphereGeometry(0.125, 12, 12), toonMat(0xfed7aa));
  rowerHead.position.y=0.50; rowerPivot.add(rowerHead);
  const rowerHat=new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.16, 18), toonMat(0xfef08a));
  rowerHat.position.y=0.63; rowerPivot.add(rowerHat);

  const oarPivot=new THREE.Group(); oarPivot.position.set(-0.68, 0.42, 0.24); grp.add(oarPivot);
  const shaft=new THREE.Mesh(new THREE.CylinderGeometry(0.020, 0.024, 1.32, 8), toonMat(0x78350f));
  shaft.position.set(0, -0.32, 0.28); shaft.rotation.x=0.65;
  const blade=new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.36, 0.028), toonMat(0xf59e0b));
  blade.position.set(0, -0.80, 0.64); blade.rotation.x=0.65;
  oarPivot.add(shaft, blade);

  [
    {x: 0.45, z: -0.06, col: 0xdb2777},
    {x: -0.05, z: 0.06, col: 0x16a34a}
  ].forEach(p=>{
    const pBody=new THREE.Mesh(new THREE.CapsuleGeometry(0.135, 0.20, 8, 12), toonMat(p.col));
    pBody.position.set(p.x, 0.40, p.z); grp.add(pBody);
    const pHead=new THREE.Mesh(new THREE.SphereGeometry(0.118, 12, 12), toonMat(0xfed7aa));
    pHead.position.set(p.x, 0.60, p.z); grp.add(pHead);
    const pHat=new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.15, 18), toonMat(0xfef08a));
    pHat.position.set(p.x, 0.72, p.z); grp.add(pHat);
  });
  const basket=new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.12, 0.17, 12), toonMat(0xeab308));
  basket.position.set(0.20, 0.30, -0.08); grp.add(basket);

  grp.scale.setScalar(WORLD_SCALE.ferry);
  enableShadows(grp);
  return {grp, rowerPivot, oarPivot};
}

/* ---------- THUYỀN CÂU CÁ & CÁ NHẢY TRÊN SÔNG ---------- */
function createFishingBoatModel(mode='rod') {
  const grp=new THREE.Group();
  const hullMat=toonMat(0x9a3412);
  const hullGeo=new THREE.CylinderGeometry(0.21, 0.26, 1.75, 14);
  hullGeo.rotateZ(Math.PI/2); hullGeo.scale(1.0, 0.44, 0.78);
  const hull=new THREE.Mesh(hullGeo, hullMat); hull.position.y=0.12; grp.add(hull);

  const prow=new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.38, 12), toonMat(0xb45309));
  prow.rotation.z=-Math.PI/2.3; prow.position.set(0.90, 0.21, 0); grp.add(prow);

  const canopy=new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.52, 12, 1, true, 0, Math.PI), toonMat(0xca8a04,{side:THREE.DoubleSide}));
  canopy.rotation.z=Math.PI/2; canopy.position.set(-0.18, 0.28, 0); grp.add(canopy);

  const basket=new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.16, 12), toonMat(0xeab308));
  basket.position.set(0.20, 0.21, 0); grp.add(basket);

  const fisherBody=new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.22, 8, 12), toonMat(0x0284c7));
  fisherBody.position.set(0.48, 0.34, 0); grp.add(fisherBody);
  const fisherHead=new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 12), toonMat(0xfed7aa));
  fisherHead.position.set(0.48, 0.56, 0); grp.add(fisherHead);
  const fisherHat=new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.14, 18), toonMat(0xfef08a));
  fisherHat.position.set(0.48, 0.67, 0); grp.add(fisherHat);

  const armPivot=new THREE.Group(); armPivot.position.set(0.50, 0.38, 0.08); grp.add(armPivot);
  if(mode==='rod'){
    const rod=new THREE.Mesh(new THREE.CylinderGeometry(0.013, 0.022, 1.28, 8), toonMat(0x78350f));
    rod.rotation.z=-Math.PI/3.2; rod.position.set(0.50, 0.34, 0.10);
    const line=new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.82, 6), new THREE.MeshBasicMaterial({color:0xffffff}));
    line.position.set(1.04, 0.22, 0.22);
    const floatBob=new THREE.Mesh(new THREE.SphereGeometry(0.042, 8, 8), new THREE.MeshBasicMaterial({color:0xef4444}));
    floatBob.position.set(1.04, -0.18, 0.22);
    armPivot.add(rod, line, floatBob);
  } else {
    const net=new THREE.Mesh(new THREE.ConeGeometry(0.30, 0.50, 14, 1, true), new THREE.MeshBasicMaterial({color:0xfef3c7, wireframe:true}));
    net.position.set(0.60, 0.02, 0.24); net.rotation.z=0.5;
    armPivot.add(net);
  }

  grp.scale.setScalar(WORLD_SCALE.boat);
  enableShadows(grp);
  return {grp, armPivot};
}

function createJumpingFishModel() {
  const grp=new THREE.Group();
  const bodyGeo=new THREE.SphereGeometry(0.15, 12, 12); bodyGeo.scale(1.6, 0.68, 0.45);
  const body=new THREE.Mesh(bodyGeo, toonMat(0x38bdf8, {roughness:0.25})); grp.add(body);
  const tailGeo=new THREE.ConeGeometry(0.12, 0.19, 6); tailGeo.rotateZ(Math.PI/2);
  const tail=new THREE.Mesh(tailGeo, toonMat(0x0284c7)); tail.position.x=-0.25; grp.add(tail);
  grp.scale.setScalar(WORLD_SCALE.fish);
  return grp;
}

/* ---------- MÁY CÀY CÀY RA LÚA (THU NHỎ THEO TỈ LỆ NPC) ---------- */
function createTractorModel(bodyColor=0xef4444) {
  const grp=new THREE.Group();
  const body=new THREE.Mesh(new THREE.BoxGeometry(0.48,0.36,0.60),toonMat(bodyColor)); body.position.set(0,0.28,0); grp.add(body);
  const hoodGeo=new THREE.CylinderGeometry(0.20,0.20,0.42,20); hoodGeo.rotateX(Math.PI/2);
  const hood=new THREE.Mesh(hoodGeo,toonMat(bodyColor)); hood.position.set(0,0.25,0.40); grp.add(hood);
  const seat=new THREE.Mesh(new THREE.BoxGeometry(0.30,0.18,0.24),toonMat(0x334155)); seat.position.set(0,0.42,-0.08); grp.add(seat);
  const dt=new THREE.Mesh(new THREE.CapsuleGeometry(0.125,0.18,8,14),toonMat(0x0284c7)); dt.position.set(0,0.56,-0.08); grp.add(dt);
  const dh=new THREE.Mesh(new THREE.SphereGeometry(0.115,14,14),toonMat(0xfed7aa)); dh.position.set(0,0.73,-0.08); grp.add(dh);
  const dhat=new THREE.Mesh(new THREE.ConeGeometry(0.23,0.14,18),toonMat(0xfef08a)); dhat.position.set(0,0.82,-0.10); dhat.rotation.x=-0.12; grp.add(dhat);

  const plowBar=new THREE.Mesh(new THREE.BoxGeometry(0.70, 0.08, 0.14), toonMat(0xeab308));
  plowBar.position.set(0, 0.16, -0.44); grp.add(plowBar);

  const bigWheelGeo=new THREE.CylinderGeometry(0.26,0.26,0.14,20); bigWheelGeo.rotateZ(Math.PI/2);
  const rwL=new THREE.Mesh(bigWheelGeo,toonMat(0x1e293b)); rwL.position.set(0.30,0.26,-0.12);
  const rwR=rwL.clone(); rwR.position.x=-0.30; grp.add(rwL,rwR);
  const smWheelGeo=new THREE.CylinderGeometry(0.17,0.17,0.11,20); smWheelGeo.rotateZ(Math.PI/2);
  const fwL=new THREE.Mesh(smWheelGeo,toonMat(0x1e293b)); fwL.position.set(0.24,0.17,0.42);
  const fwR=fwL.clone(); fwR.position.x=-0.24; grp.add(fwL,fwR);
  grp.scale.setScalar(WORLD_SCALE.tractor); enableShadows(grp);
  return {grp,rwL,rwR,fwL,fwR};
}

/* ---------- ĐÀN CÒ TRẮNG (THU NHỎ THEO TỈ LỆ NPC) ---------- */
function createStorkModel(){
  const grp=new THREE.Group(), whiteMat=toonMat(0xffffff), beakMat=toonMat(0xfb923c);
  const bodyGeo=new THREE.SphereGeometry(0.15,16,16); bodyGeo.scale(0.8,0.72,1.35);
  const body=new THREE.Mesh(bodyGeo,whiteMat); body.position.y=0.22; grp.add(body);
  const neckPivot=new THREE.Group(); neckPivot.position.set(0,0.26,0.15); grp.add(neckPivot);
  const head=new THREE.Mesh(new THREE.SphereGeometry(0.085,14,14),whiteMat); head.position.set(0,0.18,0.12); neckPivot.add(head);
  const beakGeo=new THREE.ConeGeometry(0.032,0.24,12); beakGeo.rotateX(Math.PI/2);
  const beak=new THREE.Mesh(beakGeo,beakMat); beak.position.set(0,0.17,0.26); neckPivot.add(beak);
  const wingGeo=new THREE.BufferGeometry();
  const wPts=new Float32Array([0,0,0.1, 0.62,0.04,-0.05, 0.14,0,-0.20, 0,0,0.1, 0.14,0,-0.20, 0.62,0.04,-0.05]);
  wingGeo.setAttribute('position',new THREE.BufferAttribute(wPts,3)); wingGeo.computeVertexNormals();
  const wingL=new THREE.Mesh(wingGeo,whiteMat); wingL.position.set(0.10,0.25,0); grp.add(wingL);
  const wingRGeo=wingGeo.clone(); wingRGeo.scale(-1,1,1);
  const wingR=new THREE.Mesh(wingRGeo,whiteMat); wingR.position.set(-0.10,0.25,0); grp.add(wingR);
  grp.scale.setScalar(WORLD_SCALE.stork); enableShadows(grp);
  return {grp,neckPivot,wingL,wingR};
}

const houseGroup=new THREE.Group(); propsGroup.add(houseGroup);
const farmerGroup=new THREE.Group(); propsGroup.add(farmerGroup);
const ferryGroup=new THREE.Group(); propsGroup.add(ferryGroup);
const tractorGroup=new THREE.Group(); propsGroup.add(tractorGroup);
const boatGroup=new THREE.Group(); propsGroup.add(boatGroup);
const birdGroup=new THREE.Group(); propsGroup.add(birdGroup);

const houses=[];
SAFE_HOUSES.forEach(s=>{
  const obj = s.style==='warehouse' ? createRiceWarehouse() : createThatchedCottage();
  obj.rotation.y=s.rot;
  houseGroup.add(obj);
  houses.push({obj, x:s.x, z:s.z, name:s.name, province:s.province, provIdx:s.provIdx});
});

/* ---------- KIỂM TRA RANH GIỚI SÔNG ĐỂ THUYỀN TỰ VÒNG LẠI ---------- */
const XMIN=wx(REG.lon0), XMAX=wx(REG.lon1), ZMIN=wz(REG.lat1), ZMAX=wz(REG.lat0);
function isBoatAtBoundary(x, z, nextSeg, ptsLen, dir) {
  if (dir > 0 && nextSeg >= ptsLen - 3) return true;
  if (dir < 0 && nextSeg <= 1) return true;
  if (x <= XMIN + 10 || x >= XMAX - 10 || z <= ZMIN + 10 || z >= ZMAX - 10) return true;
  const sd = sampleXZ(F.sd, x, z);
  if (sd < -0.025) return true; // Chạm cửa biển -> vòng lại
  const k = cellAt(x, z);
  if (k < 0 || F.pid[k] === ID_FOREIGN) return true; // Chạm biên giới quốc gia -> vòng lại
  return false;
}

/* ---------- 3 ĐÒ CHỞ KHÁCH CHẠY DỌC SÔNG & VÒNG LẠI Ở RANH GIỚI ---------- */
const riverFerries=[];
{
  const longRivers = F.smoothRivers
    .filter(f => f.geometry.coordinates.length >= 16)
    .slice(0, 3);
  const ferryStories = [
    {
      name: 'Bác Ba Lái Đò – Sông Hậu',
      action: '🚣 Chèo đò đưa bà con qua Cù Lao Dung',
      quote: '“Sáng nào tui cũng chèo đò đưa bà con cùng gánh lúa mới ra chợ nổi cho kịp phiên!”'
    },
    {
      name: 'Chú Năm Chèo Xuồng – Sông Tiền',
      action: '🚣 Chở nông sản xuôi dòng sông Tiền',
      quote: '“Nước lớn phù sa đỏ ngầu, chở khóm với lúa mới ra bến mà lòng vui phơi phới!”'
    },
    {
      name: 'Cô Bảy Lái Đò – Sông Cổ Chiên',
      action: '🚣 Đưa khách sang sông thăm đồng lúa chín',
      quote: '“Tới giáp vàm sông là đò quay mũi đón chuyến khách chiều về xóm nhỏ!”'
    }
  ];
  longRivers.forEach((rv, idx)=>{
    const pts = rv.geometry.coordinates.map(c=>({x:wx(c[0]), z:wz(c[1])}));
    const model = createRiverFerryModel();
    ferryGroup.add(model.grp);
    const startSeg = Math.min(pts.length - 4, Math.max(2, Math.floor(((idx + 0.35) / longRivers.length) * (pts.length - 4))));
    const st = ferryStories[idx % ferryStories.length];
    riverFerries.push({
      ...model,
      name: st.name,
      action: st.action,
      quote: st.quote,
      pts,
      seg: startSeg,
      t: 0.25,
      dir: idx % 2 === 0 ? 1 : -1,
      heading: 0,
      turning: 0,
      speed: 2.1,
      phase: idx * 2.1
    });
  });
}

/* ---------- HỆ THỐNG NPC NÔNG DÂN (26 NPC TỰ DI CHUYỂN, HÀNH ĐỘNG & CÓ CÂU CHUYỆN RIÊNG) ---------- */
function decorateFarmer(m,kind){
  const hd=m.headPivot, sc=m.baseScale;
  const add=(geo,hex,x,y,z,par=hd)=>{const o=new THREE.Mesh(geo,toonMat(hex)); o.position.set(x,y,z); par.add(o); return o;};
  const scarf=(hex)=>{const o=add(new THREE.TorusGeometry(0.15,0.045,8,18),hex,0,-0.02,0,m.rootPivot); o.position.set(0,0.40,0); o.rotation.x=Math.PI/2;};
  if(kind==='child'){ m.grp.scale.setScalar(sc*0.62); m.hat.visible=false; add(new THREE.SphereGeometry(0.16,14,10,0,6.283,0,1.6),0x111827,0,0.09,0); scarf(0xef4444); }
  else if(kind==='teen'){ m.grp.scale.setScalar(sc*0.86); m.hat.visible=false; add(new THREE.SphereGeometry(0.16,14,10,0,6.283,0,1.6),0x1f2937,0,0.09,0); scarf(0xdc2626); }
  else if(kind==='elder'){ m.grp.scale.setScalar(sc*0.95); m.hat.material=toonMat(0xd6c9a4); add(new THREE.ConeGeometry(0.06,0.14,8),0xf8fafc,0,-0.04,0.13).rotation.x=Math.PI; 
    const cane=new THREE.Mesh(new THREE.CylinderGeometry(0.015,0.015,0.55,6),toonMat(0x78350f)); cane.position.set(0,-0.28,0.04); m.leftArmPivot.add(cane); scarf(0xf5f5f4); }
  else if(kind==='elderW'){ m.grp.scale.setScalar(sc*0.9); m.hat.material=toonMat(0xe5e7eb); add(new THREE.SphereGeometry(0.08,10,8),0xf1f5f9,0,0.2,-0.14); scarf(0x4b5563); }
  else if(kind==='woman'){ add(new THREE.SphereGeometry(0.07,10,8),0x111827,0,0.12,-0.16); scarf(0x38bdf8); }
  else { scarf(0xdc2626); }
}
const NPC_PROFILES=[
  {name:'Bác Hai Lúa',   story:'“Sáng nào tui cũng ra thăm đồng sớm, thấy bông lúa trĩu hạt vàng ươm là mừng rơn!”'},
  {name:'Cô Ba Miệt Vườn',story:'“Phù sa sông Tiền ngọt lành, lúa năm nay chắc mẩy không sợ sâu rầy!”'},
  {name:'Chú Tư Ruộng Sâu',story:'“Gặt xong bó lúa này tui vác về sân nhà lá phơi cho kịp nắng trưa!”'},
  {name:'Anh Năm Cày Đồng',story:'“Vụ Đông Xuân trúng mùa, bà con xóm mình ai nấy đều phấn khởi!”'},
  {name:'Chị Sáu Hái Lúa', story:'“Tay liềm thoăn thoắt cắt từng bụi lúa chín, hương lúa mới thơm ngát cả cánh đồng!”'},
  {name:'Bác Bảy Thủy Lợi',story:'“Canh con nước lớn dẫn phù sa vô ruộng, cây lúa xanh tốt từ gốc tới ngọn!”'},
  {name:'Bác Tám Giống Mới',story:'“Giống lúa thơm chịu mặn năm nay chịu hạn giỏi mà hạt gạo trắng ngần!”'},
  {name:'Cô Chín Phơi Thóc',story:'“Sân nhà lá rộng rãi, trải bạt phơi thóc vàng óng dưới nắng miền Tây!”'},
  {name:'Chú Mười Đập Lúa',story:'“Gặt tới đâu gom bó tới đó, chiều nay cả nhà quây quần bên ấm trà xanh!”'},
  {name:'Em Út Chăn Cò',   story:'“Đàn cò trắng sà xuống ruộng bắt sâu giúp lúa, đúng là bạn hiền của nhà nông!”'},
  {name:'Anh Bình Hợp Tác',story:'“Bà con liên kết làm cánh đồng lớn, chi phí giảm mà năng suất tăng vượt bậc!”'},
  {name:'Chị Lan Gánh Lúa', story:'“Đôi quang gánh trĩu nặng lúa vàng, bước chân trên bờ đê mà nghe lòng nhẹ tênh!”'},
  {name:'Bác Hùng Lão Nông',story:'“Cả đời gắn bó với cây lúa ĐBSCL, nhìn đồng ruộng no ấm là mãn nguyện rồi!”'}
];
const CHILD_PROFILES=[
  {name:'Bé Na Thả Diều',story:'“Ông nội dắt con ra đồng thả diều, gió sông mát rượi mà con thích mê!”'},
  {name:'Cu Tí Bắt Chuồn',story:'“Chiều chiều con rủ tụi bạn ra bờ ruộng bắt chuồn chuồn kim đó!”'},
  {name:'Bé Bống Nhặt Lúa',story:'“Con nhặt từng hạt lúa rơi bỏ vô giỏ, má nói hạt gạo là hạt vàng!”'},
  {name:'Cu Tèo Chăn Vịt',story:'“Đàn vịt nghe lời con lắm, con vỗ tay là chúng chạy theo liền!”'}
];
const ELDER_PROFILES=[
  {name:'Ông Năm Kể Chuyện',story:'“Hồi xưa khai hoang vùng này toàn đước với tràm, giờ lúa vàng tới chân trời, đời mình sướng rồi!”'},
  {name:'Bà Tư Nấu Bánh',story:'“Bánh tét lá dừa, bánh xèo giòn rụm — con cháu về là bà nấu cả mâm!”'},
  {name:'Ông Ba Câu Cá',story:'“Già rồi hổng làm nặng nổi, ngồi buông cần nghe tiếng sông vỗ cũng đủ vui.”'},
  {name:'Bà Sáu Móm',story:'“Tui vô duyên cầu cô Ba hát vọng cổ, nghe hoài mà không chán!”'}
];
const TEEN_PROFILES=[
  {name:'Cô Thắm Học Sinh',story:'“Tan học con ra đồng phụ ba má, rồi học bài dưới bóng dừa mát lắm!”'},
  {name:'Anh Phúc Kỹ Sư Nông Nghiệp',story:'“Con học cách đo mặn bằng điện thoại để báo cho cả xóm biết lúc nào nên lấy nước!”'}
];
const SHIRT_COLS=[0x0284c7, 0x16a34a, 0xd97706, 0x9333ea, 0xea580c, 0xdb2777, 0x0d9488, 0x2563eb];

const STATE_LABELS = {
  wander:  '🚶 Đang đi thăm đồng lúa',
  harvest: '🌾 Đang cúi gặt lúa chín',
  deliver: '🧺 Đang vác bó lúa về nhà',
  rest:    '🍵 Đang nghỉ tay ngắm đồng',
  chat:    '💬 Đang trò chuyện chuyện mùa vụ'
};

const npcs=[];
{
  const R=rng(2026);
  const totalNpcs = houses.length * 3; // đa dạng lứa tuổi: trẻ em, thanh niên, người lớn, người già
  for(let i=0;i<totalNpcs;i++){
    const home=houses[i % houses.length];
    const startAng=(i/totalNpcs)*Math.PI*2 + R();
    const orbitR = 6.2 + (i % 3) * 1.8;
    let sx=home.x + Math.cos(startAng)*orbitR;
    let sz=home.z + Math.sin(startAng)*orbitR;
    if(!isSafeDryLand(sx, sz, 0.036)){ sx=home.x; sz=home.z + 5.5; }

    const KIND=['man','elderW','child','woman','elder','teen'][i % 6];
    const prof = KIND==='child' ? CHILD_PROFILES[(i/6|0) % CHILD_PROFILES.length]
               : (KIND==='elder'||KIND==='elderW') ? ELDER_PROFILES[(i/6|0)*2 % ELDER_PROFILES.length + (KIND==='elderW'?1:0)]
               : KIND==='teen' ? TEEN_PROFILES[(i/6|0) % TEEN_PROFILES.length]
               : NPC_PROFILES[i % NPC_PROFILES.length];
    const model=createFarmerModel({
      shirtColor: KIND==='elderW'?0x78350f:KIND==='elder'?0x64748b:SHIRT_COLS[i % SHIRT_COLS.length],
      hasSickle: (KIND==='man'||KIND==='woman'),
      scale: WORLD_SCALE.shoreNpc
    });
    decorateFarmer(model, KIND);
    farmerGroup.add(model.grp);
    npcs.push({
      id:i,
      name: prof.name + ' (' + home.province + ')',
      model, home,
      x:sx, z:sz, tx:sx, tz:sz, rot:startAng,
      state:'wander', timer:1.0 + R()*3.0,
      chatPartner:null, chatCooldown: 4.0 + R()*12.0,
      quote: prof.story, phase:R()*6.28
    });
  }
  if (npcs.length >= 2) {
    const a=npcs[0], b=npcs[1];
    a.x = a.home.x + 6.0; a.z = a.home.z + 2.0;
    b.x = a.x + 2.6; b.z = a.z;
    a.state='chat'; a.timer=7.0; a.chatPartner=b; a.chatCooldown=24.0;
    b.state='chat'; b.timer=7.0; b.chatPartner=a; b.chatCooldown=24.0;
  }
}

function pickNextTarget(npc){
  for(let attempt=0; attempt<18; attempt++){
    const ang = Math.random()*Math.PI*2, dist = 5.5 + Math.random()*9.5;
    const nx = npc.home.x + Math.cos(ang)*dist, nz = npc.home.z + Math.sin(ang)*dist;
    if(isSafeDryLand(nx, nz, 0.036)){ npc.tx=nx; npc.tz=nz; return; }
  }
  npc.tx = npc.home.x; npc.tz = npc.home.z + 5.5;
}
npcs.forEach(n=>{ if(n.state==='wander') pickNextTarget(n); });

/* ---------- MÁY CÀY CÀY RA LÚA (THU NHỎ ĐỒNG BỘ) ---------- */
const tractors=[];
const plowedRicePool=[];
const MAX_PLOW_RICE = 160;
const plowRiceGeo = createPuffyRiceGeometry();
const plowRiceMat = toonMat(0xd97706, {roughness:0.55});
for(let i=0; i<MAX_PLOW_RICE; i++){
  const m=new THREE.Mesh(plowRiceGeo, plowRiceMat);
  m.visible=false; m.scale.setScalar(WORLD_SCALE.plowRice);
  tractorGroup.add(m);
  plowedRicePool.push({mesh:m, age:0, maxAge:12.0, active:false, x:0, z:0});
}
let plowCursor=0;
function spawnPlowedRice(x, z, heading){
  if(!isSafeDryLand(x, z, 0.036)) return;
  const perpX=Math.cos(heading), perpZ=-Math.sin(heading);
  const spread = 1.6 * WORLD_SCALE.ratio;
  [-spread, spread].forEach(side=>{
    const item=plowedRicePool[plowCursor % MAX_PLOW_RICE];
    plowCursor++;
    item.x = x + perpX*side; item.z = z + perpZ*side;
    item.age = 0; item.active = true; item.mesh.visible = true;
    item.mesh.rotation.y = Math.random()*6.28;
  });
}

const TRACTOR_ZONES=[
  {homeIdx: 1, offX: 11.0, offZ:  5.0, col: 0xef4444, speed: 2.2},
  {homeIdx: 2, offX:-10.0, offZ:  6.0, col: 0x22c55e, speed: 2.1},
  {homeIdx: 4, offX: 10.0, offZ: -6.0, col: 0xf97316, speed: 2.2},
  {homeIdx: 3, offX: -9.0, offZ:  8.0, col: 0xef4444, speed: 2.1}
];

TRACTOR_ZONES.forEach(cfg=>{
  const baseH = SAFE_HOUSES[cfg.homeIdx % SAFE_HOUSES.length];
  let cx = baseH.x + cfg.offX, cz = baseH.z + cfg.offZ;
  if(!isSafeDryLand(cx, cz, 0.045)){ cx = baseH.x; cz = baseH.z + 8.5; }

  let bestAng = 0, bestSpan = 6.0;
  for(let a=0; a<12; a++){
    const ang = (a/12)*Math.PI;
    let span = 0;
    for(let d=-16; d<=16; d+=1.5){
      const px = cx + Math.cos(ang)*d, pz = cz + Math.sin(ang)*d;
      const nearHouse = Math.hypot(px-baseH.x, pz-baseH.z) < 7.5;
      if(isSafeDryLand(px, pz, 0.045) && !nearHouse) span += 1.5;
      else break;
    }
    if(span > bestSpan){ bestSpan = span; bestAng = ang; }
  }

  const halfL = Math.min(10.0, Math.max(4.5, bestSpan * 0.42));
  const dx = Math.cos(bestAng)*halfL, dz = Math.sin(bestAng)*halfL;
  const px = -Math.sin(bestAng)*2.2, pz = Math.cos(bestAng)*2.2;

  const rawPts = [
    {x: cx - dx - px, z: cz - dz - pz},
    {x: cx + dx - px, z: cz + dz - pz},
    {x: cx + dx + px, z: cz + dz + pz},
    {x: cx - dx + px, z: cz - dz + pz}
  ];
  const validPts = rawPts.filter(pt => isSafeDryLand(pt.x, pt.z, 0.040));
  const pts = validPts.length >= 3 ? validPts : [
    {x: cx - 3.2, z: cz - 1.8}, {x: cx + 3.2, z: cz - 1.8},
    {x: cx + 3.2, z: cz + 1.8}, {x: cx - 3.2, z: cz + 1.8}
  ];

  const tr=createTractorModel(cfg.col);
  tractorGroup.add(tr.grp);
  tractors.push({...tr, pts, curSeg:0, distOnSeg:0, speed:cfg.speed, spawnTimer:0});
});

/* ---------- THUYỀN CÂU CÁ (TỰ VÒNG LẠI Ở RANH GIỚI) & CÁ NHẢY ---------- */
const fishingBoats=[];
{
  const fisherStories = [
    {name:'Chú Sáu Câu Cá',   action:'🎣 Đang buông cần câu cá lóc đồng', quote:'“Nước ròng cá tôm tụ về vàm sông, buông cần chút xíu là có giỏ cá tươi!”'},
    {name:'Anh Tám Chài Lưới', action:'🕸️ Đang tung chài bắt cá linh mùa nước', quote:'“Mùa nước nổi cá linh về trắng sông, chài một mẻ là đủ bữa cơm chiều!”'},
    {name:'Bác Chín Ngư Phủ',  action:'🎣 Đang thả câu dọc bờ lau sậy', quote:'“Thuyền tới giáp cửa biển là tui quay lái ngược dòng về bến cũ!”'}
  ];
  const mainRivers = F.smoothRivers.filter(f => f.geometry.coordinates.length >= 12).slice(0, 6);
  mainRivers.forEach((rv, idx)=>{
    const coords = rv.geometry.coordinates;
    const pts = coords.map(c=>({x:wx(c[0]), z:wz(c[1])}));
    const boat = createFishingBoatModel(idx%2===0 ? 'rod' : 'net');
    const st = fisherStories[idx % fisherStories.length];
    boatGroup.add(boat.grp);
    fishingBoats.push({
      ...boat, pts,
      name: st.name,
      action: st.action,
      quote: st.quote,
      seg: Math.min(pts.length - 4, Math.max(2, Math.floor(((idx + 0.65) / mainRivers.length) * (pts.length - 4)))),
      t: 0.5, dir: idx%2===0 ? -1 : 1,
      heading: 0, turning: 0,
      speed: 2.5 + (idx%2)*0.4, phase: idx*1.5
    });
  });
}

const jumpingFishes=[];
{
  const riverSpots=[
    [105.45,10.42],[105.78,10.05],[106.05,10.25],[105.92,9.85],[106.25,10.12],
    [105.30,10.65],[106.45,10.20],[106.12,9.58],[106.22,9.62],[106.35,9.88]
  ];
  riverSpots.forEach((sp, idx)=>{
    const fish=createJumpingFishModel();
    const ring=new THREE.Mesh(
      new THREE.RingGeometry(0.26, 0.58, 18),
      new THREE.MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.75, side:THREE.DoubleSide})
    );
    ring.rotation.x=-Math.PI/2;
    boatGroup.add(fish, ring);
    jumpingFishes.push({
      fish, ring, x:wx(sp[0]), z:wz(sp[1]),
      cycle: 3.2 + (idx%4)*0.7, offset: idx*1.3
    });
  });
}

/* ---------- ĐÀN CÒ TRẮNG BAY LÊN KHI DI CHUỘT ---------- */
const flocks=[];
[
  [105.16,10.54],[105.74,10.62],[106.08,10.34],[105.80,9.74],
  [105.32,9.48],[106.34,9.64],[105.48,10.15],[106.22,10.52],
  [105.05,10.12],[105.88,10.45],[106.42,10.02],[105.55,9.52]
].forEach(st=>{
  const pt=findSafeDrySpot(st[0], st[1], [], 0);
  const birds=[];
  for(let b=0;b<3;b++){
    const sm=createStorkModel();
    birdGroup.add(sm.grp);
    birds.push({...sm, ox:(Math.random()-.5)*4.5, oz:(Math.random()-.5)*4.5, phase:b*2.1, altOff:Math.random()*2.2});
  }
  flocks.push({homeX:pt.x, homeZ:pt.z, birds, state:'roosting', t:0, baseAngle:Math.random()*Math.PI*2, flightDuration:9.5});
});

let alertTimer=0;
function triggerFlock(fl){
  if(fl.state!=='roosting')return;
  fl.state='flying'; fl.t=0; fl.baseAngle=Math.random()*Math.PI*2;
  storkAlert.style.display='block'; storkAlert.style.opacity='1'; alertTimer=2.8;
}

const clouds=[];
{
  const R=rng(7), cloudMat=toonMat('#ffffff',{roughness:0.95});
  for(let i=0;i<10;i++){
    const c=new THREE.Group();
    for(let k=0;k<5;k++){
      const s=new THREE.Mesh(new THREE.SphereGeometry(7.6+R()*3.6, 14, 12), cloudMat);
      s.position.set(k*7.2, R()*2.5, R()*3.6); s.scale.y=.58; s.castShadow=true;
      c.add(s);
    }
    c.position.set(-480+R()*960, 140+R()*35, -300+R()*600);
    scene.add(c); clouds.push(c);
  }
}

/* ---------- CAMERA ISOMETRIC ---------- */
const TX=wx(105.75), TZ=wz(9.85);
const ctl=new OrbitControls(cam,ren.domElement); ctl.enableDamping=true; ctl.maxPolarAngle=1.42; ctl.minDistance=18; ctl.maxDistance=1800;
ctl.target.set(TX,0,TZ);
cam.position.set(TX, 200, TZ + 255);

/* Khung hình vừa màn hình laptop: lùi camera (giữ hướng nhìn) tới khi toàn bộ ĐBSCL nằm trong khung */
let userMoved=false, frameInfo=null;
ctl.addEventListener('start',()=>{userMoved=true;});
function frameMap(){
  const x0=wx(104.25), x1=wx(107.1), z0=wz(11.1), z1=wz(8.4);
  const cx=(x0+x1)/2, cz=(z0+z1)/2;
  const pts=[]; for(const x of [x0,x1]) for(const z of [z0,z1]) for(const y of [0,14]) pts.push(new THREE.Vector3(x,y,z));
  const dir=new THREE.Vector3(0,200,255).normalize();
  const tgt=new THREE.Vector3(cx,0,cz+(z1-z0)*0.04);
  let lo=60, hi=1400;
  for(let i=0;i<22;i++){
    const d=(lo+hi)/2;
    cam.position.copy(tgt).addScaledVector(dir,d); cam.lookAt(tgt); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
    let m=0; for(const p of pts){ const q=p.clone().project(cam); m=Math.max(m,Math.abs(q.x),Math.abs(q.y)); }
    if(m>0.88) lo=d; else hi=d;
  }
  frameInfo={tgt:tgt.clone(),d:hi,dir:dir.clone()};
  ctl.target.copy(tgt); cam.position.copy(tgt).addScaledVector(dir,hi); cam.lookAt(tgt); ctl.update();
}
function fit(){
  const w=box.clientWidth, h=box.clientHeight;
  ren.setSize(w,h); composer.setSize(w,h);
  cam.aspect=w/h; cam.updateProjectionMatrix();
  if(!userMoved) frameMap();
}
new ResizeObserver(fit).observe(box); fit();

/* ---------- RAY-MARCH CHỌN ĐIỂM TRÊN ĐỊA HÌNH ---------- */
const ray=new THREE.Raycaster(), m2=new THREE.Vector2();
function pick(e){
  const r=ren.domElement.getBoundingClientRect();
  m2.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);
  ray.setFromCamera(m2,cam);
  const o=ray.ray.origin,d=ray.ray.direction,hAt=(x,z)=>sampleXZ(F.H,x,z)*EXAG; let prev=0;
  for(let t=0;t<2200;t+=.95){
    const x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t;
    if(y<-28*EXAG||(d.y>0&&y>45*EXAG))break;
    if(x>=XMIN&&x<=XMAX&&z>=ZMIN&&z<=ZMAX&&y<hAt(x,z)){
      let a=prev,b=t;
      for(let q=0;q<7;q++){const mm=(a+b)/2; (o.y+d.y*mm<hAt(o.x+d.x*mm,o.z+d.z*mm))?b=mm:a=mm}
      const X=o.x+d.x*b,Z=o.z+d.z*b,k=cellAt(X,Z);
      return k<0?null:{x:X,z:Z,k,p:F.pid[k]};
    }
    prev=t;
  }
  return null;
}

/* ---------- TƯƠNG TÁC CHUỘT (TỈNH & CÂU CHUYỆN NPC) ---------- */
let hov=-1, down=null, hit=null, dragging=false, prevHit=null, pinnedNpc=null, pinnedTimer=0;
const mouseDrag=new THREE.Vector2(0,0), targetDrag=new THREE.Vector2(0,0);
const v3=new THREE.Vector3();

let selP=-1;
function setHover(p){const q=(p!=null&&p<13)?p:-1; if(q===hov)return; hov=q; U.uHov.value=q}
const f1=(v,d=1,s)=>v==null?'–':(s&&v>0?'+':'')+Number(v).toLocaleString('vi-VN',{minimumFractionDigits:d,maximumFractionDigits:d});

function findNearestCultureAt(x,z,maxDist){
  let best=null,bd=maxDist; (typeof cultureSpots!=='undefined'?cultureSpots:[]).forEach(c=>{const d=Math.hypot(c.x-x,c.z-z); if(d<bd){bd=d;best={x:c.x,z:c.z,name:c.name,action:c.action,quote:c.quote};}}); return best;
}
function findNearestNpcAt(x, z, maxDist=8.5) {
  let best = null, bestD = maxDist;
  npcs.forEach(n => {
    const d = Math.hypot(n.x - x, n.z - z);
    if (d < bestD) { bestD = d; best = {x:n.x, z:n.z, name:'👩‍🌾 '+n.name, action:STATE_LABELS[n.state], quote:n.quote}; }
  });
  riverFerries.forEach(fr => {
    const d = Math.hypot(fr.grp.position.x - x, fr.grp.position.z - z);
    if (d < bestD + 3.0) { bestD = d; best = {x:fr.grp.position.x, z:fr.grp.position.z, name:'🚣 '+fr.name, action:fr.action, quote:fr.quote}; }
  });
  fishingBoats.forEach(bt => {
    const d = Math.hypot(bt.grp.position.x - x, bt.grp.position.z - z);
    if (d < bestD + 2.5) { bestD = d; best = {x:bt.grp.position.x, z:bt.grp.position.z, name:'🎣 '+bt.name, action:bt.action, quote:bt.quote}; }
  });
  const cu=findNearestCultureAt(x,z,Math.min(bestD+2.0,maxDist+2.0));
  return cu||best;
}

ren.domElement.addEventListener('pointermove',e=>{
  dragging=e.buttons!==0; if(dragging){hit=null;provBadge.style.display='none';setHover(null);return}
  hit=pick(e);
  if(hit&&hit.p>=13) hit=null;

  if(hit&&prevHit) targetDrag.set(hit.x-prevHit.x, hit.z-prevHit.z);
  prevHit=hit?{x:hit.x, z:hit.z}:null;

  setHover(hit?hit.p:null); ren.domElement.style.cursor=hit&&hit.p<13?'pointer':'grab';

  if(!hit||hit.p>=13){provBadge.style.display='none'; return;}
  const prov=GEO.features[hit.p].properties.province;
  provBadge.textContent='🌾 '+prov;
  provBadge.style.display='block';
  provBadge.style.left=e.clientX+'px';
  provBadge.style.top=e.clientY+'px';

  const nearNpc = findNearestNpcAt(hit.x, hit.z, 9.0);
  if (nearNpc) {
    pinnedNpc = nearNpc;
    pinnedTimer = 4.5;
  }

  flocks.forEach(fl=>{if(Math.hypot(hit.x-fl.homeX, hit.z-fl.homeZ)<14.0) triggerFlock(fl);});
});

ren.domElement.addEventListener('pointerleave',()=>{hit=null;prevHit=null;setHover(null);provBadge.style.display='none'});
ren.domElement.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);
ren.domElement.addEventListener('pointerup',e=>{
  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;
  const h=pick(e); if(!h||h.p>=13)return;
  const nearNpc = findNearestNpcAt(h.x, h.z, 10.0);
  if (nearNpc) {
    pinnedNpc = nearNpc;
    pinnedTimer = 7.0;
  }
  selP=h.p;
  riceU.uRip.value.set(h.x,h.z,U.uTime.value,1);
  const p=data[GEO.features[h.p].properties.province];
  document.getElementById('cb').innerHTML='<h3>'+p.province+'</h3><small>'+(p.province_new?'Nay thuộc: '+p.province_new+' · ':'')+TITLE+'</small>'+(p.active?'<table>'+
  '<tr><td>Năng suất TB (tạ/ha)</td><td>'+f1(p.yield_ta_ha)+'</td></tr><tr><td>Sản lượng TB (nghìn tấn)</td><td>'+f1(p.production_t==null?null:p.production_t/1000,0)+'</td></tr>'+
  '<tr><td>Chênh lệch năng suất TB</td><td>'+f1(p.yield_anomaly,2,1)+'</td></tr><tr><td>Năm tệ nhất (lệch)</td><td>'+f1(p.worst_anomaly,1,1)+'</td></tr>'+
  '<tr><td>% vụ dưới chuẩn</td><td>'+f1(p.neg_share,0)+'%</td></tr><tr><td>Mưa lệch chuẩn TB</td><td>'+f1(p.rain_anom_pct,1,1)+'%</td></tr>'+
  '<tr><td>Nhiệt độ lệch TB (°C)</td><td>'+f1(p.temp_anom_c,2,1)+'</td></tr>'+(p.risk_score!=null?'<tr><td>Risk score</td><td>'+f1(p.risk_score,2)+'</td></tr>':'')+'</table>':'<p>Không có dữ liệu.</p>');
  card.style.display='block';
});
document.getElementById('x').onclick=()=>{card.style.display='none'; selP=-1;};

/* ---------- VĂN HÓA MIỀN TÂY (HÌNH ẢNH MINH HỌA) ---------- */
const cultureGroup=new THREE.Group(); propsGroup.add(cultureGroup);
const cultureSpots=[];   // {x,z,name,action,quote}  -> hover/click hiện bong bóng, kính lúp bay tới
const cultureTick=[];    // hàm hoạt họa mỗi khung
const CS=WORLD_SCALE.shoreNpc;  // 1 đơn vị mô hình ≈ kích thước người
function cmat(hex){return toonMat(hex);}
function mk(geo,hex,x=0,y=0,z=0){const m=new THREE.Mesh(geo,cmat(hex)); m.position.set(x,y,z); return m;}
function emojiSprite(txt,size=1.2){
  const cv=document.createElement('canvas'); cv.width=cv.height=96;
  const g=cv.getContext('2d'); g.font='64px serif'; g.textAlign='center'; g.textBaseline='middle'; g.fillText(txt,48,52);
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(cv),transparent:true,depthWrite:false}));
  sp.scale.set(size,size,1); return sp;
}
function dryNear(h, r0, r1, seed, minOther=9){
  const R=rng(seed);
  for(let t=0;t<40;t++){
    const a=R()*6.283, d=r0+R()*(r1-r0), x=h.x+Math.cos(a)*d, z=h.z+Math.sin(a)*d;
    if(!isSafeDryLand(x,z,0.045)) continue;
    if(houses.some(o=>o!==h && Math.hypot(o.x-x,o.z-z)<minOther)) continue;
    return {x,z};
  }
  return null;
}
function addSpot(grp,x,z,name,action,quote){
  const sp={x,z,name,action,quote}; cultureSpots.push(sp); return sp;
}

/* 1. Trâu cày + em bé cưỡi trâu */
function createBuffalo(){
  const g=new THREE.Group(), body=new THREE.Group(); g.add(body);
  const trunk=mk(new THREE.CapsuleGeometry(0.30,0.80,8,14),0x475569,0,0.62,0); trunk.rotation.z=Math.PI/2; body.add(trunk);
  body.add(mk(new THREE.SphereGeometry(0.22,14,12),0x334155,0.62,0.78,0));
  body.add(mk(new THREE.BoxGeometry(0.22,0.16,0.20),0x94a3b8,0.80,0.70,0));
  [-1,1].forEach(sz=>{
    const horn=mk(new THREE.TorusGeometry(0.17,0.035,6,12,Math.PI*0.9),0xf1f5f9,0.60,0.98,sz*0.14); horn.rotation.set(sz*0.5,0,Math.PI/2); body.add(horn);
  });
  const legs=[];
  [[0.34,0.14],[0.34,-0.14],[-0.34,0.14],[-0.34,-0.14]].forEach(([x,z])=>{
    const pv=new THREE.Group(); pv.position.set(x,0.42,z); pv.add(mk(new THREE.CylinderGeometry(0.06,0.05,0.42,8),0x334155,0,-0.21,0)); g.add(pv); legs.push(pv);
  });
  const tail=new THREE.Group(); tail.position.set(-0.62,0.76,0); tail.add(mk(new THREE.CylinderGeometry(0.02,0.02,0.4,6),0x334155,0,-0.18,0)); body.add(tail);
  return {grp:g,body,legs,tail};
}
function placeBuffalo(h,seed,kid){
  const pos=dryNear(h,9,16,seed); if(!pos) return;
  const b=createBuffalo(); b.grp.scale.setScalar(CS); cultureGroup.add(b.grp);
  let rider=null;
  if(kid){ rider=createFarmerModel({shirtColor:0xf97316,scale:CS*0.55}); rider.grp.position.set(0,0.98*CS,0); b.grp.add(rider.grp);
           rider.grp.scale.setScalar(0.55); rider.grp.position.set(-0.05,0.86,0); rider.leftLegPivot.rotation.z=1.3; rider.rightLegPivot.rotation.z=-1.3; }
  const sp=addSpot(b.grp,pos.x,pos.z,'🐃 Trâu '+(kid?'& em bé chăn trâu':'ung dung gặm cỏ')+' ('+h.province+')',
    kid?'🐃 Em bé cưỡi trâu thả diều':'🐃 Trâu nghỉ ngơi bờ ruộng',
    kid?'“Chiều chiều cưỡi trâu ra đồng, thả diều trên bờ ruộng là sướng nhất!”':'“Con trâu là đầu cơ nghiệp — cày bừa cả mùa giờ được nghỉ tay gặm cỏ.”');
  const R=rng(seed+7), cx=pos.x, cz=pos.z, ph=R()*6.28;
  cultureTick.push((time)=>{
    const a=time*0.12+ph, r=2.8;
    const nx=cx+Math.cos(a)*r, nz=cz+Math.sin(a)*r;
    if(!isSafeDryLand(nx,nz,0.04)) return;
    const hx=-Math.sin(a), hz=Math.cos(a);
    b.grp.position.set(nx,getGroundY(nx,nz),nz); b.grp.rotation.y=Math.atan2(-hz,hx);
    b.body.position.y=Math.sin(time*3+ph)*0.015; b.tail.rotation.z=Math.sin(time*2.4+ph)*0.5;
    b.legs.forEach((l,i)=>l.rotation.z=Math.sin(time*3+(i%2?Math.PI:0)+ph)*0.28);
    sp.x=nx; sp.z=nz;
  });
}

/* 2. Đàn vịt chạy đồng */
function placeDucks(h,seed){
  const pos=dryNear(h,8,15,seed); if(!pos) return;
  const R=rng(seed), ducks=[];
  for(let i=0;i<7;i++){
    const d=new THREE.Group();
    const db=mk(new THREE.SphereGeometry(0.11,10,8),i%3?0xfafafa:0xd6a76a,0,0.12,0); db.scale.set(1.35,1,1); d.add(db);
    d.add(mk(new THREE.SphereGeometry(0.07,10,8),0x15803d,0.14,0.24,0));
    d.add(mk(new THREE.BoxGeometry(0.07,0.025,0.05),0xfbbf24,0.22,0.23,0));
    d.scale.setScalar(CS*1.25); cultureGroup.add(d);
    ducks.push({d,ox:(R()-.5)*3.4,oz:(R()-.5)*3.4,ph:R()*6.28});
  }
  const sp=addSpot(null,pos.x,pos.z,'🦆 Đàn vịt chạy đồng ('+h.province+')','🦆 Vịt chạy đồng mùa gặt','“Vịt chạy đồng ăn lúa rơi, tôm cua — nuôi vịt kiểu này không tốn thức ăn!”');
  cultureTick.push((time)=>{
    const cx=pos.x+Math.cos(time*0.1+seed)*4, cz=pos.z+Math.sin(time*0.13+seed)*3;
    ducks.forEach(o=>{
      const x=cx+o.ox+Math.sin(time*0.9+o.ph)*0.5, z=cz+o.oz+Math.cos(time*0.8+o.ph)*0.5;
      if(!isSafeDryLand(x,z,0.04)) return;
      o.d.position.set(x,getGroundY(x,z),z); o.d.rotation.y=-Math.atan2(Math.cos(time*0.8+o.ph),Math.sin(time*0.9+o.ph)); o.d.position.y+=Math.abs(Math.sin(time*6+o.ph))*0.03*CS;
    });
    sp.x=cx; sp.z=cz;
  });
}

/* 3. Võng đưa dưới hàng dừa */
function placeHammock(h,seed){
  const pos=dryNear(h,7,12,seed); if(!pos) return;
  const g=new THREE.Group(); g.position.set(pos.x,getGroundY(pos.x,pos.z),pos.z); g.rotation.y=rng(seed)()*6.28;
  [-1.6,1.6].forEach(x=>{
    const t=new THREE.Group(); t.position.x=x;
    const trunk=mk(new THREE.CylinderGeometry(0.07,0.10,2.0,8),0x92400e,0,1.0,0); trunk.rotation.z=-x*0.05; t.add(trunk);
    for(let k=0;k<5;k++){const l=mk(new THREE.ConeGeometry(0.12,1.1,6),0x16a34a,0,2.0,0); l.rotation.set(0.9,k*1.256,0); l.position.set(Math.cos(k*1.256)*.35,2.0,Math.sin(k*1.256)*.35); t.add(l);}
    g.add(t);
  });
  const ham=new THREE.Group(); ham.position.y=1.15;
  const cloth=mk(new THREE.BoxGeometry(2.6,0.06,0.5),0xef4444,0,-0.3,0); ham.add(cloth);
  const sag=mk(new THREE.TorusGeometry(1.45,0.015,6,24,Math.PI),0xfde68a,0,0.1,0); sag.rotation.z=Math.PI; sag.scale.y=0.28; ham.add(sag);
  const sleeper=createFarmerModel({shirtColor:0x0d9488,scale:0.8}); sleeper.grp.position.set(0,-0.3,0); sleeper.grp.rotation.z=Math.PI/2; sleeper.grp.rotation.y=0; ham.add(sleeper.grp);
  g.add(ham); g.scale.setScalar(CS*0.75); cultureGroup.add(g);
  const zz=emojiSprite('💤',0.9); zz.position.set(0.9,1.5,0); ham.add(zz);
  addSpot(g,pos.x,pos.z,'🌴 Võng đưa dưới hàng dừa ('+h.province+')','😴 Ngủ trưa trên võng','“Trưa hè nắng chang chang, nằm võng dưới tàu dừa nghe gió sông là hết mệt!”');
  cultureTick.push((time)=>{ ham.rotation.z=Math.sin(time*1.1+seed)*0.06; zz.position.y=1.5+Math.sin(time*1.5)*0.12; });
}

/* 4. Đờn ca tài tử */
function placeMusic(h,seed){
  const pos=dryNear(h,7,12,seed); if(!pos) return;
  const g=new THREE.Group(); g.position.set(pos.x,getGroundY(pos.x,pos.z)+0.05,pos.z);
  g.add(mk(new THREE.CylinderGeometry(1.9,1.9,0.04,24),0xdc2626,0,0.02,0));          // chiếu
  g.add(mk(new THREE.CylinderGeometry(1.6,1.6,0.045,24),0xfde68a,0,0.025,0));
  const people=[]; const cols=[0x7c3aed,0x16a34a,0xdb2777];
  for(let i=0;i<3;i++){
    const m=createFarmerModel({shirtColor:cols[i],scale:1}); const a=i*2.09+0.5;
    m.grp.position.set(Math.cos(a)*1.0,0,Math.sin(a)*1.0); m.grp.rotation.y=-a-Math.PI/2;
    m.rootPivot.position.y=0.12; m.leftLegPivot.rotation.x=-1.4; m.rightLegPivot.rotation.x=-1.4; m.leftLegPivot.position.y=0.18; m.rightLegPivot.position.y=0.18;
    m.grp.scale.setScalar(1.0); g.add(m.grp); people.push(m);
  }
  const guitar=new THREE.Group(); guitar.add(mk(new THREE.SphereGeometry(0.17,12,10),0x92400e,0,0,0)); guitar.add(mk(new THREE.CylinderGeometry(0.025,0.025,0.8,6),0x78350f,0,0.5,0));
  guitar.position.set(0.1,0.3,0.28); guitar.rotation.z=-0.5; people[0].rootPivot.add(guitar);
  people[0].rightArmPivot.rotation.x=-0.9;
  const teapot=mk(new THREE.SphereGeometry(0.13,10,8),0xf8fafc,0,0.15,0); g.add(teapot);
  const note=emojiSprite('🎶',0.9); note.position.set(0,2.3,0); g.add(note);
  g.scale.setScalar(CS*0.9); cultureGroup.add(g);
  addSpot(g,pos.x,pos.z,'🎶 Đờn ca tài tử ('+h.province+')','🎻 Đờn ca tài tử bên ấm trà','“Tối tối ra sân trải chiếu, đờn kìm cất tiếng ca vọng cổ — nét văn hóa Nam Bộ đó!”');
  cultureTick.push((time)=>{
    people[0].rightArmPivot.rotation.z=Math.sin(time*5)*0.25; people[1].headPivot.rotation.z=Math.sin(time*1.8)*0.12; people[2].headPivot.rotation.z=-Math.sin(time*1.6)*0.1;
    note.position.y=2.2+Math.sin(time*1.6+seed)*0.25;
  });
}

/* 5. Chợ nổi (xuồng ba lá chở trái cây + cây bẹo) */
function createSampan(hex,fruitCols,withPole){
  const g=new THREE.Group();
  const hull=mk(new THREE.CapsuleGeometry(0.28,1.5,6,12),hex,0,0.12,0); hull.rotation.z=Math.PI/2; hull.scale.set(1,1,0.8); g.add(hull);
  const hole=mk(new THREE.BoxGeometry(1.5,0.05,0.34),0xfde68a,0,0.30,0); g.add(hole);
  fruitCols.forEach((c,i)=>{ for(let k=0;k<3;k++) g.add(mk(new THREE.SphereGeometry(0.11,8,8),c,-0.45+i*0.45+(k%2)*0.08,0.42+Math.floor(k/2)*0.1,(k-1)*0.1)); });
  const v=createFarmerModel({shirtColor:0xdb2777,scale:1}); v.grp.scale.setScalar(1.3); v.grp.position.set(0.72,0.28,0); v.grp.rotation.y=-Math.PI/2; g.add(v.grp);
  const oar=mk(new THREE.CylinderGeometry(0.015,0.015,1.0,6),0x78350f,0.9,0.4,0.26); oar.rotation.z=0.9; g.add(oar);
  if(withPole){
    g.add(mk(new THREE.CylinderGeometry(0.03,0.04,2.6,6),0x78350f,-0.2,1.5,0));
    [[0xfacc15,2.5],[0x22c55e,2.15],[0xf97316,1.8]].forEach(([c,y],i)=>{ g.add(mk(new THREE.SphereGeometry(0.13,8,8),c,-0.2+(i%2?0.15:-0.12),y,0)); });
    const flag=mk(new THREE.BoxGeometry(0.45,0.25,0.02),0xef4444,0.02,2.75,0); g.add(flag); g.userData.flag=flag;
  }
  return g;
}
function placeFloatMarket(riverRe, tFrac, nm, seed){
  const rv=F.smoothRivers.find(f=>riverRe.test(f.properties.name||'')) || F.smoothRivers[0];
  if(!rv) return;
  const co=rv.geometry.coordinates, i0=Math.floor(co.length*tFrac);
  const a=co[Math.max(0,i0-1)], b=co[Math.min(co.length-1,i0+1)], c0=co[i0];
  let tx=(b[0]-a[0])*COS, tz=-(b[1]-a[1]); const l=Math.hypot(tx,tz)||1; tx/=l; tz/=l;
  const cx=wx(c0[0]), cz=wz(c0[1]), ang=Math.atan2(-tz,tx);
  const cols=[[0xfacc15,0xf97316],[0x22c55e,0xa855f7],[0xef4444,0xfacc15],[0xf97316,0x22c55e],[0x84cc16,0xfacc15]];
  const boats=[];
  for(let i=0;i<5;i++){
    const off=(i-2)*7.2, lat=(i%2?1:-1)*1.6;
    const bx=cx+tx*off-tz*lat, bz=cz+tz*off+tx*lat;
    const bt=createSampan([0x15803d,0x0369a1,0xb45309,0x7c3aed,0xbe123c][i],cols[i],i===2);
    bt.scale.setScalar(CS*0.72); bt.rotation.y=ang+(i%2?0.12:-0.1); cultureGroup.add(bt);
    boats.push({bt,bx,bz,ph:i*1.3});
  }
  const sp=addSpot(null,cx,cz,'🛶 Chợ nổi '+nm,'🍍 Mua bán trên sông bằng xuồng ba lá','“Bán gì treo nấy trên cây bẹo — khóm, dưa, bưởi… ai cần cứ chèo xuồng tới!”');
  cultureTick.push((time)=>{
    boats.forEach(o=>{
      o.bt.position.set(o.bx,getWaterSurfaceY(o.bx,o.bz)+0.15,o.bz);
      o.bt.rotation.x=Math.sin(time*1.3+o.ph)*0.04; o.bt.rotation.z=Math.cos(time*1.1+o.ph)*0.03;
      if(o.bt.userData.flag) o.bt.userData.flag.rotation.y=Math.sin(time*3)*0.5;
    });
  });
}

{
  const hs=houses.slice();
  const pick=(i)=>hs[i%hs.length];
  hs.forEach((h,i)=>{
    const k=i%4;
    if(k===0) placeBuffalo(h,100+i,true);
    if(k===1) placeDucks(h,200+i);
    if(k===2) placeHammock(h,300+i);
    if(k===3) placeMusic(h,400+i);
    if(i%3===0) placeDucks(h,500+i);
    if(i%5===1) placeBuffalo(h,600+i,false);
  });
  placeFloatMarket(/Hậu/,0.55,'Cái Răng (minh họa)',11);
  placeFloatMarket(/Tiền/,0.50,'Cái Bè (minh họa)',12);
}

/* ---------- GIAO THƯƠNG GIỮA CÁC XÓM · CÁCH SÔNG THÌ CHỜ ĐÒ (MINH HỌA) ---------- */
const GOODS=[
  {n:'khóm',c:0xfacc15},{n:'dừa',c:0x65a30d},{n:'lúa gạo',c:0xeab308},
  {n:'cá khô',c:0x94a3b8},{n:'quýt',c:0xf97316},{n:'mía',c:0x7c3aed}
];
const isWaterXZ=(x,z)=>{ const k=cellAt(x,z); if(k<0) return true; return sampleXZ(F.rd,x,z)<0.017 || sampleXZ(F.sd,x,z)<0.012; };
const crossings=new Map();      // bến đò đã tạo (dùng chung 2 chiều)
const routeCache=new Map();

function makePier(p,dx,dz){
  const g=new THREE.Group(); g.position.set(p.x,getGroundY(p.x,p.z),p.z); g.rotation.y=Math.atan2(-dz,dx);
  g.add(mk(new THREE.BoxGeometry(1.8,0.07,0.8),0xb45309,0.3,0.12,0));
  [[-0.5,-0.35],[-0.5,0.35],[1.1,-0.35],[1.1,0.35]].forEach(([x,z])=>g.add(mk(new THREE.CylinderGeometry(0.05,0.05,0.5,6),0x78350f,x,0.2,z)));
  const lantern=mk(new THREE.SphereGeometry(0.11,8,8),0xef4444,-0.5,0.78,0.35); g.add(lantern);
  g.add(mk(new THREE.CylinderGeometry(0.025,0.025,0.6,6),0x78350f,-0.5,0.5,0.35));
  g.scale.setScalar(CS); cultureGroup.add(g);
  const sp=emojiSprite('⛴️',1.0); sp.position.set(-0.4,1.35,0); g.add(sp);
}
function getCrossing(A,B){
  const key=[A,B].map(p=>Math.round(p.x/3)+','+Math.round(p.z/3)).sort().join('|');
  if(crossings.has(key)) return crossings.get(key);
  let dx=B.x-A.x, dz=B.z-A.z; const L=Math.hypot(dx,dz)||1; dx/=L; dz/=L;
  const off=Math.min(1.8,L*0.3);
  const cr={A,B,dock:[{x:A.x+dx*off,z:A.z+dz*off},{x:B.x-dx*off,z:B.z-dz*off}],pier:[A,B],dx,dz,at:0,state:'idle',queue:[],loadT:0,from:0,passenger:null};
  const boat=createSampan(0xb45309,[],false); boat.scale.setScalar(CS*0.75); cultureGroup.add(boat);
  cr.boat=boat; cr.x=cr.dock[0].x; cr.z=cr.dock[0].z; cr.ph=crossings.size;
  makePier(A,dx,dz); makePier(B,-dx,-dz);
  crossings.set(key,cr); return cr;
}
function planCrossings(a,b){  // trả về danh sách bến đò cần qua (hoặc null nếu không đi được)
  const key=a.x.toFixed(0)+','+a.z.toFixed(0)+'>'+b.x.toFixed(0)+','+b.z.toFixed(0), rkey=b.x.toFixed(0)+','+b.z.toFixed(0)+'>'+a.x.toFixed(0)+','+a.z.toFixed(0);
  if(routeCache.has(key)) return routeCache.get(key);
  if(routeCache.has(rkey)){ const r=routeCache.get(rkey); return r?r.slice().reverse().map(c=>({cr:c.cr,rev:!c.rev})):null; }
  const out=[]; let cur={x:a.x,z:a.z}, ok=true;
  for(let guard=0;guard<4&&ok;guard++){
    const dx=b.x-cur.x, dz=b.z-cur.z, L=Math.hypot(dx,dz), n=Math.max(1,Math.ceil(L/0.8));
    let i=1, found=false;
    for(;i<=n;i++){ if(isWaterXZ(cur.x+dx*i/n,cur.z+dz*i/n)){found=true;break;} }
    if(!found) break;
    let j=i; while(j<=n && isWaterXZ(cur.x+dx*j/n,cur.z+dz*j/n)) j++;
    if(j>n || (j-i)*0.8>34){ ok=false; break; }
    const p0={x:cur.x+dx*(i-1)/n,z:cur.z+dz*(i-1)/n}, p1={x:cur.x+dx*j/n,z:cur.z+dz*j/n};
    out.push({cr:getCrossing(p0,p1),rev:false}); cur=p1;
    if(guard===3) ok=false;
  }
  const res=ok?out:null; routeCache.set(key,res); return res;
}
function legsFor(a,b,crs){
  const legs=[];
  crs.forEach(c=>{ legs.push({t:'walk',p:c.rev?c.cr.B:c.cr.A}); legs.push({t:'ferry',cr:c.cr,from:c.rev?1:0}); });
  legs.push({t:'walk',p:b}); return legs;
}

/* sạp hàng ở mỗi xóm */
const stalls=new Map();
function getStall(h,idx){
  if(stalls.has(idx)) return stalls.get(idx);
  const pos=dryNear(h,5.5,9,900+idx,7)||{x:h.x+6,z:h.z};
  const good=GOODS[idx%GOODS.length];
  const g=new THREE.Group(); g.position.set(pos.x,getGroundY(pos.x,pos.z),pos.z); g.rotation.y=rng(idx+77)()*6.28;
  [-0.95,0.95].forEach(x=>g.add(mk(new THREE.CylinderGeometry(0.04,0.04,1.8,6),0x78350f,x,0.9,0.5)));
  const can=mk(new THREE.BoxGeometry(2.4,0.06,1.5),[0xef4444,0x2563eb,0x16a34a,0xf59e0b][idx%4],0,1.85,0.35); can.rotation.x=0.18; g.add(can);
  g.add(mk(new THREE.BoxGeometry(1.8,0.5,0.7),0x92400e,0,0.25,0.75));
  for(let k=0;k<5;k++) g.add(mk(new THREE.SphereGeometry(0.13,8,8),good.c,-0.6+k*0.3,0.62,0.75+(k%2)*0.08));
  const host=createFarmerModel({shirtColor:[0xdb2777,0x16a34a,0x0284c7][idx%3],scale:1}); host.grp.position.set(0,0,0.1); host.grp.rotation.y=0; g.add(host.grp);
  g.scale.setScalar(CS*0.9); cultureGroup.add(g);
  const st={h,idx,good,x:pos.x,z:pos.z+0,host,front:{x:pos.x+Math.sin(g.rotation.y)*7,z:pos.z+Math.cos(g.rotation.y)*7},visitT:0};
  // điểm đứng giao dịch: phía trước sạp, trên đất khô
  for(const m of [1,-1]) for(let t=0;t<8;t++){ const a2=g.rotation.y+t*0.8*m, fx=pos.x+Math.sin(a2)*6.5, fz=pos.z+Math.cos(a2)*6.5; if(isSafeDryLand(fx,fz,0.03)){st.front={x:fx,z:fz}; t=9; m===1; break;} }
  addSpot(g,pos.x,pos.z,'🛖 Sạp '+good.n+' ('+h.province+')','🛒 Bán '+good.n+' · đổi hàng với xóm bên','“Xóm tui có '+good.n+' ngon nhứt vùng, ghé đổi hàng với tui nghen!”');
  stalls.set(idx,st); return st;
}

/* người đi buôn */
const traders=[];
function createTrader(i,A,B,crs){
  const kind=i%2?'woman':'man';
  const m=createFarmerModel({shirtColor:SHIRT_COLS[(i*3)%SHIRT_COLS.length],hasSickle:false,scale:WORLD_SCALE.shoreNpc});
  decorateFarmer(m,kind);
  const pole=mk(new THREE.CylinderGeometry(0.02,0.02,1.3,6),0x78350f,0,0.56,0); pole.rotation.z=Math.PI/2; m.rootPivot.add(pole);
  const baskets=[-1,1].map(s=>{ const b=new THREE.Group(); b.position.set(s*0.62,0.3,0);
    b.add(mk(new THREE.CylinderGeometry(0.17,0.12,0.14,10),0xd97706,0,0,0));
    const fr=[]; for(let k=0;k<3;k++){ const f=mk(new THREE.SphereGeometry(0.075,8,8),0xfacc15,(k-1)*0.07,0.1,(k%2)*0.05); b.add(f); fr.push(f);} 
    m.rootPivot.add(b); return fr; });
  const hello=emojiSprite('🙋',1.1); hello.visible=false; hello.position.set(0,1.6,0); m.rootPivot.add(hello);
  const deal=emojiSprite('🤝',1.1); deal.visible=false; deal.position.set(0,1.6,0); m.rootPivot.add(deal);
  farmerGroup.add(m.grp);
  const names=['Chú Bảy','Cô Hai','Anh Tư','Bà Năm','Ông Sáu','Chị Ba','Anh Chín','Cô Mười'];
  const tr={m,A,B,crs,side:0,x:A.front.x,z:A.front.z,rot:0,state:'trade',timer:2+i*1.3,legs:[],li:0,baskets,hello,deal,phase:i*1.7,
    goods:A.good,cur:A,
    spot:{x:A.front.x,z:A.front.z,name:'🛍️ '+names[i%names.length]+' lái buôn ('+A.h.province+' ⇄ '+B.h.province+')',action:'',quote:''}};
  setGoods(tr,tr.goods);
  cultureSpots.push(tr.spot); traders.push(tr);
}
function setGoods(tr,g){ tr.goods=g; tr.baskets.forEach(b=>b.forEach(f=>f.material.color.setHex(g.c))); }
function startTrip(tr){
  const from=tr.cur, to=tr.cur===tr.A?tr.B:tr.A;
  const crs=planCrossings(from.front,to.front);
  if(!crs){ tr.timer=6; return; }
  tr.dest=to; tr.legs=legsFor(from.front,to.front,crs); tr.li=0; tr.state='walk';
}
function ferryRequest(tr,cr,from){ cr.queue.push({tr,from}); tr.state='wait'; tr.waitCr=cr; }
function ferryTick(cr,time,dt){
  const sp=3.6;
  const moveTo=(p)=>{ const dx=p.x-cr.x, dz=p.z-cr.z, d=Math.hypot(dx,dz); if(d<0.15) return true; const s=Math.min(d,sp*dt); cr.x+=dx/d*s; cr.z+=dz/d*s; cr.rotY=Math.atan2(-dz,dx); return false; };
  if(cr.state==='idle'){ const q=cr.queue[0]; if(q) cr.state=(cr.at===q.from)?'load':'come'; }
  if(cr.state==='come'){ const q=cr.queue[0]; if(moveTo(cr.dock[q.from])){ cr.at=q.from; cr.state='load'; cr.loadT=0.8; } }
  else if(cr.state==='load'){ cr.loadT-=dt; if(cr.loadT<=0){ const q=cr.queue.shift(); cr.passenger=q.tr; cr.from=q.from; q.tr.state='ride'; cr.state='cross'; } }
  else if(cr.state==='cross'){ if(moveTo(cr.dock[1-cr.from])){ cr.at=1-cr.from; const p=cr.passenger; const pr=cr.pier[cr.at]; p.x=pr.x; p.z=pr.z; p.state='walk'; p.li++; cr.passenger=null; cr.state='idle'; } }
  cr.boat.position.set(cr.x,getWaterSurfaceY(cr.x,cr.z)+0.15+Math.sin(time*1.6+cr.ph)*0.04,cr.z);
  if(cr.rotY!==undefined) cr.boat.rotation.y=cr.rotY;
  cr.boat.rotation.z=Math.sin(time*1.2+cr.ph)*0.03;
}
function traderTick(tr,time,dt){
  const m=tr.m, S=tr.spot;
  m.leftLegPivot.rotation.x*=0.85; m.rightLegPivot.rotation.x*=0.85;
  tr.hello.visible=tr.state==='wait'; tr.deal.visible=tr.state==='trade' && tr.timer>0.5 && tr.cur!==null && tr.visitedOnce;
  const nxt=(tr.cur===tr.A?tr.B:tr.A);
  if(tr.state==='trade'){
    S.action='🤝 Đang đổi '+tr.goods.n+' với xóm '+tr.cur.h.province; S.quote='“Tui gánh '+tr.goods.n+' tới đổi hàng nè, hai bên đều có lợi hén!”';
    tr.timer-=dt; m.rightArmPivot.rotation.x=-0.7+Math.sin(time*4+tr.phase)*0.3;
    const hs=tr.cur.host; hs.rightArmPivot.rotation.x=-1.2+Math.sin(time*5)*0.4;
    if(tr.timer<=0){ if(tr.visitedOnce) setGoods(tr,nxt.good===tr.goods?GOODS[(GOODS.indexOf(tr.goods)+1)%GOODS.length]:nxt.good); startTrip(tr); }
  }
  else if(tr.state==='walk'){
    const leg=tr.legs[tr.li];
    if(!leg){ tr.cur=tr.dest; tr.state='trade'; tr.timer=4.5; tr.visitedOnce=true; setGoods(tr,tr.cur===tr.A?tr.B.good:tr.A.good); }
    else if(leg.t==='ferry'){ ferryRequest(tr,leg.cr,leg.from); }
    else {
      const dx=leg.p.x-tr.x, dz=leg.p.z-tr.z, d=Math.hypot(dx,dz);
      if(d<0.8){ tr.li++; }
      else { const sp=4.4; tr.x+=dx/d*sp*dt; tr.z+=dz/d*sp*dt; tr.rot=Math.atan2(dx,dz);
        const w=time*9+tr.phase; m.leftLegPivot.rotation.x=Math.sin(w)*0.6; m.rightLegPivot.rotation.x=-Math.sin(w)*0.6; m.leftArmPivot.rotation.x=-Math.sin(w)*0.4; }
      S.action='🛒 Gánh '+tr.goods.n+' đi giao thương sang xóm '+nxt.h.province; S.quote='“Gánh '+tr.goods.n+' sang xóm bên đổi '+nxt.good.n+', gặp sông thì chờ đò thôi!”';
    }
  }
  else if(tr.state==='wait'){
    S.action='⏳ Đứng bến chờ đò rước qua sông'; S.quote='“Đò ơi… cho tui quá giang với!”';
    m.rightArmPivot.rotation.x=-2.6+Math.sin(time*6)*0.3; m.headPivot.rotation.x=0;
    const cr=tr.waitCr, pr=cr.pier[cr.queue.length&&cr.queue[0].tr===tr?cr.queue[0].from:(cr.at)];
    const q=cr.queue.find(o=>o.tr===tr); if(q){ const p=cr.pier[q.from]; tr.rot=Math.atan2(cr.dock[q.from].x-tr.x,cr.dock[q.from].z-tr.z); }
  }
  else if(tr.state==='ride'){
    const cr=tr.waitCr; S.action='🚣 Đang ngồi đò qua sông'; S.quote='“Đò ngang chở khách qua sông — vừa đi vừa ngắm phù sa.”';
    const c=Math.cos(cr.boat.rotation.y), s=-Math.sin(cr.boat.rotation.y);
    tr.x=cr.x+c*0.45*CS*0.75; tr.z=cr.z+s*0.45*CS*0.75; tr.rot=Math.atan2(cr.dx*(cr.from?-1:1),cr.dz*(cr.from?-1:1));
    m.leftLegPivot.rotation.x=-1.3; m.rightLegPivot.rotation.x=-1.3; m.rightArmPivot.rotation.x=-0.2;
  }
  const onBoat=tr.state==='ride';
  const gy=onBoat?(getWaterSurfaceY(tr.x,tr.z)+0.5):getGroundY(tr.x,tr.z)+(tr.state==='walk'?Math.abs(Math.sin(time*9+tr.phase))*0.05:0);
  m.grp.position.set(tr.x,gy,tr.z); m.grp.rotation.y=tr.rot;
  S.x=tr.x; S.z=tr.z;
}
{
  const n=houses.length, used=new Set();
  const TR=Math.min(8,n);
  for(let i=0;i<TR;i++){
    const ia=(i*5+1)%n; const ha=houses[ia];
    const cand=houses.map((h,j)=>({h,j,d:Math.hypot(h.x-ha.x,h.z-ha.z)})).filter(o=>o.j!==ia&&o.h.provIdx!==ha.provIdx&&o.d<150).sort((p,q)=>p.d-q.d).slice(0,8);
    const sa=getStall(ha,ia);
    let pick=null;
    for(const c of cand){
      const sb=getStall(c.h,c.j); const crs=planCrossings(sa.front,sb.front);
      if(!crs) continue; const wantCross=(i%2===0);
      if(!pick || (wantCross && crs.length>0 && pick.crs.length===0)) pick={sb,crs};
      if(wantCross? crs.length>0 : crs.length===0) { pick={sb,crs}; break; }
    }
    if(pick) createTrader(i,sa,pick.sb,pick.crs);
  }
  cultureTick.push((time,dt)=>{ crossings.forEach(cr=>ferryTick(cr,time,dt)); traders.forEach(tr=>traderTick(tr,time,dt)); });
}

/* ---------- KÍNH LÚP / PHÓNG TO NHANH ---------- */
let magOn=false, fly=null, spotCursor=-1;
const lensEl=document.getElementById('lens');
function flyTo(tx,tz,dist,dirV){
  const tgt=new THREE.Vector3(tx,getGroundY(tx,tz)||0,tz);
  const from=cam.position.clone().sub(ctl.target); 
  const dir0=from.clone().normalize(), dir1=(dirV||dir0).clone().normalize();
  fly={t:0,dur:1.0,t0:ctl.target.clone(),t1:tgt,d0:from.length(),d1:dist,dir0,dir1};
  userMoved=true;
}
function stepFly(dt){
  if(!fly) return;
  fly.t=Math.min(1,fly.t+dt/fly.dur); const k=fly.t*fly.t*(3-2*fly.t);
  const tg=fly.t0.clone().lerp(fly.t1,k), d=fly.d0+(fly.d1-fly.d0)*k;
  const dir=fly.dir0.clone().lerp(fly.dir1,k).normalize();
  ctl.target.copy(tg); cam.position.copy(tg).addScaledVector(dir,d);
  if(fly.t>=1) fly=null;
}
function setMag(on){
  magOn=on; document.getElementById('t-mag').classList.toggle('on',on);
  lensEl.style.display='none'; ren.domElement.style.cursor=on?'zoom-in':'grab';
}
document.getElementById('t-mag').onclick=()=>setMag(!magOn);
document.getElementById('t-home').onclick=()=>{ userMoved=false; if(frameInfo) flyTo(frameInfo.tgt.x,frameInfo.tgt.z,frameInfo.d,frameInfo.dir); };
document.getElementById('t-in').onclick=()=>{ const d=cam.position.distanceTo(ctl.target); flyTo(ctl.target.x,ctl.target.z,Math.max(ctl.minDistance+4,d*0.7)); };
document.getElementById('t-out').onclick=()=>{ const d=cam.position.distanceTo(ctl.target); flyTo(ctl.target.x,ctl.target.z,Math.min(ctl.maxDistance,d*1.8)); };
document.getElementById('t-tour').onclick=()=>{
  if(!cultureSpots.length) return;
  spotCursor=(spotCursor+1)%cultureSpots.length; const s=cultureSpots[spotCursor];
  flyTo(s.x,s.z,55); pinnedNpc={x:s.x,z:s.z,name:s.name,action:s.action,quote:s.quote}; pinnedTimer=7.0;
};
ren.domElement.addEventListener('pointermove',e=>{
  if(!magOn||e.buttons){lensEl.style.display='none';return;}
  const r=ren.domElement.getBoundingClientRect(); lensEl.style.display='block';
  lensEl.style.left=(e.clientX-r.left)+'px'; lensEl.style.top=(e.clientY-r.top)+'px';
});
ren.domElement.addEventListener('pointerleave',()=>{lensEl.style.display='none';});
let magDown=null;
ren.domElement.addEventListener('pointerdown',e=>{magDown=[e.clientX,e.clientY];});
ren.domElement.addEventListener('pointerup',e=>{
  if(!magOn||!magDown||Math.hypot(e.clientX-magDown[0],e.clientY-magDown[1])>5) return;
  const h=pick(e); if(!h) return;
  const d=cam.position.distanceTo(ctl.target);
  flyTo(h.x,h.z,d>90?58:Math.max(ctl.minDistance+2,d*0.75));
});
ren.domElement.addEventListener('dblclick',e=>{ const h=pick(e); if(h) flyTo(h.x,h.z,58); });

/* ---------- VÒNG LẶP HOẠT HỌA ---------- */
const clock=new THREE.Clock();
(function loop(){
  requestAnimationFrame(loop);
  const dt=Math.min(clock.getDelta(),.05);
  U.uTime.value+=dt; const time=U.uTime.value;
  U.uCamPos.value.copy(cam.position);

  for(let i=0;i<13;i++){tgt[i]=i===hov?3.6:(i===selP?2.0:0); lift[i]+=(tgt[i]-lift[i])*.14; U.uLift.value[i]=lift[i]; if(bGroups[i])bGroups[i].position.y=lift[i]}

  mouseDrag.lerp(targetDrag, Math.min(1, dt*14));
  targetDrag.multiplyScalar(0.84);
  riceU.uMouseDrag.value.copy(mouseDrag);
  riceU.uPush.value+=((hit&&hit.p<13?1:0)-riceU.uPush.value)*Math.min(1,dt*12);
  if(hit)riceU.uMouse.value.set(hit.x,hit.z,12.0);

  houses.forEach(h=>{ h.obj.position.set(h.x, getHouseAnchorY(h.x, h.z, 6.4), h.z); });

  let bestChat = null;

  // Đò chở khách lướt dọc sông & tự quay đầu khi tới ranh giới
  riverFerries.forEach(fr=>{
    if (fr.turning > 0) {
      fr.turning = Math.max(0, fr.turning - dt);
      fr.heading += Math.PI * dt; // Quay vòng 180 độ mượt trong 1 giây
      fr.grp.rotation.y = fr.heading;
      fr.rowerPivot.rotation.z = Math.sin(time*3.2 + fr.phase)*0.12;
      fr.oarPivot.rotation.z = Math.sin(time*3.2 + fr.phase)*0.45;
      return;
    }

    const i0=fr.seg, i1=Math.min(fr.pts.length-1, i0+1);
    const p0=fr.pts[i0], p1=fr.pts[i1];
    const len=Math.hypot(p1.x-p0.x, p1.z-p0.z) || 1;
    fr.t += (fr.speed * dt / len) * fr.dir;

    if(fr.t >= 1){
      fr.t=0; fr.seg++;
      if(isBoatAtBoundary(fr.pts[fr.seg].x, fr.pts[fr.seg].z, fr.seg, fr.pts.length, 1)){
        fr.seg = Math.max(1, fr.seg - 1);
        fr.dir = -1;
        fr.t = 0.95;
        fr.turning = 1.0;
        return;
      }
    } else if(fr.t <= 0){
      fr.t=1; fr.seg--;
      if(isBoatAtBoundary(fr.pts[Math.max(0, fr.seg)].x, fr.pts[Math.max(0, fr.seg)].z, fr.seg, fr.pts.length, -1)){
        fr.seg = Math.min(fr.pts.length - 4, fr.seg + 1);
        fr.dir = 1;
        fr.t = 0.05;
        fr.turning = 1.0;
        return;
      }
    }

    const c0=fr.pts[fr.seg], c1=fr.pts[Math.min(fr.pts.length-1, fr.seg+1)];
    const fx=c0.x+(c1.x-c0.x)*fr.t, fz=c0.z+(c1.z-c0.z)*fr.t;
    const wy=getWaterSurfaceY(fx, fz);
    fr.grp.position.set(fx, wy + 0.18 + Math.sin(time*2.2 + fr.phase)*0.04, fz);

    const dx=(c1.x-c0.x)*fr.dir, dz=(c1.z-c0.z)*fr.dir;
    fr.heading = Math.atan2(-dz, dx);
    fr.grp.rotation.y = fr.heading;

    fr.rowerPivot.rotation.z=Math.sin(time*3.2 + fr.phase)*0.12;
    fr.oarPivot.rotation.z=Math.sin(time*3.2 + fr.phase)*0.45;
    fr.oarPivot.rotation.y=Math.cos(time*3.2 + fr.phase)*0.28;

    const dCam=Math.hypot(fx-cam.position.x, fz-cam.position.z);
    if(!bestChat || dCam < bestChat.distCam){
      bestChat={x:fx, z:fz, name:'🚣 '+fr.name, action:fr.action, quote:fr.quote, distCam:dCam};
    }
  });

  // Cập nhật 26 NPC nông dân tự động di chuyển, gặt lúa, vác lúa & trò chuyện
  let activeChatPairs = npcs.filter(n=>n.state==='chat').length / 2;
  for(let i=0;i<npcs.length;i++){
    const a=npcs[i];
    if(a.chatCooldown>0) a.chatCooldown-=dt;
    if(activeChatPairs < 1 && a.state==='wander' && a.chatCooldown<=0){
      for(let j=i+1;j<npcs.length;j++){
        const b=npcs[j];
        if(b.state==='wander' && b.chatCooldown<=0 && Math.hypot(a.x-b.x, a.z-b.z)<5.5){
          const dur=5.0 + Math.random()*2.0;
          a.state='chat'; a.timer=dur; a.chatPartner=b; a.chatCooldown=26.0;
          b.state='chat'; b.timer=dur; b.chatPartner=a; b.chatCooldown=26.0;
          activeChatPairs++;
          break;
        }
      }
    }
  }

  npcs.forEach(npc=>{
    const m=npc.model;
    npc.timer-=dt;
    m.rootPivot.rotation.x*=0.85; m.rootPivot.rotation.z*=0.85; m.headPivot.rotation.x*=0.85;

    if(npc.state==='wander' || npc.state==='deliver'){
      const dx=npc.tx-npc.x, dz=npc.tz-npc.z, dist=Math.hypot(dx,dz);
      if(dist < 0.75){
        if(npc.state==='deliver'){ m.carriedSheaf.visible=false; npc.state='rest'; npc.timer=2.5+Math.random()*2.0; }
        else {
          const k=cellAt(npc.x, npc.z);
          if(k>=0 && F.pad[2*k]>0.35){ npc.state='harvest'; npc.timer=4.0+Math.random()*2.5; }
          else { npc.state='rest'; npc.timer=2.2+Math.random()*2.0; }
        }
      } else {
        const speed = (npc.state==='deliver' ? 3.4 : 2.8) * WORLD_SCALE.ratio;
        const nx=npc.x+(dx/dist)*speed*dt, nz=npc.z+(dz/dist)*speed*dt;
        if(isSafeDryLand(nx, nz, 0.036)){ npc.x=nx; npc.z=nz; npc.rot=Math.atan2(dx, dz); }
        else pickNextTarget(npc);

        const walk=time*9.0 + npc.phase;
        m.leftLegPivot.rotation.x=Math.sin(walk)*0.62; m.rightLegPivot.rotation.x=-Math.sin(walk)*0.62;
        m.leftArmPivot.rotation.x=-Math.sin(walk)*0.45;
        m.rightArmPivot.rotation.x=npc.state==='deliver' ? -1.1 : Math.sin(walk)*0.45;
      }
    }
    else if(npc.state==='harvest'){
      m.leftLegPivot.rotation.x*=0.8; m.rightLegPivot.rotation.x*=0.8;
      const cyc=(time*2.2 + npc.phase)%(Math.PI*2), bend=0.5 - 0.5*Math.cos(cyc);
      m.rootPivot.rotation.x=bend*0.95; m.headPivot.rotation.x=-bend*0.40;
      const slash=Math.sin(cyc*3.0)*bend;
      m.rightArmPivot.rotation.x=-0.70 - bend*0.75 + slash*0.65; m.rightArmPivot.rotation.y=slash*0.65;
      m.leftArmPivot.rotation.x=-0.55 - bend*0.60;
      if(npc.timer<=0){
        m.carriedSheaf.visible=true; npc.state='deliver';
        npc.tx=npc.home.x + (Math.random()-0.5)*3.0; npc.tz=npc.home.z + 4.5;
      }
    }
    else if(npc.state==='chat'){
      m.leftLegPivot.rotation.x*=0.8; m.rightLegPivot.rotation.x*=0.8;
      const p=npc.chatPartner;
      if(p){
        npc.rot=Math.atan2(p.x-npc.x, p.z-npc.z);
        const talk=time*4.2 + npc.phase;
        if(npc.id < p.id){
          m.rightArmPivot.rotation.x=-1.25 + Math.sin(talk)*0.52;
          m.rightArmPivot.rotation.z=-0.32 + Math.cos(talk*0.8)*0.22;
          m.rootPivot.rotation.z=Math.sin(talk*0.6)*0.08;
          const dCam = Math.hypot(npc.x-cam.position.x, npc.z-cam.position.z);
          if(!bestChat || dCam < bestChat.distCam){
            bestChat = {
              x:(npc.x+p.x)*0.5, z:(npc.z+p.z)*0.5,
              name:'💬 '+npc.name,
              action:STATE_LABELS.chat,
              quote:npc.quote,
              distCam:dCam
            };
          }
        } else {
          m.headPivot.rotation.x=Math.max(0, Math.sin(talk-1.0))*0.42;
          m.leftArmPivot.rotation.x=-0.35 + Math.max(0, Math.sin(talk-1.0))*0.30;
        }
      }
      if(npc.timer<=0){ npc.chatPartner=null; npc.state='wander'; pickNextTarget(npc); }
    }
    else if(npc.state==='rest'){
      m.leftLegPivot.rotation.x*=0.8; m.rightLegPivot.rotation.x*=0.8;
      const idle=time*2.0 + npc.phase;
      m.rightArmPivot.rotation.x=-0.25 + Math.sin(idle)*0.15; m.leftArmPivot.rotation.x=-0.25 - Math.sin(idle)*0.15;
      if(npc.timer<=0){ npc.state='wander'; pickNextTarget(npc); }
    }

    const gy=getGroundY(npc.x, npc.z);
    const bob=(npc.state==='wander'||npc.state==='deliver') ? Math.abs(Math.sin(time*9.0+npc.phase))*0.06 : 0;
    m.grp.position.set(npc.x, gy + bob, npc.z);
    m.grp.rotation.y=npc.rot;
  });

  // Bong bóng câu chuyện người nông dân (ưu tiên NPC vừa rê/bấm chuột vào)
  if (pinnedTimer > 0) pinnedTimer -= dt;
  else pinnedNpc = null;

 const activeBubble = pinnedNpc || (bestChat && bestChat.distCam < 440 ? bestChat : null);
if(activeBubble){
  const gy=getGroundY(activeBubble.x, activeBubble.z);
  v3.set(activeBubble.x, gy+5.2, activeBubble.z).project(cam);
  if(v3.z<1 && Math.abs(v3.x)<1.02 && Math.abs(v3.y)<1.02){
    bubbleEl.style.left=((v3.x*.5+.5)*box.clientWidth)+'px';
    bubbleEl.style.top=((-v3.y*.5+.5)*box.clientHeight)+'px';
    bubbleEl.querySelector('.bh').textContent=activeBubble.name;
    bubbleEl.querySelector('.bq').textContent=activeBubble.quote;
    bubbleEl.style.display='block';
  } else bubbleEl.style.display='none';
} else bubbleEl.style.display='none';
  // Máy cày chạy giới hạn trong thửa ruộng
  tractors.forEach(tr=>{
    const pA=tr.pts[tr.curSeg], pB=tr.pts[(tr.curSeg+1)%tr.pts.length];
    const segLen=Math.hypot(pB.x-pA.x, pB.z-pA.z)||1, stepDist=tr.speed*dt;
    const nextDist = tr.distOnSeg + stepDist;
    const checkT = Math.min(1.0, (nextDist + 1.5)/segLen);
    const lookX = pA.x + (pB.x - pA.x)*checkT, lookZ = pA.z + (pB.z - pA.z)*checkT;

    if(!isSafeDryLand(lookX, lookZ, 0.038) || nextDist >= segLen){
      tr.distOnSeg = 0;
      tr.curSeg = (tr.curSeg + 1) % tr.pts.length;
    } else {
      tr.distOnSeg = nextDist;
    }

    const nA=tr.pts[tr.curSeg], nB=tr.pts[(tr.curSeg+1)%tr.pts.length], t=tr.distOnSeg/(Math.hypot(nB.x-nA.x, nB.z-nA.z)||1);
    const curX=nA.x+(nB.x-nA.x)*t, curZ=nA.z+(nB.z-nA.z)*t;
    const heading=Math.atan2(nB.x-nA.x, nB.z-nA.z);
    tr.grp.position.set(curX, getGroundY(curX, curZ)+Math.sin(time*16)*0.015, curZ);
    tr.grp.rotation.y=heading;
    tr.rwL.rotation.x+=stepDist/(0.26*WORLD_SCALE.tractor); tr.rwR.rotation.x+=stepDist/(0.26*WORLD_SCALE.tractor);
    tr.fwL.rotation.x+=stepDist/(0.17*WORLD_SCALE.tractor); tr.fwR.rotation.x+=stepDist/(0.17*WORLD_SCALE.tractor);

    tr.spawnTimer += dt;
    if(tr.spawnTimer > 0.32){
      tr.spawnTimer = 0;
      spawnPlowedRice(curX - Math.sin(heading)*3.8*WORLD_SCALE.ratio, curZ - Math.cos(heading)*3.8*WORLD_SCALE.ratio, heading);
    }
  });

  plowedRicePool.forEach(item=>{
    if(!item.active) return;
    item.age += dt;
    if(item.age >= item.maxAge){ item.active=false; item.mesh.visible=false; return; }
    const grow = Math.min(1.0, item.age*2.2) * (1.0 - smooth(item.maxAge-1.5, item.maxAge, item.age));
    item.mesh.position.set(item.x, getGroundY(item.x, item.z), item.z);
    item.mesh.scale.setScalar(WORLD_SCALE.plowRice * grow);
  });

  // Thuyền câu cá tự quay đầu 180° khi tới ranh giới sông/biển/biên giới
  fishingBoats.forEach(bt=>{
    if (bt.turning > 0) {
      bt.turning = Math.max(0, bt.turning - dt);
      bt.heading += Math.PI * dt;
      bt.grp.rotation.y = bt.heading;
      bt.armPivot.rotation.z = Math.sin(time*2.0+bt.phase)*0.12;
      return;
    }

    const i0=bt.seg, i1=Math.min(bt.pts.length-1, i0+1);
    const p0=bt.pts[i0], p1=bt.pts[i1];
    const len=Math.hypot(p1.x-p0.x, p1.z-p0.z) || 1;
    bt.t += (bt.speed * dt / len) * bt.dir;

    if(bt.t >= 1){
      bt.t=0; bt.seg++;
      if(isBoatAtBoundary(bt.pts[bt.seg].x, bt.pts[bt.seg].z, bt.seg, bt.pts.length, 1)){
        bt.seg = Math.max(1, bt.seg - 1);
        bt.dir = -1;
        bt.t = 0.95;
        bt.turning = 1.0;
        return;
      }
    } else if(bt.t <= 0){
      bt.t=1; bt.seg--;
      if(isBoatAtBoundary(bt.pts[Math.max(0, bt.seg)].x, bt.pts[Math.max(0, bt.seg)].z, bt.seg, bt.pts.length, -1)){
        bt.seg = Math.min(bt.pts.length - 4, bt.seg + 1);
        bt.dir = 1;
        bt.t = 0.05;
        bt.turning = 1.0;
        return;
      }
    }

    const c0=bt.pts[bt.seg], c1=bt.pts[Math.min(bt.pts.length-1, bt.seg+1)];
    const bx=c0.x+(c1.x-c0.x)*bt.t, bz=c0.z+(c1.z-c0.z)*bt.t;
    const wy=getWaterSurfaceY(bx, bz);
    bt.grp.position.set(bx, wy + 0.18 + Math.sin(time*2.6+bt.phase)*0.06, bz);
    const dx=(c1.x-c0.x)*bt.dir, dz=(c1.z-c0.z)*bt.dir;
    bt.heading = Math.atan2(-dz, dx);
    bt.grp.rotation.y = bt.heading;
    bt.armPivot.rotation.z=Math.sin(time*2.0+bt.phase)*0.12;
  });

  jumpingFishes.forEach(jf=>{
    const localT = (time + jf.offset) % jf.cycle;
    const jumpDur = 0.95;
    const baseY = getWaterSurfaceY(jf.x, jf.z) + 0.08;
    if(localT < jumpDur){
      const u = localT / jumpDur;
      const arcY = Math.sin(u * Math.PI) * 2.5;
      const arcX = (u - 0.5) * 2.8;
      jf.fish.visible = true;
      jf.fish.position.set(jf.x + arcX, baseY + arcY, jf.z);
      jf.fish.rotation.z = (0.5 - u) * 1.8;
      jf.ring.visible = true;
      jf.ring.position.set(jf.x + (u<0.5?-1.4:1.4), baseY + 0.04, jf.z);
      const s = 0.8 + (u<0.5 ? u*2 : (u-0.5)*2)*3.6;
      jf.ring.scale.setScalar(s);
      jf.ring.material.opacity = 0.78 * (1 - ((u<0.5 ? u*2 : (u-0.5)*2)));
    } else {
      jf.fish.visible = false;
      jf.ring.visible = false;
    }
  });

  // Đàn cò bay lên khi rê chuột
  flocks.forEach(fl=>{
    if(fl.state==='flying'){
      fl.t+=dt/fl.flightDuration; if(fl.t>=1.0){fl.state='roosting'; fl.t=0;}
      const t=fl.t, angle=fl.baseAngle+t*Math.PI*2, radius=14.0+Math.sin(t*Math.PI)*8.0, flyH=Math.sin(t*Math.PI)*18.0;
      const vx = -Math.sin(angle), vz = Math.cos(angle);
      const heading = Math.atan2(vx, vz);
      fl.birds.forEach(b=>{
        const bx=fl.homeX+Math.cos(angle)*radius+b.ox, bz=fl.homeZ+Math.sin(angle)*radius+b.oz;
        b.grp.position.set(bx, getGroundY(bx,bz)+flyH+b.altOff, bz);
        b.grp.rotation.y=heading;
        const flap=Math.sin(time*14+b.phase)*0.62; b.wingL.rotation.z=flap; b.wingR.rotation.z=-flap;
      });
    } else {
      fl.birds.forEach(b=>{
        const bx=fl.homeX+b.ox, bz=fl.homeZ+b.oz;
        b.grp.position.set(bx, getGroundY(bx,bz), bz);
        b.neckPivot.rotation.x=Math.pow(Math.max(0, Math.sin((time*1.6+b.phase)%(Math.PI*2))), 4)*0.85;
      });
    }
  });

  if(alertTimer>0){alertTimer-=dt; if(alertTimer<=0) storkAlert.style.display='none';}
  clouds.forEach(c=>{c.position.x+=.06; if(c.position.x>540)c.position.x=-540});
  cultureTick.forEach(f=>f(time,dt)); stepFly(dt);
  ctl.update();
  composer.render();
})();
</script>"""


def render_map(summ: pd.DataFrame, title: str, height: int = 680):
    geo = json.load(open(ROOT / "data" / "mekong_provinces.geojson", encoding="utf-8"))
    riv = json.load(open(ROOT / "data" / "mekong_rivers.geojson", encoding="utf-8"))
    lib_path = ROOT / "terrain_lib_4.js" if (ROOT / "terrain_lib_4.js").exists() else ROOT / "terrain_lib.js"
    lib = lib_path.read_text(encoding="utf-8")
    stats = {r["province"]: r for r in summ.to_dict("records")}
    for ft in geo["features"]:
        s = stats.get(ft["properties"]["province"])
        ft["properties"]["active"] = int(s is not None)
        ft["properties"]["province_new"] = None if s is None else s.get("province_new")
        for c in STAT_COLS:
            ft["properties"][c] = None if s is None or c not in s or pd.isna(s[c]) else float(s[c])
    dump = lambda o: json.dumps(o, allow_nan=False).replace("</", "<\\/")
    html = (HTML.replace("__LIB__", lib).replace("__GEO__", dump(geo))
                .replace("__RIV__", dump(riv)).replace("__TITLE__", json.dumps(title)))
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height)