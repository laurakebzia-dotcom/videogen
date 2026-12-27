import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame} from '@react-three/fiber';
import * as THREE from 'three';

type ClipProps = {part: number};
const mat = (color: string, roughness=0.8) => <meshStandardMaterial color={color} roughness={roughness}/>;
const Box = ({p,s,c, r=[0,0,0]}: any) => <mesh position={p} scale={s} rotation={r} castShadow receiveShadow><boxGeometry args={[1,1,1]}/>{mat(c)}</mesh>;
const Ball = ({p,s,c}: any) => <mesh position={p} scale={s} castShadow receiveShadow><sphereGeometry args={[1,24,18]}/>{mat(c)}</mesh>;
const Limb = ({a,b,r=.075,color='#101116'}: any) => {
  const start=new THREE.Vector3(...a), end=new THREE.Vector3(...b), mid=start.clone().add(end).multiplyScalar(.5);
  const dir=end.clone().sub(start);
  return <mesh position={mid.toArray()} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),dir.clone().normalize())} castShadow>
    <cylinderGeometry args={[r,r,dir.length(),12]}/>{mat(color)}
  </mesh>;
};
const Stickman = ({x=0,z=0, tired=false, boss=false, pose=0}: any) => {
  const f=useCurrentFrame();
  const bob=Math.sin(f*.12)*.035;
  const skin='#f3f3f0', ink='#101116', suit='#20242c';
  const y=tired?-.05:0;
  return <group position={[x,bob+y,z]}>
    {boss && <mesh position={[0,1.1,0]}><capsuleGeometry args={[.27,.42,6,12]}/>{mat(suit)}</mesh>}
    {!boss && <mesh position={[0,1.12,0]}><capsuleGeometry args={[.105,.68,5,10]}/>{mat(ink)}</mesh>}
    <Ball p={[0,1.95,0]} s={[.48,.48,.43]} c={skin}/>
    {boss && <><Box p={[0,2.03,.38]} s={[.48,.10,.035]} c='#111318'/><Box p={[0,.99,.18]} s={[.12,.45,.06]} c='#a3262e'/></>}
    <Ball p={[-.14,2.02,.382]} s={[.045,.065,.025]} c={ink}/>
    <Ball p={[.14,2.02,.382]} s={[.045,.065,.025]} c={ink}/>
    {tired && <Limb a={[-.08,2.24,.39]} b={[-.28,2.15,.39]} r={.025}/>}
    <Limb a={[-.09,1.55,0]} b={[-.35,.75,0]} r={.065}/>
    <Limb a={[.09,1.55,0]} b={[.36,.78,0]} r={.065}/>
    <Limb a={[-.35,.75,0]} b={[-.40,.08,.08]} r={.07}/>
    <Limb a={[.36,.78,0]} b={[.42,.08,.08]} r={.07}/>
    <Limb a={[-.10,1.45,0]} b={[-.48,1.12,.12]} r={.055}/>
    <Limb a={[-.48,1.12,.12]} b={[-.66,1.35,.12]} r={.05}/>
    <Limb a={[.10,1.45,0]} b={[.48,1.12,.12]} r={.055}/>
    <Limb a={[.48,1.12,.12]} b={[.65,1.28,.12]} r={.05}/>
    <Box p={[-.38,.04,.12]} s={[.48,.10,.28]} c={ink}/>
    <Box p={[.43,.04,.12]} s={[.48,.10,.28]} c={ink}/>
  </group>;
};
const Desk = ({x=0,z=0}:any)=><group position={[x,0,z]}>
  <Box p={[0,.88,0]} s={[2.5,.12,1.1]} c='#70462e'/>
  {[-1,1].map(v=><Box key={v} p={[v*.95,.42,0]} s={[.12,.85,.12]} c='#45352b'/>)}
  <Box p={[0,1.05,-.2]} s={[.78,.48,.08]} c='#202a36'/>
  <Box p={[0,.82,-.15]} s={[.72,.025,.42]} c='#252a30'/>
  <Box p={[-.78,.98,.15]} s={[.35,.05,.28]} c='#e5e0d5'/>
</group>;
const Office = ({night=false,luxury=false}:any)=><group>
  <Box p={[0,3,-3]} s={[12,7,.25]} c={night?'#17283d':'#9db6c6'}/>
  {[-4,-2,0,2,4].map((x,i)=><Box key={x} p={[x,3.1,-2.82]} s={[.08,6.2,.04]} c='#344b60'/>)}
  <Box p={[0,-.18,0]} s={[12,.25,10]} c={luxury?'#8a765e':'#555d68'}/>
  {luxury && <><Box p={[2,2.1,-1.5]} s={[2.3,1.2,.25]} c='#b18a39'/><Ball p={[2,2.9,-1.3]} s={[.25,.25,.25]} c='#f4c65c'/></>}
</group>;
const Money = ({x,z,amount=5}:any)=><group position={[x,.15,z]}>{Array.from({length:amount},(_,i)=><mesh key={i} position={[i*.13, i*.07,0]} castShadow><cylinderGeometry args={[.22,.22,.08,24]}/>{mat('#d9a52e',.35)}</mesh>)}</group>;

const StoryScene = ({part}:ClipProps) => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig(); const t=frame/fps;
  useFrame(({camera})=>{
    const sway=Math.sin(frame*.018)*.08;
    camera.position.set(sway,3.0,10.8);
    camera.lookAt(0,1.25,-.5);
  });
  const work=part===0 || part===1 || part===2;
  return <>
    <color attach="background" args={[part===3?'#111c2c':part===1?'#202333':'#253747']}/>
    <fog attach="fog" args={[part===3?'#172538':'#506273',10,24]}/>
    <ambientLight intensity={part === 3 ? 0.55 : 1.0}/>
    <directionalLight position={[-4,8,6]} intensity={part===3?1.0:1.8} castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048}/>
    <pointLight position={[0,4,2]} intensity={part===3?1.2:.6} color={part===3?'#5a8dcc':'#ffe1b0'}/>
    <Office night={part===0 || part===3} luxury={part===1}/>
    {part===0 && <>
      <Desk x={0} z={0}/>
      <Stickman x={-.6} z={.25} tired pose={1}/>
      <Box p={[-2,.35,.25]} s={[.65,.7,.55]} c='#dedbd2'/>
      <Box p={[1.7,.45,-.5]} s={[.6,.9,.5]} c='#dedbd2'/>
      <Ball p={[2.7,2.4,-1.8]} s={[.55,.55,.08]} c='#f4d58a'/>
      <Box p={[0,4,-2.65]} s={[.08,.08,.08]} c='#fff0c0'/>
    </>}
    {part===1 && <>
      <Desk x={-1.3} z={.3}/>
      <Stickman x={-1.8} z={.4} tired/>
      <Stickman x={1.65} z={-.35} boss/>
      <Money x={2.7} z={-.2} amount={9}/>
      <Box p={[2.6,1.5,-1.4]} s={[1.2,.9,.12]} c='#c6a15a'/>
      <Ball p={[2.7,2.15,-1.3]} s={[.35,.35,.35]} c='#d8b36a'/>
    </>}
    {part===2 && <>
      <Desk x={0} z={.2}/>
      <Stickman x={-.55} z={.4} tired/>
      <Stickman x={2.0} z={-.55} boss/>
      <Money x={2.5} z={-.1} amount={12}/>
      <Box p={[-2,.55,.3]} s={[.6,1.1,.55]} c='#e2ddd2'/>
      <Box p={[-2.2,1.2,.25]} s={[.6,.08,.55]} c='#f3eee4'/>
      <Box p={[2.6,2.2,-1.5]} s={[1.5,1.2,.12]} c='#c39c51'/>
    </>}
    {part===3 && <>
      <Box p={[0,1.7,-2.6]} s={[5.5,4.2,.18]} c='#273b52'/>
      <Box p={[0,1.7,-2.45]} s={[3.8,3.1,.08]} c='#f0b95a'/>
      <Stickman x={-.65} z={.5} tired/>
      <Stickman x={1.8} z={-1.0} boss/>
      <Money x={2.6} z={-.6} amount={10}/>
      <Box p={[-.6,.1,.7]} s={[2.1,.12,.7]} c='#6b7480'/>
      {Array.from({length:24},(_,i)=><mesh key={i} position={[-4+(i%8)*1.1,3.8-Math.floor(i/8)*1.7,-1.8]} rotation={[0,0,-.18]}><boxGeometry args={[.025,.8,.025]}/>{mat('#8bb4db',.4)}</mesh>)}
    </>}
  </>;
};
export const EmployeeClip: React.FC<ClipProps> = ({part}) => {
  const frame=useCurrentFrame();
  const fade=interpolate(frame,[0,18,582,599],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.ease)});
  return <AbsoluteFill style={{background:'#172638'}}>
    <ThreeCanvas width={1080} height={1920} shadows gl={{antialias:true,alpha:false,powerPreference:'high-performance'}} camera={{position:[0,3,10.8],fov:34,near:.1,far:100}}>
      <StoryScene part={part}/>
    </ThreeCanvas>
    <AbsoluteFill style={{background:'linear-gradient(180deg,rgba(4,10,18,.08),transparent 30%,rgba(4,10,18,.24))',opacity:fade,pointerEvents:'none'}}/>
  </AbsoluteFill>;
};

// Rendered as four silent 10-second segments at 60 fps.
