// Entrada do pacote three.js usado pelo protótipo 3D (só as classes usadas, para o arquivo ficar leve).
// Gerar: npx esbuild src/three_entry.js --bundle --minify --format=iife --outfile=build/three.iife.js  (three@0.187)
import { WebGLRenderer, Scene, PerspectiveCamera, Color, Vector3, Vector2, Matrix4, Object3D, Group, Mesh, InstancedMesh, Points,
  BufferGeometry, BufferAttribute, PlaneGeometry, SphereGeometry, CircleGeometry, CylinderGeometry, MeshStandardMaterial, ShaderMaterial,
  HemisphereLight, DirectionalLight, Raycaster, Plane, Quaternion, Euler, SRGBColorSpace, LinearSRGBColorSpace, ACESFilmicToneMapping, BackSide, DoubleSide, AdditiveBlending } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
window.THREE = { WebGLRenderer, Scene, PerspectiveCamera, Color, Vector3, Vector2, Matrix4, Object3D, Group, Mesh, InstancedMesh, Points,
  BufferGeometry, BufferAttribute, PlaneGeometry, SphereGeometry, CircleGeometry, CylinderGeometry, MeshStandardMaterial, ShaderMaterial,
  HemisphereLight, DirectionalLight, Raycaster, Plane, Quaternion, Euler, SRGBColorSpace, LinearSRGBColorSpace, ACESFilmicToneMapping, BackSide, DoubleSide, AdditiveBlending };
window.GLTFLoader = GLTFLoader;
