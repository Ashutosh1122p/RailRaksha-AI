import { useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";

function Coach({ x, color }) {
  return (
    <group position={[x, 0.95, 0]}>
      <mesh><boxGeometry args={[3.4, 1.3, 1.5]} /><meshStandardMaterial color={color} /></mesh>
      <mesh position={[0, 0.05, 0]}><boxGeometry args={[3.42, 0.16, 1.52]} /><meshStandardMaterial color="#f28c28" /></mesh>
      {[-1.1, 0, 1.1].map((wx) => (
        <mesh key={wx} position={[wx, 0.4, 0.76]}><boxGeometry args={[0.6, 0.4, 0.04]} /><meshStandardMaterial color="#cfe8ff" /></mesh>
      ))}
      {[-1.1, 1.1].flatMap((wx) => [-0.8, 0.8].map((wz) => (
        <mesh key={wx + "_" + wz} position={[wx, -0.7, wz]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.3, 0.3, 0.1, 20]} /><meshStandardMaterial color="#222" />
        </mesh>
      )))}
    </group>
  );
}

function Scene() {
  const track = useRef();
  const train = useRef();
  useFrame((s, dt) => {
    track.current.position.x = (track.current.position.x - dt * 6) % 1;
    train.current.position.y = Math.sin(s.clock.elapsedTime * 12) * 0.012;
  });
  return (
    <>
      <ambientLight intensity={0.8} />
      <directionalLight position={[5, 8, 5]} intensity={1.4} />
      <group ref={track}>
        {Array.from({ length: 40 }).map((_, i) => (
          <mesh key={i} position={[i - 20, -0.05, 0]}><boxGeometry args={[0.25, 0.1, 2.2]} /><meshStandardMaterial color="#5b4636" /></mesh>
        ))}
      </group>
      {[-0.8, 0.8].map((z) => (
        <mesh key={z} position={[0, 0.08, z]}><boxGeometry args={[40, 0.1, 0.1]} /><meshStandardMaterial color="#b8c2cc" metalness={0.8} roughness={0.3} /></mesh>
      ))}
      <group ref={train}>
        <Coach x={-3.6} color="#0b2a6f" />
        <Coach x={0} color="#16408f" />
        <Coach x={3.6} color="#0b2a6f" />
        <mesh position={[5.7, 0.95, 0]}><boxGeometry args={[0.8, 1.2, 1.4]} /><meshStandardMaterial color="#f28c28" /></mesh>
      </group>
    </>
  );
}

export default function Train3D() {
  return (
    <Canvas camera={{ position: [6, 3, 8], fov: 40 }}>
      <fog attach="fog" args={["#0b2a6f", 12, 30]} />
      <Scene />
      <OrbitControls enablePan={false} enableZoom={false} maxPolarAngle={Math.PI / 2.1} />
    </Canvas>
  );
}