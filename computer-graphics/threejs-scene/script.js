import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GUI } from "three/addons/libs/lil-gui.module.min.js";
import Stats from "three/addons/libs/stats.module.js";

import { createClips, createObject } from "./build-objects.js";
import { ACTIONS, OBJECTS } from "./objects.js";
import { SAND_SIZE, sandPixels } from "./sand.js";

const SKY = 0x87ceeb;
const START = { camera: [7.3, 4, 10.5], target: [0.9, 1.1, 0] };
const WALK_SPEED = 4; // metres per second
const ROLL_SPEED = 3; // radians per second
const NO_ACTION = "Static Pose";

// Each key moves the target by so much along x (right), y (up) and z (towards the camera).
const KEYS = {
  KeyW: [0, 0, -1],
  KeyS: [0, 0, 1],
  KeyA: [-1, 0, 0],
  KeyD: [1, 0, 0],
  KeyE: [0, 1, 0],
  KeyQ: [0, -1, 0],
};

const settings = {
  action: NO_ACTION,
  barrelRoll: { x: false, y: false, z: false },
  sun: 2.6,
  sky: 1.6,
  hour: 10,
  wireframe: false,
  flatShading: false,
  shadows: true,
};
const pressed = new Set();
const materials = new Map();
const timer = new THREE.Timer();
timer.connect(document); // the time with the tab hidden does not count

let camera, scene, renderer, controls, stats, gui;
let sun, hemisphere, mixer, actions;

init();
createGUI();
renderer.setAnimationLoop(animate);

// What the scene is made of, to play with in the console of the browser; the tests use it too.
globalThis.busStop = {
  THREE,
  camera,
  controls,
  gui,
  renderer,
  scene,
  settings,
  stats,
};

function materialOf(color) {
  if (!materials.has(color)) {
    materials.set(color, new THREE.MeshLambertMaterial({ color }));
  }
  return materials.get(color);
}

function init() {
  camera = new THREE.PerspectiveCamera(
    45,
    window.innerWidth / window.innerHeight,
    0.1,
    200,
  );

  scene = new THREE.Scene();
  scene.background = new THREE.Color(SKY);
  // The ground ends 100 metres away, and the fog takes it to the colour of the sky before that.
  scene.fog = new THREE.Fog(SKY, 30, 95);

  hemisphere = new THREE.HemisphereLight(0xffffff, 0xb08d57);
  scene.add(hemisphere);
  sun = new THREE.DirectionalLight(0xfff4dd);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, {
    left: -9,
    right: 9,
    top: 9,
    bottom: -9,
    near: 1,
    far: 60,
  });
  sun.shadow.normalBias = 0.03;
  scene.add(sun);
  applyLights();

  scene.add(createGround());
  for (const description of OBJECTS) {
    scene.add(createObject(description, materialOf));
  }

  const cactus = scene.getObjectByName("cactus");
  mixer = new THREE.AnimationMixer(cactus);
  actions = new Map(
    createClips(ACTIONS, cactus).map((clip) => [
      clip.name,
      mixer.clipAction(clip),
    ]),
  );

  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  document.body.appendChild(renderer.domElement);

  controls = new OrbitControls(camera, renderer.domElement);
  // The camera does not go below its target, and the target stays above the ground.
  controls.maxPolarAngle = Math.PI * 0.5;
  controls.minDistance = 2;
  controls.maxDistance = 40;
  controls.enablePan = false;
  resetView();

  stats = new Stats();
  document.body.appendChild(stats.dom);

  window.addEventListener("resize", onWindowResize);
  window.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.target instanceof HTMLInputElement) return;
    pressed.add(event.code);
  });
  window.addEventListener("keyup", (event) => pressed.delete(event.code));
  window.addEventListener("blur", () => pressed.clear());
}

function createGround() {
  const texture = new THREE.DataTexture(sandPixels(), SAND_SIZE, SAND_SIZE);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(80, 80);
  texture.magFilter = THREE.LinearFilter;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.anisotropy = 16;
  texture.needsUpdate = true;
  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(200, 200),
    new THREE.MeshLambertMaterial({ map: texture }),
  );
  ground.name = "ground";
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  return ground;
}

// The sun goes from the east, at 6, over the scene, at 12, to the west, at 18.
function applyLights() {
  const angle = ((settings.hour - 6) / 12) * Math.PI;
  sun.position.set(20 * Math.cos(angle), 20 * Math.sin(angle), 9);
  sun.intensity = settings.sun;
  sun.castShadow = settings.shadows;
  hemisphere.intensity = settings.sky;
}

function applyMaterials() {
  for (const material of materials.values()) {
    material.wireframe = settings.wireframe;
    material.flatShading = settings.flatShading;
    material.needsUpdate = true;
  }
}

function applyAction() {
  mixer.stopAllAction();
  actions.get(settings.action)?.play();
}

function resetView() {
  camera.position.set(...START.camera);
  controls.target.set(...START.target);
  controls.update();
}

function createGUI() {
  gui = new GUI({ title: "Bus stop" });
  // Give the keyboard back to the scene after a change in the panel.
  gui.onFinishChange(() => document.activeElement?.blur());
  gui
    .add(settings, "action", [NO_ACTION, ...actions.keys()])
    .name("Cactus")
    .onChange(applyAction);

  const roll = gui.addFolder("Barrel roll");
  for (const axis of ["x", "y", "z"]) {
    roll.add(settings.barrelRoll, axis).name(`About ${axis}`);
  }

  const lights = gui.addFolder("Lights").onChange(applyLights).close();
  lights.add(settings, "hour", 6.5, 17.5, 0.5).name("Hour");
  lights.add(settings, "sun", 0, 5, 0.1).name("Sun");
  lights.add(settings, "sky", 0, 5, 0.1).name("Sky");
  lights.add(settings, "shadows").name("Shadows");

  const looks = gui.addFolder("Materials").onChange(applyMaterials).close();
  looks.add(settings, "wireframe").name("Wireframe");
  looks.add(settings, "flatShading").name("Flat shading");

  gui.add({ resetView }, "resetView").name("Back to the first view");
}

function onWindowResize() {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

// Moves the target and the camera together, in the direction in which the camera looks over the ground.
function walk(seconds) {
  const step = new THREE.Vector3();
  for (const code of pressed) {
    if (KEYS[code]) step.add(new THREE.Vector3(...KEYS[code]));
  }
  if (step.lengthSq() === 0) return;
  step.applyAxisAngle(THREE.Object3D.DEFAULT_UP, controls.getAzimuthalAngle());
  step.normalize().multiplyScalar(WALK_SPEED * seconds);
  const before = controls.target.clone();
  controls.target.add(step);
  controls.target.y = THREE.MathUtils.clamp(controls.target.y, 0.3, 12);
  controls.target.clampLength(0, 60);
  camera.position.add(controls.target).sub(before);
}

function animate(timestamp) {
  stats.begin();
  timer.update(timestamp);
  const seconds = timer.getDelta();

  const barrel = scene.getObjectByName("barrel");
  if (settings.barrelRoll.x) barrel.rotateX(ROLL_SPEED * seconds);
  if (settings.barrelRoll.y) barrel.rotateY(ROLL_SPEED * seconds);
  if (settings.barrelRoll.z) barrel.rotateZ(ROLL_SPEED * seconds);

  mixer.update(seconds);
  walk(seconds);
  controls.update(seconds);
  renderer.render(scene, camera);
  document.getElementById("loading")?.remove();
  stats.end();
}
