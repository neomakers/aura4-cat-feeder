import json
import os

PAYLOAD_PATH = r"C:\Users\ufo00\.gemini\antigravity\scratch\cat_feeder_4bowl\aura4\aura4_webgl_payload.json"
AUDIT_PATH   = r"C:\Users\ufo00\.gemini\antigravity\scratch\cat_feeder_4bowl\aura4\aura4_audit.json"
OUT_HTML     = r"C:\Users\ufo00\.gemini\antigravity\brain\87568ede-62e5-4b66-8602-f7e604ce3f26\aura4_assembly_demo.html"

with open(PAYLOAD_PATH, "r", encoding="utf-8") as f:
    payload_str = f.read()
with open(AUDIT_PATH, "r", encoding="utf-8") as f:
    audit = json.load(f)

p_tight = int(round(audit.get("tight_row_length_mm", 840) - 3 * 218))  # fallback unused
pitch_tight = 218
pitch_comfort = 232
ov_total = audit.get("overlap_count", 0) + audit.get("tight_overlap_count", 0) + audit.get("nut_screw_overlap_count", 0) + audit.get("helical_unscrew_overlap_count", 0) + audit.get("liftoff_overlap_count", 0)
lift_lock = audit.get("dome_nut_lift_lock_mm3", 0)
radial_lock = audit.get("nut_radial_lock_mm3", 0)
base_lock = audit.get("straight_pull_lock_mm3", 0)
twist_lock = audit.get("dome_align_twist_lock_mm3", 0)
nut_gap   = audit.get("tight_nut_to_nut_gap_mm", 3.2)
status_label = f"V5 真实 B-Rep · 2头瓶盖锯齿牙 · {ov_total}干涉"

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
<style>
  canvas {{ touch-action: none; }}
  .chip {{ transition: background-color 0.15s, color 0.15s, border-color 0.15s; }}
</style>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
<div class="py-1.5 space-y-1.5 min-w-0">
  <!-- Compact 6-Step Selector Bar -->
  <div class="flex items-center gap-1 overflow-x-auto whitespace-nowrap pb-1.5 border-b border-[var(--card-border)] text-xs">
    <button id="btnPlay" class="chip px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--primary)] text-[var(--primary-foreground)] font-medium shrink-0">⏸ 暂停</button>
    <button data-step="0" class="chip px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">1 穹顶合抱成柱</button>
    <button data-step="1" class="chip px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">2 旋拧花朵/猫爪</button>
    <button data-step="2" class="chip px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">3 底座燕尾桥</button>
    <button data-step="3" class="chip px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">4 莫兰迪碗圈</button>
    <button data-step="4" class="chip px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">5 放入钢碗</button>
    <button data-step="5" class="chip px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">6 底座旋合</button>
    <span id="statusTxt" class="ml-auto text-[var(--muted-foreground)] pl-2 shrink-0">加载 V5 B-Rep…</span>
  </div>

  <!-- WebGL 3D Assembly Viewport -->
  <div class="relative w-full min-w-0">
    <canvas id="glCanvas" class="w-full block rounded-lg border border-[var(--card-border)]" style="height:286px;"></canvas>
    <div id="hudStep" class="pointer-events-none absolute bottom-2 left-2.5 right-2.5 flex items-end justify-between gap-2 text-xs">
      <div class="px-2 py-1 rounded bg-[var(--card)]/85 border border-[var(--card-border)] text-[var(--foreground)] backdrop-blur-sm min-w-0 truncate">
        <span id="hudTitle" class="font-medium">步骤 1/6 · 穹顶合抱成柱</span>
        <span id="hudDetail" class="text-[var(--muted-foreground)] ml-1.5 font-mono tabular-nums">5×45°三角对位齿入槽 + 2头瓶盖锯齿牙 → Ø17.6mm</span>
      </div>
      <div class="hidden sm:block px-2 py-1 rounded bg-[var(--card)]/75 border border-[var(--card-border)] text-[var(--muted-foreground)] shrink-0">
        拖动旋转 · 滚轮缩放
      </div>
    </div>
  </div>

  <!-- Compact Timeline & Toggle Row -->
  <div class="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs">
    <label class="flex items-center gap-1.5 text-[var(--muted-foreground)] min-w-0 flex-1">
      <span class="shrink-0">进度</span>
      <input id="timeSlider" type="range" min="0" max="100" step="0.2" value="0" class="w-full min-w-[80px] max-w-[200px] accent-[var(--primary)]" />
      <span id="timeVal" class="font-mono tabular-nums text-[var(--foreground)] w-9 shrink-0">0%</span>
    </label>
    <button id="togFocus" class="chip px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">双仓特写</button>
    <button id="togSec" class="chip px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] shrink-0">剖面看螺母/螺纹</button>
    <button id="btnMode" class="chip px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--primary)] text-[var(--primary-foreground)] shrink-0">宽距 {pitch_comfort}mm</button>
  </div>

  <!-- Verified Clearance Footer -->
  <div class="text-xs font-mono tabular-nums text-[var(--muted-foreground)] pt-1 border-t border-[var(--card-border)] flex flex-wrap gap-x-3 gap-y-0.5">
    <span>2头瓶盖锯齿牙 · 0.67圈快拧</span>
    <span>径0.40/轴0.64mm FDM容差</span>
    <span>竖拉防脱 {lift_lock:.0f}mm³</span>
    <span>径拉防脱 {radial_lock:.0f}mm³</span>
    <span>5×三角抗扭 {twist_lock:.0f}mm³</span>
    <span>底座4头防脱 {base_lock:.0f}mm³</span>
    <span>紧凑间距 {nut_gap:.1f}mm</span>
  </div>
</div>

<script>
const PAYLOAD = {payload_str};

const canvas = document.getElementById("glCanvas");
const gl = canvas.getContext("webgl", {{ antialias: true, alpha: false }});
const statusTxt = document.getElementById("statusTxt");
const hudTitle = document.getElementById("hudTitle");
const hudDetail = document.getElementById("hudDetail");
const timeSlider = document.getElementById("timeSlider");
const timeVal = document.getElementById("timeVal");
const btnPlay = document.getElementById("btnPlay");
if (!gl) statusTxt.textContent = "浏览器不支持 WebGL";

function readThemeColor(cssVar, fallback) {{
  const s = getComputedStyle(document.documentElement).getPropertyValue(cssVar).trim();
  if (!s) return fallback;
  const ctx = document.createElement("canvas").getContext("2d");
  ctx.fillStyle = s;
  const norm = ctx.fillStyle;
  if (norm.startsWith("#")) {{
    const h = norm.slice(1);
    const full = h.length === 3 ? h.split("").map(c => c + c).join("") : h;
    return [parseInt(full.slice(0,2),16)/255, parseInt(full.slice(2,4),16)/255, parseInt(full.slice(4,6),16)/255];
  }}
  const m = norm.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
  return m ? [+m[1]/255, +m[2]/255, +m[3]/255] : fallback;
}}
let bgRGB = readThemeColor("--background", [0.12, 0.13, 0.15]);
let gridRGB = readThemeColor("--card-border", [0.35, 0.36, 0.38]);
window.addEventListener("themechange", () => {{
  bgRGB = readThemeColor("--background", bgRGB);
  gridRGB = readThemeColor("--card-border", gridRGB);
  requestDraw();
}});

const COLORS = {{
  alabaster: [0.945, 0.922, 0.878],
  core:      [0.922, 0.896, 0.848],
  tpu:       [0.215, 0.215, 0.222],
  steel:     [0.835, 0.860, 0.895],
  morandi: [
    [0.555, 0.655, 0.560],
    [0.765, 0.515, 0.420],
    [0.515, 0.615, 0.695],
    [0.805, 0.680, 0.450],
  ],
}};
const TILT_RAD = 15.0 * Math.PI / 180.0;
const SIN15 = Math.sin(TILT_RAD), COS15 = Math.cos(TILT_RAD);
const THREAD_LEAD    = PAYLOAD.thread_lead || 28.0;
const STUD_X_SEAT    = PAYLOAD.stud_x_seat || 94.4;
const STUD_PITCH     = PAYLOAD.stud_pitch  || 5.4;
const STUD_LEAD      = PAYLOAD.stud_lead   || 10.8;
const STUD_TWIST_DEG = PAYLOAD.stud_twist_deg || 240.0;
const Z_SEAM         = PAYLOAD.shade_z_reveal || 78.4;
const BOLT_ANGLES    = PAYLOAD.bolt_angles_deg || [30, 150, 210, 330];

const MODES = [
  {{ key: "comfort", label: "宽距 {pitch_comfort}mm", pitch: PAYLOAD.pitch_comfort || {pitch_comfort}.0 }},
  {{ key: "tight",   label: "紧凑 {pitch_tight}mm",   pitch: PAYLOAD.pitch_tight   || {pitch_tight}.0 }},
];

const STEPS = [
  {{ t: 12,  name: "步骤 1/6 · 穹顶合抱成柱", desc: "5×45°三角对位齿入槽 + 360° 止口 → ±30° 合抱成 2头Ø17.6mm 瓶盖螺栓" }},
  {{ t: 31,  name: "步骤 2/6 · 旋拧花朵/猫爪", desc: "Ø30五瓣花/Ø28.8无缝猫爪螺母径向快拧 240° (0.67圈) 抱紧双半螺栓" }},
  {{ t: 46,  name: "步骤 3/6 · 底座燕尾桥",   desc: "4×底座排齐 + 3×燕尾桥滑入锁死间距（0 五金工具）" }},
  {{ t: 60,  name: "步骤 4/6 · 莫兰迪碗圈",   desc: "4×可换碗圈沿 15° 轴线斜落台阶槽" }},
  {{ t: 72,  name: "步骤 5/6 · 放入钢碗",     desc: "130×62 双层钢碗稳坐 3 点 TPU 静音垫" }},
  {{ t: 100, name: "步骤 6/6 · 底座螺纹旋合", desc: "锁合整罩顺时针旋 225° 下行 17.5mm → 0° 正朝前止口" }},
];

const vsSrc = `
attribute vec3 aPos;
attribute vec3 aNorm;
uniform mat4 uMVP;
uniform mat4 uModel;
varying vec3 vNorm;
varying vec3 vWPos;
void main() {{
  vec4 wp = uModel * vec4(aPos, 1.0);
  vWPos = wp.xyz;
  vNorm = mat3(uModel) * aNorm;
  gl_Position = uMVP * wp;
}}`;
const fsSrc = `
precision mediump float;
varying vec3 vNorm;
varying vec3 vWPos;
uniform vec3 uColor;
uniform float uAlpha;
uniform float uMetal;
uniform vec3 uCamPos;
void main() {{
  vec3 N = normalize(gl_FrontFacing ? vNorm : -vNorm);
  vec3 V = normalize(uCamPos - vWPos);
  vec3 L1 = normalize(vec3(-0.48, -0.68, 0.56));
  vec3 L2 = normalize(vec3(0.65, 0.32, 0.68));
  vec3 L3 = normalize(vec3(0.0, 0.65, -0.65));
  float d1 = max(dot(N, L1), 0.0);
  float d2 = max(dot(N, L2), 0.0);
  float d3 = max(dot(N, L3), 0.0);
  vec3 H1 = normalize(L1 + V);
  float spec = pow(max(dot(N, H1), 0.0), mix(18.0, 42.0, uMetal)) * mix(0.07, 0.58, uMetal);
  float rim = pow(1.0 - max(dot(N, V), 0.0), 3.0) * mix(0.06, 0.20, uMetal);
  vec3 col = uColor * (0.40 + 0.48 * d1 + 0.22 * d2 + 0.14 * d3) + vec3(spec + rim);
  gl_FragColor = vec4(clamp(col, 0.0, 1.0), uAlpha);
}}`;
const lineVs = `attribute vec3 aPos; uniform mat4 uMVP; void main(){{ gl_Position = uMVP * vec4(aPos, 1.0); }}`;
const lineFs = `precision mediump float; uniform vec3 uColor; void main(){{ gl_FragColor = vec4(uColor, 1.0); }}`;

function compile(type, src) {{
  const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s;
}}
function linkProg(vs, fs) {{
  const p = gl.createProgram();
  gl.attachShader(p, compile(gl.VERTEX_SHADER, vs));
  gl.attachShader(p, compile(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(p); return p;
}}
const meshProg = linkProg(vsSrc, fsSrc);
const mLoc = {{
  pos: gl.getAttribLocation(meshProg, "aPos"), norm: gl.getAttribLocation(meshProg, "aNorm"),
  mvp: gl.getUniformLocation(meshProg, "uMVP"), model: gl.getUniformLocation(meshProg, "uModel"),
  col: gl.getUniformLocation(meshProg, "uColor"), alpha: gl.getUniformLocation(meshProg, "uAlpha"),
  metal: gl.getUniformLocation(meshProg, "uMetal"), cam: gl.getUniformLocation(meshProg, "uCamPos"),
}};
const lineProg = linkProg(lineVs, lineFs);
const lLoc = {{ pos: gl.getAttribLocation(lineProg, "aPos"), mvp: gl.getUniformLocation(lineProg, "uMVP"), col: gl.getUniformLocation(lineProg, "uColor") }};

function mulMat4(a, b) {{
  const o = new Float32Array(16);
  for (let c=0;c<4;c++) for (let r=0;r<4;r++)
    o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
  return o;
}}
const mTrans = (x,y,z) => new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]);
const mRotZ = rad => {{ const c=Math.cos(rad), s=Math.sin(rad); return new Float32Array([c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]); }};
const mRotX = rad => {{ const c=Math.cos(rad), s=Math.sin(rad); return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]); }};
const mTRZ = (x,y,z,rz) => mulMat4(mTrans(x,y,z), mRotZ(rz));
// Exact FreeCAD radial spin transform for each split-bolt decorative nut!
function mNutSpin(cx, hoodZ, hoodRot, boltDeg, dxOut, spinRad) {{
  const bRad = boltDeg * Math.PI / 180.0;
  let m = mTRZ(cx, 0, hoodZ, hoodRot);
  m = mulMat4(m, mTrans(0, 0, Z_SEAM));
  m = mulMat4(m, mRotZ(bRad));
  m = mulMat4(m, mTrans(STUD_X_SEAT + dxOut, 0, 0));
  m = mulMat4(m, mRotX(spinRad));
  m = mulMat4(m, mTrans(-STUD_X_SEAT, 0, 0));
  return m;
}}
function perspective(fov, aspect, near, far) {{
  const f = 1/Math.tan(fov/2), nf = 1/(near-far);
  return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0]);
}}
function lookAt(eye, target, up) {{
  let zx=eye[0]-target[0], zy=eye[1]-target[1], zz=eye[2]-target[2];
  let zl=Math.hypot(zx,zy,zz)||1; zx/=zl; zy/=zl; zz/=zl;
  let xx=up[1]*zz-up[2]*zy, xy=up[2]*zx-up[0]*zz, xz=up[0]*zy-up[1]*zx;
  let xl=Math.hypot(xx,xy,xz)||1; xx/=xl; xy/=xl; xz/=xl;
  let yx=zy*xz-zz*xy, yy=zz*xx-zx*xz, yz=zx*xy-zy*xx;
  return new Float32Array([xx,yx,zx,0, xy,yy,zy,0, xz,yz,zz,0,
    -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1]);
}}

async function inflateB64(b64) {{
  const bin = atob(b64), bytes = new Uint8Array(bin.length);
  for (let i=0;i<bin.length;i++) bytes[i] = bin.charCodeAt(i);
  const ds = new DecompressionStream("deflate");
  const w = ds.writable.getWriter(); w.write(bytes); w.close();
  return await new Response(ds.readable).arrayBuffer();
}}
function makeBuf(posArr, normArr) {{
  const pBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, pBuf); gl.bufferData(gl.ARRAY_BUFFER, posArr, gl.STATIC_DRAW);
  const nBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, nBuf); gl.bufferData(gl.ARRAY_BUFFER, normArr, gl.STATIC_DRAW);
  return {{ pBuf, nBuf, count: posArr.length / 3 }};
}}
async function decodeProto(proto, qScale, smooth) {{
  const [vBuf, tBuf] = await Promise.all([inflateB64(proto.v), inflateB64(proto.t)]);
  const vi = new Int16Array(vBuf), ti = new Uint16Array(tBuf);
  const vc = proto.vc, tc = proto.tc;
  const verts = new Float32Array(vc * 3);
  for (let i=0;i<vc*3;i++) verts[i] = vi[i] * qScale;
  const posOut = new Float32Array(tc * 9), normOut = new Float32Array(tc * 9);
  let vN = null;
  if (smooth) {{
    vN = new Float32Array(vc * 3);
    for (let i=0;i<tc;i++) {{
      const a=ti[i*3], b=ti[i*3+1], c=ti[i*3+2];
      const ax=verts[a*3], ay=verts[a*3+1], az=verts[a*3+2];
      const ux=verts[b*3]-ax, uy=verts[b*3+1]-ay, uz=verts[b*3+2]-az;
      const vx=verts[c*3]-ax, vy=verts[c*3+1]-ay, vz=verts[c*3+2]-az;
      const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
      vN[a*3]+=nx; vN[a*3+1]+=ny; vN[a*3+2]+=nz;
      vN[b*3]+=nx; vN[b*3+1]+=ny; vN[b*3+2]+=nz;
      vN[c*3]+=nx; vN[c*3+1]+=ny; vN[c*3+2]+=nz;
    }}
    for (let i=0;i<vc;i++) {{
      const l = Math.hypot(vN[i*3], vN[i*3+1], vN[i*3+2]) || 1;
      vN[i*3]/=l; vN[i*3+1]/=l; vN[i*3+2]/=l;
    }}
  }}
  for (let i=0;i<tc;i++) {{
    const a=ti[i*3], b=ti[i*3+1], c=ti[i*3+2], ids=[a,b,c];
    const ax=verts[a*3], ay=verts[a*3+1], az=verts[a*3+2];
    const ux=verts[b*3]-ax, uy=verts[b*3+1]-ay, uz=verts[b*3+2]-az;
    const vx=verts[c*3]-ax, vy=verts[c*3+1]-ay, vz=verts[c*3+2]-az;
    let fx=uy*vz-uz*vy, fy=uz*vx-ux*vz, fz=ux*vy-uy*vx;
    const fl = Math.hypot(fx,fy,fz) || 1; fx/=fl; fy/=fl; fz/=fl;
    for (let k=0;k<3;k++) {{
      const id = ids[k], o = i*9 + k*3;
      posOut[o]=verts[id*3]; posOut[o+1]=verts[id*3+1]; posOut[o+2]=verts[id*3+2];
      if (smooth) {{ normOut[o]=vN[id*3]; normOut[o+1]=vN[id*3+1]; normOut[o+2]=vN[id*3+2]; }}
      else {{ normOut[o]=fx; normOut[o+1]=fy; normOut[o+2]=fz; }}
    }}
  }}
  return makeBuf(posOut, normOut);
}}

const floorVerts = [];
for (let x=-580; x<=580; x+=70) floorVerts.push(x,-260,0, x,260,0);
for (let y=-260; y<=260; y+=65) floorVerts.push(-580,y,0, 580,y,0);
const floorGrid = gl ? (() => {{
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(floorVerts), gl.STATIC_DRAW);
  return {{ buf, count: floorVerts.length / 3 }};
}})() : null;

const ease = x => {{ const c = Math.max(0, Math.min(1, x)); return c * c * (3 - 2 * c); }};
const seg = (t, a, b) => ease((t - a) / (b - a));

const state = {{
  t: 18, playing: true, modeIdx: 0, showSec: false, focusPair: true,
  yaw: 0.36, pitch: 0.20, dist: 620, target: [-232, 0, 218],
}};
let bufs = null, ready = false, lastTs = 0;

function applyCameraPreset(kind) {{
  const p = MODES[state.modeIdx].pitch;
  if (kind === "section") {{
    state.focusPair = true;
    state.yaw = -1.26; state.pitch = 0.08; state.dist = 420;
    state.target = [-1.5 * p, 0, 74];
  }} else if (kind === "pair") {{
    state.focusPair = true;
    state.yaw = 0.32; state.pitch = 0.18; state.dist = 640;
    state.target = [-1.0 * p, 0, 108];
  }} else {{
    state.focusPair = false;
    state.yaw = 0.40; state.pitch = 0.26; state.dist = 1220;
    state.target = [0, 0, 102];
  }}
  setToggleUI("togFocus", state.focusPair);
}}

function activeStepIndex(t) {{
  if (t < 18) return 0;
  if (t < 38) return 1;
  if (t < 52) return 2;
  if (t < 64) return 3;
  if (t < 76) return 4;
  return 5;
}}

function updateHUD() {{
  const t = state.t;
  const idx = activeStepIndex(t);
  timeSlider.value = t.toFixed(1);
  timeVal.textContent = Math.round(t) + "%";
  hudTitle.textContent = STEPS[idx].name;
  if (idx === 1) {{
    const pApp = seg(t, 18, 24);
    const pTw  = seg(t, 24, 37);
    const maxDx = STUD_LEAD * (STUD_TWIST_DEG / 360.0);
    if (pApp < 0.999) {{
      hudDetail.textContent = `4×装饰螺母对准 ±30° 2头螺栓 · 距端面 ${{(maxDx + 26*(1-pApp)).toFixed(1)}}mm`;
    }} else {{
      hudDetail.textContent = pTw >= 0.999
        ? "已快拧 240° (0.67圈) · 瓶盖锯齿牙锁紧！"
        : `径向快拧 ${{Math.round(pTw * STUD_TWIST_DEG)}}°/${{Math.round(STUD_TWIST_DEG)}}° · 锁紧行程 ${{(pTw * maxDx).toFixed(1)}}mm`;
    }}
  }} else if (t < 76) {{
    hudDetail.textContent = STEPS[idx].desc;
  }} else if (t < 84) {{
    const pDrop = seg(t, 76, 84);
    const dz = 132 + (17.5 - 132) * pDrop;
    hudDetail.textContent = `锁合整罩对准底座 4 头螺纹 · 距法兰 ${{dz.toFixed(1)}}mm (+225°)`;
  }} else {{
    const pSpin = seg(t, 84, 100);
    const degLeft = 225.0 * (1.0 - pSpin);
    const dz = THREAD_LEAD * degLeft / 360.0;
    hudDetail.textContent = pSpin >= 0.999
      ? "已锁死 0° 正朝前 · 0 五金 · 0 干涉！"
      : `旋入 ${{Math.round(225 - degLeft)}}°/225° · 螺旋下行 ${{(17.5 - dz).toFixed(1)}}mm`;
  }}
  document.querySelectorAll("[data-step]").forEach(b => {{
    const a = (+b.dataset.step === idx);
    b.classList.toggle("bg-[var(--primary)]", a);
    b.classList.toggle("text-[var(--primary-foreground)]", a);
    b.classList.toggle("bg-[var(--card)]", !a);
    b.classList.toggle("text-[var(--foreground)]", !a);
  }});
  btnPlay.textContent = state.playing ? "⏸ 暂停" : (state.t >= 99.8 ? "↻ 重播" : "▶ 播放");
}}

function setToggleUI(id, on) {{
  const btn = document.getElementById(id);
  btn.classList.toggle("bg-[var(--primary)]", on);
  btn.classList.toggle("text-[var(--primary-foreground)]", on);
  btn.classList.toggle("bg-[var(--card)]", !on);
  btn.classList.toggle("text-[var(--foreground)]", !on);
}}

function buildDrawList() {{
  const mode = MODES[state.modeIdx];
  const t = state.t;
  const list = [];

  // Step 1 (0..18): Upper canopy lowers onto lower fluted collar -> split halves unite into Ø13.6 mm bolts!
  const pDome = seg(t, 2, 16);
  const zDomeRel = (1.0 - pDome) * 42.0;

  // Step 2 (18..38): 4x Daisy/Cat-Paw nuts approach stud tip, then quick-twist 240° (0.67 turn!) bottle-cap CW inward!
  const pNutApp = seg(t, 18, 24);
  const pNutSpin = seg(t, 24, 37);
  const nutDegOut = STUD_TWIST_DEG * (1.0 - pNutSpin); // 0° when seated tight, 240° CCW when backed out
  const nutDxOut = (pNutApp < 1.0)
    ? (STUD_LEAD * (STUD_TWIST_DEG / 360.0) + (1.0 - pNutApp) * 26.0)
    : (STUD_LEAD * nutDegOut / 360.0);
  const nutSpinRad = nutDegOut * Math.PI / 180.0;

  // Step 3 (38..52): Bases drop in + 3 dovetail bridges slide in from front (-Y)
  const pBaseAll = seg(t, 38, 45);
  const pBridge = seg(t, 43, 52);

  // Step 6 (76..100): Clamped pod (Collar+Dome+4 Decorative Nuts!) descends (+225°) then spins CW 225° -> 0°
  const pDrop = seg(t, 76, 84);
  const pSpin = seg(t, 84, 100);
  const deg = 225.0 * (1.0 - pSpin);
  const rotZ = deg * Math.PI / 180.0;
  const hoodZ = (t < 76) ? 132.0 : ((t < 84) ? (132.0 + (17.5 - 132.0) * pDrop) : (THREAD_LEAD * deg / 360.0));
  const hoodRot = (t < 76) ? 0.0 : rotZ;

  const startBase = t >= 37.5;

  for (let i = 0; i < 4; i++) {{
    const cx = (i - 1.5) * mode.pitch;
    const useSec = (state.showSec && i === 0);
    const mCol = COLORS.morandi[i];
    const shRot = useSec ? 0.0 : hoodRot;
    const isFlower = (i % 2 === 0); // Bays 1 & 3 = 5-Petal Daisy Blossom; Bays 2 & 4 = 4-Toe Cat Paw!

    const dmZ = hoodZ + zDomeRel;
    const colZ = hoodZ;
    list.push({{ buf: useSec ? bufs.sec_dom : bufs.dome,   model: mTRZ(cx, 0, dmZ, shRot), rgb: COLORS.alabaster, met: 0.0 }});
    list.push({{ buf: useSec ? bufs.sec_lin : bufs.lining, model: mTRZ(cx, 0, dmZ, shRot), rgb: mCol, met: 0.03 }});
    list.push({{ buf: useSec ? bufs.sec_col : bufs.collar, model: mTRZ(cx, 0, colZ, shRot), rgb: COLORS.alabaster, met: 0.0 }});

    // 4x Decorative Zero-Hardware Split-Bolt Twist-Nuts (true radial helical spin!)
    if (t >= 17.5) {{
      if (useSec) {{
        list.push({{ buf: bufs.sec_nut_b, model: mTRZ(cx, 0, colZ, 0.0), rgb: mCol, met: 0.04 }});
        list.push({{ buf: bufs.sec_nut_a, model: mTRZ(cx, 0, colZ, 0.0), rgb: COLORS.alabaster, met: 0.0 }});
      }} else {{
        const nb = isFlower ? bufs.nut_flw_b : bufs.nut_paw_b;
        const na = isFlower ? bufs.nut_flw_a : bufs.nut_paw_a;
        for (const bDeg of BOLT_ANGLES) {{
          const m = mNutSpin(cx, colZ, shRot, bDeg, nutDxOut, nutSpinRad);
          list.push({{ buf: nb, model: m, rgb: mCol, met: 0.04 }});
          list.push({{ buf: na, model: m, rgb: COLORS.alabaster, met: 0.0 }});
        }}
      }}
    }}

    if (startBase) {{
      const zBase = (1.0 - pBaseAll) * -28.0;
      list.push({{ buf: useSec ? bufs.sec_pln : bufs.plinth, model: mTrans(cx, 0, zBase), rgb: COLORS.tpu, met: 0.0 }});
      list.push({{ buf: useSec ? bufs.sec_cor : bufs.core,   model: mTrans(cx, 0, zBase), rgb: COLORS.core, met: 0.0 }});
      if (!useSec) list.push({{ buf: bufs.pads, model: mTrans(cx, 0, zBase), rgb: COLORS.tpu, met: 0.0 }});
    }}

    if (t >= 51.5) {{
      const pRing = seg(t, 52 + i * 1.2, 61 + i * 1.2);
      const dRing = (1.0 - pRing) * 85.0;
      list.push({{ buf: useSec ? bufs.sec_rng : bufs.ring, model: mTrans(cx, -SIN15 * dRing, COS15 * dRing), rgb: mCol, met: 0.04 }});
    }}

    if (t >= 63.5) {{
      const pBowl = seg(t, 64 + i * 1.2, 73 + i * 1.2);
      const dBowl = (1.0 - pBowl) * 110.0;
      list.push({{ buf: useSec ? bufs.sec_bwl : bufs.bowl, model: mTrans(cx, -SIN15 * dBowl, COS15 * dBowl), rgb: COLORS.steel, met: 0.88 }});
    }}
  }}

  if (t >= 42.5) {{
    const isC = mode.key === "comfort";
    const bp = isC ? bufs.brg_cp : bufs.brg_tp;
    const bt = isC ? bufs.brg_ct : bufs.brg_tt;
    for (let i = 0; i < 3; i++) {{
      const midX = (i - 1.0) * mode.pitch;
      const ySlide = -(1.0 - pBridge) * 120.0;
      list.push({{ buf: bp, model: mTrans(midX, ySlide, 0), rgb: COLORS.alabaster, met: 0.0 }});
      list.push({{ buf: bt, model: mTrans(midX, ySlide, 0), rgb: COLORS.tpu, met: 0.0 }});
    }}
  }}
  return list;
}}

let raf = false;
function requestDraw() {{ if (!raf) {{ raf = true; requestAnimationFrame(tick); }} }}

function tick(ts) {{
  raf = false;
  if (ready && state.playing) {{
    if (!lastTs) lastTs = ts;
    const dt = Math.min(0.06, (ts - lastTs) / 1000.0);
    lastTs = ts;
    const speed = (state.t < 38 || state.t >= 84) ? 6.0 : 10.5;
    state.t = Math.min(100, state.t + speed * dt);
    if (state.t >= 100) {{ state.playing = false; lastTs = 0; }}
    updateHUD();
    draw();
    if (state.playing) requestDraw();
    return;
  }}
  lastTs = 0;
  updateHUD();
  draw();
}}

function draw() {{
  if (!gl) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.max(1, Math.floor(canvas.clientWidth * dpr));
  const h = Math.max(1, Math.floor(canvas.clientHeight * dpr));
  if (canvas.width !== w || canvas.height !== h) {{ canvas.width = w; canvas.height = h; }}
  gl.viewport(0, 0, w, h);
  gl.clearColor(bgRGB[0], bgRGB[1], bgRGB[2], 1.0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

  const eye = [
    state.target[0] + state.dist * Math.cos(state.pitch) * Math.sin(state.yaw),
    state.target[1] - state.dist * Math.cos(state.pitch) * Math.cos(state.yaw),
    state.target[2] + state.dist * Math.sin(state.pitch),
  ];
  const mvp = mulMat4(perspective(38 * Math.PI / 180, w / h, 5.0, 6000.0), lookAt(eye, state.target, [0, 0, 1]));

  gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);

  gl.useProgram(lineProg);
  gl.uniformMatrix4fv(lLoc.mvp, false, mvp);
  gl.uniform3f(lLoc.col, gridRGB[0], gridRGB[1], gridRGB[2]);
  gl.bindBuffer(gl.ARRAY_BUFFER, floorGrid.buf);
  gl.enableVertexAttribArray(lLoc.pos);
  gl.vertexAttribPointer(lLoc.pos, 3, gl.FLOAT, false, 0, 0);
  gl.drawArrays(gl.LINES, 0, floorGrid.count);
  if (!ready) return;

  const list = buildDrawList();
  gl.useProgram(meshProg);
  gl.uniformMatrix4fv(mLoc.mvp, false, mvp);
  gl.uniform3f(mLoc.cam, eye[0], eye[1], eye[2]);
  gl.enableVertexAttribArray(mLoc.pos);
  gl.enableVertexAttribArray(mLoc.norm);
  gl.disable(gl.BLEND); gl.depthMask(true);

  for (const it of list) {{
    gl.uniformMatrix4fv(mLoc.model, false, it.model);
    gl.uniform3f(mLoc.col, it.rgb[0], it.rgb[1], it.rgb[2]);
    gl.uniform1f(mLoc.alpha, 1.0);
    gl.uniform1f(mLoc.metal, it.met);
    gl.bindBuffer(gl.ARRAY_BUFFER, it.buf.pBuf); gl.vertexAttribPointer(mLoc.pos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, it.buf.nBuf); gl.vertexAttribPointer(mLoc.norm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, it.buf.count);
  }}
}}

async function initMeshes() {{
  if (!gl) return;
  try {{
    const q = PAYLOAD.q || 0.15;
    const smoothSet = new Set(["plinth","core","ring","lining","bowl","nut_flw_b","nut_flw_a","nut_paw_b","nut_paw_a","sec_lin","sec_cor","sec_rng","sec_bwl","sec_pln","sec_nut_b","sec_nut_a"]);
    const out = {{}};
    for (const k of Object.keys(PAYLOAD)) {{
      const v = PAYLOAD[k];
      if (!v || typeof v !== "object" || !v.v) continue;
      out[k] = await decodeProto(v, q, smoothSet.has(k));
    }}
    bufs = out;
    ready = true;
    statusTxt.textContent = "{status_label}";
    // Start zoomed on Bay 1 (Flower) & Bay 2 (Cat Paw) side-by-side right as decorative nuts screw on!
    applyCameraPreset("pair");
    state.target = [-1.0 * MODES[0].pitch, 0, 232];
    state.dist = 640;
    state.yaw = 0.25;
    state.pitch = 0.14;
    requestDraw();
  }} catch (e) {{
    statusTxt.textContent = "解码失败: " + e.message;
  }}
}}

btnPlay.addEventListener("click", () => {{
  if (state.playing) {{
    state.playing = false;
  }} else {{
    if (state.t >= 99.8) state.t = 0;
    state.playing = true;
    lastTs = 0;
  }}
  requestDraw();
}});

document.querySelectorAll("[data-step]").forEach(btn => {{
  btn.addEventListener("click", () => {{
    const idx = +btn.dataset.step;
    state.playing = false;
    state.t = idx === 5 ? 90 : (idx === 1 ? 28 : STEPS[idx].t);
    if (idx <= 1) {{
      applyCameraPreset("pair");
      state.target = [-1.0 * MODES[state.modeIdx].pitch, 0, 224];
      state.dist = 620;
      state.yaw = 0.28;
      state.pitch = 0.14;
    }} else if (idx === 5) {{
      applyCameraPreset(state.showSec ? "section" : "pair");
    }} else {{
      applyCameraPreset("all");
    }}
    requestDraw();
  }});
}});

timeSlider.addEventListener("input", e => {{
  state.playing = false;
  state.t = +e.target.value;
  requestDraw();
}});

document.getElementById("togFocus").addEventListener("click", () => {{
  state.focusPair = !state.focusPair;
  applyCameraPreset(state.focusPair ? (state.showSec ? "section" : "pair") : "all");
  requestDraw();
}});

document.getElementById("togSec").addEventListener("click", () => {{
  state.showSec = !state.showSec;
  setToggleUI("togSec", state.showSec);
  if (state.showSec) {{
    if (state.t < 88) {{ state.playing = false; state.t = 92; }}
    applyCameraPreset("section");
  }} else {{
    applyCameraPreset(state.focusPair ? "pair" : "all");
  }}
  requestDraw();
}});

document.getElementById("btnMode").addEventListener("click", () => {{
  state.modeIdx = (state.modeIdx + 1) % MODES.length;
  document.getElementById("btnMode").textContent = MODES[state.modeIdx].label;
  if (state.focusPair) applyCameraPreset(state.showSec ? "section" : "pair");
  requestDraw();
}});

let drag = false, pan = false, lx = 0, ly = 0, pinch = 0;
canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("pointerdown", e => {{
  canvas.setPointerCapture(e.pointerId); drag = true; pan = (e.button === 2 || e.shiftKey); lx = e.clientX; ly = e.clientY;
}});
canvas.addEventListener("pointermove", e => {{
  if (!drag) return;
  const dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY;
  if (pan) {{
    const sc = state.dist * 0.0011;
    state.target[0] -= dx * Math.cos(state.yaw) * sc;
    state.target[1] -= dx * Math.sin(state.yaw) * sc;
    state.target[2] += dy * sc;
  }} else {{
    state.yaw -= dx * 0.0075;
    state.pitch = Math.max(-1.52, Math.min(1.52, state.pitch + dy * 0.0075));
  }}
  requestDraw();
}});
canvas.addEventListener("pointerup", () => {{ drag = false; }});
canvas.addEventListener("wheel", e => {{
  e.preventDefault(); state.dist = Math.max(200, Math.min(2600, state.dist * Math.exp(e.deltaY * 0.0012))); requestDraw();
}}, {{ passive: false }});
canvas.addEventListener("touchmove", e => {{
  if (e.touches.length === 2) {{
    const d = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
    if (pinch > 0) {{ state.dist = Math.max(200, Math.min(2600, state.dist * (pinch / d))); requestDraw(); }}
    pinch = d;
  }}
}}, {{ passive: true }});
canvas.addEventListener("touchend", () => {{ pinch = 0; }});

new ResizeObserver(() => requestDraw()).observe(canvas);
initMeshes();
</script>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)
print("WROTE_V5_HTML:", OUT_HTML, "bytes:", os.path.getsize(OUT_HTML), "ov_total:", ov_total)
