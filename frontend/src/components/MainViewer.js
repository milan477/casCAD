import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { RotateCcw } from 'lucide-react';
import '../styles/MainViewer.css';

export default function MainViewer({ isLoading }) {
  const containerRef = useRef(null);
  const sceneRef = useRef(null);
  const cameraRef = useRef(null);
  const rendererRef = useRef(null);
  const modelRef = useRef(null);
  const isDraggingRef = useRef(false);
  const previousMousePositionRef = useRef({ x: 0, y: 0 });

  useEffect(() => {
    if (!containerRef.current) return;

    const container = containerRef.current;

    // Scene setup
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0d1117);
    scene.fog = new THREE.Fog(0x0d1117, 100, 500);
    sceneRef.current = scene;

    // Camera
    const camera = new THREE.PerspectiveCamera(
      75,
      container.clientWidth / container.clientHeight,
      0.1,
      1000
    );
    camera.position.z = 10;
    cameraRef.current = camera;

    // Renderer
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);
    rendererRef.current = renderer;

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight.position.set(5, 10, 7);
    directionalLight.castShadow = true;
    scene.add(directionalLight);

    const pointLight = new THREE.PointLight(0x58a6ff, 0.4);
    pointLight.position.set(-10, 10, 10);
    scene.add(pointLight);

    // Create default scene - grid background instead of cube
    const gridHelper = new THREE.GridHelper(20, 20, 0x30363d, 0x161b22);
    scene.add(gridHelper);

    // Add a subtle text to show where to load the model
    const canvas = document.createElement('canvas');
    canvas.width = 256;
    canvas.height = 128;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#8b949e';
    ctx.font = 'bold 24px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Ready to load your design', 128, 64);
    const texture = new THREE.CanvasTexture(canvas);
    const spriteMap = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture }));
    spriteMap.position.z = -5;
    spriteMap.scale.set(8, 4, 1);

    // Mouse controls
    const onMouseDown = (e) => {
      isDraggingRef.current = true;
      previousMousePositionRef.current = { x: e.clientX, y: e.clientY };
    };

    const onMouseMove = (e) => {
      if (isDraggingRef.current && modelRef.current) {
        const deltaX = e.clientX - previousMousePositionRef.current.x;
        const deltaY = e.clientY - previousMousePositionRef.current.y;

        modelRef.current.rotation.y += deltaX * 0.005;
        modelRef.current.rotation.x += deltaY * 0.005;

        previousMousePositionRef.current = { x: e.clientX, y: e.clientY };
      }
    };

    const onMouseUp = () => {
      isDraggingRef.current = false;
    };

    const onWheel = (e) => {
      e.preventDefault();
      camera.position.z += e.deltaY > 0 ? 0.5 : -0.5;
      camera.position.z = Math.max(2, Math.min(30, camera.position.z));
    };

    renderer.domElement.addEventListener('mousedown', onMouseDown);
    renderer.domElement.addEventListener('mousemove', onMouseMove);
    renderer.domElement.addEventListener('mouseup', onMouseUp);
    renderer.domElement.addEventListener('wheel', onWheel, { passive: false });

    // Handle window resize
    const handleResize = () => {
      if (containerRef.current) {
        const width = containerRef.current.clientWidth;
        const height = containerRef.current.clientHeight;
        camera.aspect = width / height;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height);
      }
    };
    window.addEventListener('resize', handleResize);

    // Animation loop
    let rotationX = 0;
    let rotationY = 0;

    const animate = () => {
      requestAnimationFrame(animate);

      // Auto-rotation when not dragging and no model loaded
      if (!isDraggingRef.current && !modelRef.current) {
        rotationX += 0.0005;
        rotationY += 0.001;
        gridHelper.rotation.x = rotationX;
        gridHelper.rotation.y = rotationY;
      }

      renderer.render(scene, camera);
    };

    animate();

    // Expose loadSTL method to parent
    window.loadSTLInViewer = (stlData, filename) => {
      loadSTLModel(stlData, filename, scene, camera, renderer);
    };

    // Cleanup
    return () => {
      window.removeEventListener('resize', handleResize);
      renderer.domElement.removeEventListener('mousedown', onMouseDown);
      renderer.domElement.removeEventListener('mousemove', onMouseMove);
      renderer.domElement.removeEventListener('mouseup', onMouseUp);
      renderer.domElement.removeEventListener('wheel', onWheel);
      container.removeChild(renderer.domElement);
    };
  }, []);

  const handleResetView = () => {
    if (cameraRef.current) {
      cameraRef.current.position.z = 10;
      if (modelRef.current) {
        modelRef.current.rotation.set(0, 0, 0);
      }
    }
  };

  return (
    <div className="main-viewer">
      <div className="viewer-container" ref={containerRef} />

      {isLoading && (
        <div className="loading-overlay">
          <div className="spinner"></div>
          <p>Generating your design...</p>
        </div>
      )}

      <button className="reset-btn" onClick={handleResetView} title="Reset view">
        <RotateCcw size={20} />
      </button>
    </div>
  );
}

// STL Loader function
function loadSTLModel(stlData, filename, scene, camera, renderer) {
  try {
    // Remove old model if exists
    const oldModel = scene.getObjectByName('stl-model');
    if (oldModel) {
      scene.remove(oldModel);
    }

    // Decode base64 data
    const binaryString = atob(stlData);
    const bytes = new Uint8Array(binaryString.length);
    for (let i = 0; i < binaryString.length; i++) {
      bytes[i] = binaryString.charCodeAt(i);
    }

    // Parse STL
    const geometry = parseSTL(bytes);
    geometry.computeVertexNormals();
    geometry.center();
    geometry.scale(0.1, 0.1, 0.1);

    // Create material
    const material = new THREE.MeshPhongMaterial({
      color: 0x58a6ff,
      emissive: 0x2d5aa6,
      shininess: 100,
      specular: 0x111111,
    });

    // Create mesh
    const mesh = new THREE.Mesh(geometry, material);
    mesh.name = 'stl-model';
    mesh.castShadow = true;
    mesh.receiveShadow = true;

    scene.add(mesh);

    // Adjust camera to fit model
    const bbox = new THREE.Box3().setFromObject(mesh);
    const center = bbox.getCenter(new THREE.Vector3());
    const size = bbox.getSize(new THREE.Vector3());
    const maxDim = Math.max(size.x, size.y, size.z);
    const fov = camera.fov * (Math.PI / 180);
    let cameraZ = Math.abs(maxDim / 2 / Math.tan(fov / 2));
    cameraZ *= 1.5;

    camera.position.z = cameraZ;
    camera.lookAt(center);
  } catch (error) {
    console.error('Error loading STL:', error);
  }
}

// Simple STL parser
function parseSTL(arrayBuffer) {
  const view = new DataView(arrayBuffer);
  const isASCII = isASCIISTL(arrayBuffer);

  if (isASCII) {
    return parseASCIISTL(new TextDecoder().decode(arrayBuffer));
  } else {
    return parseBinarySTL(view);
  }
}

function isASCIISTL(arrayBuffer) {
  const view = new Uint8Array(arrayBuffer);
  const header = new TextDecoder().decode(view.slice(0, 5));
  return header === 'solid';
}

function parseBinarySTL(view) {
  const triangles = view.getUint32(80, true);
  const geometry = new THREE.BufferGeometry();
  const vertices = [];
  const normals = [];

  let offset = 84;
  for (let i = 0; i < triangles; i++) {
    const nx = view.getFloat32(offset, true);
    offset += 4;
    const ny = view.getFloat32(offset, true);
    offset += 4;
    const nz = view.getFloat32(offset, true);
    offset += 4;

    for (let j = 0; j < 3; j++) {
      vertices.push(view.getFloat32(offset, true));
      offset += 4;
      vertices.push(view.getFloat32(offset, true));
      offset += 4;
      vertices.push(view.getFloat32(offset, true));
      offset += 4;

      normals.push(nx, ny, nz);
    }

    offset += 2;
  }

  geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(vertices), 3));
  geometry.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(normals), 3));

  return geometry;
}

function parseASCIISTL(str) {
  const geometry = new THREE.BufferGeometry();
  const vertices = [];
  const normals = [];

  const vertexPattern = /vertex\s+([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)\s+([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)\s+([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)/g;
  const normalPattern = /facet\s+normal\s+([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)\s+([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)\s+([-+]?[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)/g;

  let normalMatch;
  while ((normalMatch = normalPattern.exec(str)) !== null) {
    const nx = parseFloat(normalMatch[1]);
    const ny = parseFloat(normalMatch[3]);
    const nz = parseFloat(normalMatch[5]);

    let vertexMatch;
    let vertexCount = 0;
    const startIndex = normalMatch.index;
    const endIndex = str.indexOf('endfacet', startIndex);

    while ((vertexMatch = vertexPattern.exec(str.substring(startIndex, endIndex))) !== null) {
      vertices.push(parseFloat(vertexMatch[1]));
      vertices.push(parseFloat(vertexMatch[3]));
      vertices.push(parseFloat(vertexMatch[5]));

      normals.push(nx, ny, nz);
      vertexCount++;
      if (vertexCount === 3) break;
    }
  }

  geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(vertices), 3));
  geometry.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(normals), 3));

  return geometry;
}
