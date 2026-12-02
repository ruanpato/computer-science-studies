// Turns the descriptions of objects.js into three.js objects and animations.
import * as THREE from "three";

const radians = (turn) => turn.map((angle) => THREE.MathUtils.degToRad(angle));

function createGeometry({ shape, size, detail = [] }) {
  switch (shape) {
    case "box":
      return new THREE.BoxGeometry(...size);
    case "cylinder":
      return new THREE.CylinderGeometry(...size, detail[0] ?? 24);
    case "sphere":
      return new THREE.SphereGeometry(
        size[0],
        detail[0] ?? 24,
        detail[1] ?? 16,
      );
    default:
      throw new Error(`no shape is named ${shape}`);
  }
}

// One mesh for a part with a shape, and a group for a part with parts. `materialOf` gives the material of a colour.
export function createObject(part, materialOf) {
  const object = part.shape
    ? new THREE.Mesh(createGeometry(part), materialOf(part.color))
    : new THREE.Group();
  object.name = part.name ?? "";
  if (part.at) object.position.set(...part.at);
  if (part.turn) object.rotation.set(...radians(part.turn));
  if (part.stretch) object.scale.set(...part.stretch);
  object.castShadow = object.receiveShadow = true;
  for (const child of part.parts ?? []) {
    object.add(createObject(child, materialOf));
  }
  return object;
}

// One clip for each action. A track names the part that it moves, and the mixer finds it inside `model`.
export function createClips(actions, model) {
  return Object.entries(actions).map(([name, tracks]) => {
    const keyframes = tracks.map(({ part, seconds, turns, places }) => {
      const moved = model.getObjectByName(part);
      if (!moved) throw new Error(`${name}: no part is named ${part}`);
      if (turns) {
        const values = turns.flatMap((turn) =>
          new THREE.Quaternion()
            .setFromEuler(new THREE.Euler(...radians(turn)))
            .toArray(),
        );
        return new THREE.QuaternionKeyframeTrack(
          `${moved.uuid}.quaternion`,
          seconds,
          values,
        );
      }
      const values = places.flatMap((place) =>
        new THREE.Vector3(...place).add(moved.position).toArray(),
      );
      return new THREE.VectorKeyframeTrack(
        `${moved.uuid}.position`,
        seconds,
        values,
      );
    });
    return new THREE.AnimationClip(name, -1, keyframes);
  });
}
