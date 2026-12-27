import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

const rain = Array.from({length:85}, (_,i)=>({
  x:(i*137)%1080,
  y:(i*211)%1920,
  speed:14+(i%5)*3,
  length:24+(i%4)*8,
  opacity:0.18+(i%5)*0.07,
}));

export const BoyKitten: React.FC = () => {
  const frame=useCurrentFrame();
  const {fps}=useVideoConfig();
  const t=frame/fps;
  const bob=Math.sin(frame*0.12)*8;
  const hand=interpolate(frame,[0,35,75,115,149],[0,18,4,20,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const tail=Math.sin(frame*0.22)*18;
  const camera=interpolate(frame,[0,149],[1,1.055]);
  const glow=0.45+Math.sin(frame*0.08)*0.08;
  return <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{display:'block',background:'#162b46'}}>
    <defs>
      <linearGradient id="sky" x2="0" y2="1"><stop stopColor="#172d4c"/><stop offset="1" stopColor="#526f83"/></linearGradient>
      <linearGradient id="ground" x2="0" y2="1"><stop stopColor="#344f59"/><stop offset="1" stopColor="#172d37"/></linearGradient>
      <linearGradient id="coat" x2="1" y2="1"><stop stopColor="#f4b85f"/><stop offset="1" stopColor="#b96d37"/></linearGradient>
      <radialGradient id="lamp"><stop stopColor="#ffe8a1" stopOpacity={glow}/><stop offset="1" stopColor="#ffe8a1" stopOpacity="0"/></radialGradient>
      <filter id="shadow"><feGaussianBlur stdDeviation="22"/></filter>
    </defs>
    <rect width="1080" height="1920" fill="url(#sky)"/>
    <circle cx="850" cy="330" r="310" fill="url(#lamp)"/>
    <path d="M0 1170 Q210 1020 420 1160 T850 1120 T1200 1160 V1920 H0Z" fill="#263f51"/>
    <path d="M0 1450 Q230 1350 450 1450 T900 1400 T1200 1460 V1920 H0Z" fill="url(#ground)"/>
    {Array.from({length:14},(_,i)=><g key={i} opacity=".35"><path d={`M${i*95-30} 1450 l45 -170 l45 170`} fill="#183b37"/><path d={`M${i*95-30} 1360 l45 -150 l45 150`} fill="#245448"/></g>)}
    {rain.map((r,i)=>{const y=(r.y+frame*r.speed*2.2)%2050-70;return <line key={i} x1={r.x} y1={y} x2={r.x-22} y2={y+r.length} stroke="#b9e5f5" strokeWidth="4" opacity={r.opacity}/>})}
    <ellipse cx="525" cy="1660" rx="340" ry="70" fill="#0c1c28" opacity=".55" filter="url(#shadow)"/>
    {/* umbrella */}
    <g transform={`translate(530 ${600+bob*.35}) rotate(${Math.sin(frame*.07)*1.8})`}>
      <path d="M-340 80 Q-300 -230 0 -255 Q300 -230 340 80 Q250 5 170 80 Q80 5 0 80 Q-90 5 -170 80 Q-260 5 -340 80Z" fill="#d94e55" stroke="#f8b4a0" strokeWidth="10"/>
      <path d="M0 -245 V360 Q0 405 42 405" fill="none" stroke="#e6c7a0" strokeWidth="18" strokeLinecap="round"/>
      <path d="M-170 80 Q-120 -70 0 -245 M170 80 Q120 -70 0 -245" fill="none" stroke="#a93442" strokeWidth="7"/>
    </g>
    {/* child body */}
    <g transform={`translate(510 ${930+bob})`}>
      <path d="M-115 340 Q-160 560 -175 710 L-40 720 L0 500 L50 720 L190 710 Q150 510 120 340Z" fill="#273d59"/>
      <path d="M-150 160 Q-210 250 -135 470 Q0 550 145 465 Q205 245 130 150Z" fill="url(#coat)" stroke="#814d39" strokeWidth="12"/>
      <path d="M-110 180 Q0 260 110 180" fill="none" stroke="#ffe0a3" strokeWidth="12" opacity=".65"/>
      <circle cx="0" cy="35" r="125" fill="#c98762"/>
      <path d="M-120 10 Q-125 -135 10 -120 Q120 -130 125 5 Q70 -55 20 -45 Q-45 -20 -120 10Z" fill="#302b30"/>
      <path d="M-80 48 Q-50 25 -25 48 M35 48 Q60 25 85 48" stroke="#30232a" strokeWidth="10" fill="none" strokeLinecap="round"/>
      <path d="M-20 105 Q0 122 22 105" stroke="#8b4244" strokeWidth="8" fill="none" strokeLinecap="round"/>
      <path d={`M-125 215 Q-245 260 -265 ${340+hand} Q-260 ${385+hand} -215 ${370+hand} Q-170 300 -90 285`} fill="none" stroke="#c98762" strokeWidth="48" strokeLinecap="round"/>
      <path d="M115 220 Q225 275 230 410" fill="none" stroke="#c98762" strokeWidth="48" strokeLinecap="round"/>
      <path d="M-175 710 l-15 105 h100 l20 -100 M50 715 l15 100 h105 l-25 -110" fill="#26364c"/>
    </g>
    {/* kitten */}
    <g transform={`translate(735 ${1480+bob*.5})`}>
      <ellipse cx="0" cy="75" rx="150" ry="105" fill="#e8d6bd"/>
      <path d={`M95 60 Q${160+tail} 5 ${140+tail} -75 Q${130+tail} -125 ${180+tail} -120`} fill="none" stroke="#d9c4a7" strokeWidth="28" strokeLinecap="round"/>
      <circle cx="-25" cy="-45" r="105" fill="#f0dfc8"/>
      <path d="M-110 -105 L-125 -215 L-45 -145Z M40 -145 L115 -215 L105 -95Z" fill="#e9d4b9" stroke="#c9ae8f" strokeWidth="9"/>
      <path d="M-80 -50 Q-55 -70 -32 -50 M25 -50 Q50 -70 73 -50" stroke="#463c36" strokeWidth="12" fill="none" strokeLinecap="round"/>
      <path d="M-10 -12 l18 0 l-9 13Z" fill="#c77b79"/>
      <path d="M-5 5 Q-25 25 -45 10 M-5 5 Q15 25 35 10" stroke="#8d6860" strokeWidth="6" fill="none"/>
      <path d="M-115 -5 L-210 -20 M-115 18 L-210 30 M90 -5 L180 -25 M90 18 L180 35" stroke="#9b8875" strokeWidth="5" strokeLinecap="round"/>
      <path d="M-70 145 Q-30 165 10 145" stroke="#c9b49b" strokeWidth="10" fill="none"/>
    </g>
    {/* warm puddle reflections */}
    {Array.from({length:9},(_,i)=><ellipse key={i} cx={140+i*105} cy={1740+(i%3)*36} rx={30+(i%4)*12} ry="7" fill="#d9b57a" opacity=".22"/>)}
    <rect x="55" y="70" width="970" height="1780" rx="36" fill="none" stroke="#ffffff" strokeOpacity=".13" strokeWidth="4"/>
  </svg>;
};
