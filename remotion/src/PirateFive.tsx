import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame} from '@react-three/fiber';
import * as THREE from 'three';

const Wood = ({position, scale, color='#8a4b2a', rotation=[0,0,0]}: any) => (
  <mesh position={position} scale={scale} rotation={rotation} castShadow receiveShadow>
    <boxGeometry args={[1,1,1]} />
    <meshStandardMaterial color={color} roughness={0.82} />
  </mesh>
);

const Water = () => {
  const frame = useCurrentFrame();
  const geo = React.useMemo(() => {
    const g = new THREE.PlaneGeometry(80,80,90,90);
    const p = g.attributes.position;
    for(let i=0;i<p.count;i++){ const x=p.getX(i), y=p.getY(i); p.setZ(i, Math.sin(x*.22)*.16 + Math.cos(y*.18)*.12); }
    g.computeVertexNormals();
    return g;
  },[]);
  React.useEffect(()=>{ return ()=>geo.dispose(); },[geo]);
  const pos = geo.attributes.position;
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i), y=pos.getY(i);
    pos.setZ(i, Math.sin(x*.22+frame*.045)*.24 + Math.cos(y*.18+frame*.035)*.18 + Math.sin((x+y)*.11+frame*.025)*.10);
  }
  pos.needsUpdate=true; geo.computeVertexNormals();
  return <mesh geometry={geo} rotation={[-Math.PI/2,0,0]} position={[0,-.25,0]} receiveShadow>
    <meshStandardMaterial color="#245d78" roughness={.34} metalness={.08} flatShading />
  </mesh>;
};

const Ship = () => {
  const f=useCurrentFrame();
  const bob=Math.sin(f*.075)*.13;
  const roll=Math.sin(f*.045)*.035;
  return <group position={[0,bob,0]} rotation={[0,0,roll]}>
    {/* hand-built wooden hull */}
    <mesh position={[0,0,0]} castShadow receiveShadow>
      <sphereGeometry args={[1,12,8]} />
      <meshStandardMaterial color="#59301f" roughness={.88} flatShading />
    </mesh>
    <Wood position={[0,.18,0]} scale={[4.2,.32,1.45]} color="#9b5a32"/>
    {Array.from({length:13},(_,i)=><Wood key={i} position={[-1.9+i*.32,.39,0]} scale={[.27,.045,1.38]} color={i%2?'#bd7b43':'#a86739'}/>)}
    <Wood position={[0,.57,0]} scale={[3.9,.13,1.32]} color="#5c3828"/>
    {/* bow and stern rails */}
    {[-1.75,1.75].map((x)=><Wood key={x} position={[x,.78,0]} scale={[.18,.52,1.45]} color="#704027"/>)}
    {Array.from({length:9},(_,i)=><Wood key={i} position={[-1.45+i*.36,.75,-.64]} scale={[.07,.42,.07]} color="#c18a51"/>)}
    {Array.from({length:9},(_,i)=><Wood key={i} position={[-1.45+i*.36,.75,.64]} scale={[.07,.42,.07]} color="#c18a51"/>)}
    {/* mast and rigging */}
    <mesh position={[0,2.35,0]} castShadow><cylinderGeometry args={[.075,.11,4.3,10]}/><meshStandardMaterial color="#593a27" roughness={.8}/></mesh>
    <mesh position={[0,3.25,0]} castShadow><cylinderGeometry args={[.035,.035,2.65,8]}/><meshStandardMaterial color="#795033"/></mesh>
    {/* billowing sail as layered curved triangles */}
    <mesh position={[-.48,2.45,.02]} rotation={[0,0,-.05]} castShadow>
      <coneGeometry args={[1.08,2.55,3,1,false,0,Math.PI*2]}/>
      <meshStandardMaterial color="#e8d8b6" roughness={.95} side={THREE.DoubleSide} flatShading/>
    </mesh>
    <mesh position={[.58,2.7,-.02]} rotation={[0,0,.08]} scale={[.68,.78,.35]} castShadow>
      <coneGeometry args={[1,2.05,3]}/><meshStandardMaterial color="#a93d36" roughness={.95} side={THREE.DoubleSide} flatShading/>
    </mesh>
    {/* crow's nest */}
    <Wood position={[0,3.45,0]} scale={[.52,.13,.48]} color="#6a412b"/>
    {/* ropes */}
    {[-1,1].map((side)=><mesh key={side} position={[side*.68,2.05,side*.12]} rotation={[0,0,side*.32]}>
      <cylinderGeometry args={[.012,.012,3.1,5]}/><meshStandardMaterial color="#d1ad79"/>
    </mesh>)}
    {/* lantern */}
    <mesh position={[1.45,1.03,.52]}><boxGeometry args={[.18,.25,.18]}/><meshStandardMaterial color="#f6b94f" emissive="#ff9b2f" emissiveIntensity={1.2}/></mesh>
    {/* little 2D-card style captain */}
    <group position={[.78,.82,.22]}>
      <mesh position={[0,.42,0]}><capsuleGeometry args={[.16,.42,4,8]}/><meshStandardMaterial color="#24435c" roughness={1}/></mesh>
      <mesh position={[0,.82,.015]}><sphereGeometry args={[.17,12,10]}/><meshStandardMaterial color="#d99a70" roughness={.9} flatShading/></mesh>
      <mesh position={[0,.98,0]}><coneGeometry args={[.22,.18,5]}/><meshStandardMaterial color="#36251d"/></mesh>
      <mesh position={[.2,.52,0]} rotation={[0,0,-.8]}><capsuleGeometry args={[.045,.34,3,6]}/><meshStandardMaterial color="#d99a70"/></mesh>
    </group>
  </group>;
};

const Scene = () => {
  const frame=useCurrentFrame();
  const {fps}=useVideoConfig();
  const t=frame/fps;
  useFrame(({camera})=>{
    const k=frame/149;
    camera.position.set(7.3-1.8*k,4.6+Math.sin(t*.55)*.12,9.4-1.2*k);
    camera.lookAt(0,1.2,0);
  });
  return <>
    <color attach="background" args={['#9fc4d1']}/>
    <fog attach="fog" args={['#9fc4d1',13,38]}/>
    <ambientLight intensity={1.25}/>
    <directionalLight position={[-5,9,7]} intensity={2.1} castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048}/>
    <hemisphereLight args={['#d7efff','#624a39',.8]}/>
    <mesh position={[0,7,-19]}><sphereGeometry args={[7,24,16]}/><meshBasicMaterial color="#f6d7a0"/></mesh>
    <Water/>
    <Ship/>
    {/* distant islands */}
    {[-13,-8,9,14].map((x,i)=><mesh key={i} position={[x,.1,-11-(i%2)*3]} scale={[3+i%2,1.1,2.2]}><sphereGeometry args={[1,10,8]}/><meshStandardMaterial color={i%2?'#456c67':'#587b70'} flatShading/></mesh>)}
  </>;
};

export const PirateFive: React.FC = () => {
  const frame=useCurrentFrame();
  const zoom=1+frame/149*.025;
  return <AbsoluteFill style={{background:'#9fc4d1'}}>
    <ThreeCanvas width={1080} height={1920} shadows gl={{antialias:true,alpha:false,powerPreference:'high-performance'}} camera={{position:[7.3,4.6,9.4],fov:36,near:.1,far:100}}>
      <Scene/>
    </ThreeCanvas>
    <AbsoluteFill style={{pointerEvents:'none',background:'linear-gradient(180deg,rgba(13,37,54,.10),transparent 35%,rgba(7,25,37,.18))'}}/>
  </AbsoluteFill>;
};
