import * as THREE from "three"
import type { Stance } from "./poses"

// Turns heads and shuts eyes while the picture is drawn, so that a penguin stays one shape in one piece.

/** How far up the neck begins, where all above it turns as one, and about where it bends, in tiles. */
const NECK = { from: 0.165, to: 0.275, bends: 0.21 }
/**
 * The lids over the eyes, as in blender/models/penguin.py, enlarged: how high and how far ahead the middles of both eyes are,
 * how far they lie to the side, how wide, high and deep the lids are, and how far they are tipped forward.
 */
const LIDS = { up: 0.3551, ahead: 0.0832, side: 0.017, wide: 0.0271, high: 0.0336, deep: 0.0225, tip: 0.419 }
/** How far down the edge of a lid gets round the eye, in radians, which is behind the beak. */
const SHUT = -1.3

/** How the head of the one drawn right now is turned, as a quaternion without its last number, which is 1, and how far its
 * eyes are shut. */
const head = new THREE.Vector4()
/** The same turn, seen from the body: for hats and glasses. */
export const headMatrix = new THREE.Matrix4()
const rotation = new THREE.Quaternion()
const angles = new THREE.Euler(0, 0, 0, "YXZ")
const moved = new THREE.Vector3()
const SAME_SIZE = new THREE.Vector3(1, 1, 1)

/** Works out how somebody holds its head. */
export function headOf({ look, nod, cock, lids }: Stance) {
  const { x, y, z, w } = rotation.setFromEuler(angles.set(nod, look, -cock))
  head.set(x / w, y / w, z / w, lids)
  moved.set(0, -NECK.bends, 0).applyQuaternion(rotation).y += NECK.bends
  headMatrix.compose(moved, rotation, SAME_SIZE)
}

/** Gives the head worked out last to a copy of a shape. */
export const setHead = (heads: THREE.InstancedBufferAttribute, i: number) =>
  heads.setXYZW(i, head.x, head.y, head.z, head.w)

const DECLARED = `
attribute vec4 head;
attribute float lid;
vec3 turned(vec3 v, vec4 q) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
mat2 around(float angle) { return mat2(cos(angle), sin(angle), -sin(angle), cos(angle)); }
`
const NORMALS = `
vec4 bent = normalize(vec4(head.xyz * smoothstep(${NECK.from}, ${NECK.to}, position.y), 1.0));
mat2 shuts = around(-max(lid, 0.0) * head.w);
objectNormal.zy = shuts * objectNormal.zy;
objectNormal = turned(objectNormal, bent);
`
// A lid goes down around the eye, a little away from that, or its few flat sides would cut into it. The eye goes back meanwhile.
const POINTS = `
if (lid * head.w != 0.0) {
  vec2 eye = vec2(${LIDS.ahead}, ${LIDS.up}), size = vec2(${LIDS.deep}, ${LIDS.high});
  vec2 on = around(-${LIDS.tip}) * (transformed.zy - eye) / size;
  on = lid > 0.0 ? shuts * on * (1.0 + 0.14 * head.w) : on * (1.0 + lid * head.w);
  if (lid < 0.0) transformed.x *= 1.0 + 0.4 * lid * head.w;
  transformed.zy = eye + around(${LIDS.tip}) * (on * size);
}
transformed = turned(transformed - vec3(0, ${NECK.bends}, 0), bent) + vec3(0, ${NECK.bends}, 0);
`

const bending = new WeakMap<THREE.Material, THREE.Material>()

/** The same material for shapes with a head that turns. */
function withHead(material: THREE.Material): THREE.Material {
  const known = bending.get(material)
  if (known) return known
  const made = material.clone()
  made.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", `#include <common>${DECLARED}`)
      .replace("#include <beginnormal_vertex>", `#include <beginnormal_vertex>${NORMALS}`)
      .replace("#include <begin_vertex>", `#include <begin_vertex>${POINTS}`)
  }
  made.customProgramCacheKey = () => "head"
  bending.set(material, made)
  return made
}

/**
 * How far each point of the lids goes down around the eye when that is shut, in radians. It is less than 0 for the eyes
 * themselves, by how much smaller they get, and 0 for all other points.
 */
function lidsOf({ position, color }: THREE.BufferGeometry["attributes"], isFeathers: boolean) {
  const turns = new Float32Array(position!.count)
  const [sin, cos] = [Math.sin(LIDS.tip), Math.cos(LIDS.tip)]
  for (let i = 0; i < turns.length; i++) {
    const [ahead, up] = [position!.getZ(i) - LIDS.ahead, position!.getY(i) - LIDS.up]
    const x = (Math.abs(position!.getX(i)) - LIDS.side) / LIDS.wide
    const [y, z] = [(up * cos - ahead * sin) / LIDS.high, (up * sin + ahead * cos) / LIDS.deep]
    const far = Math.hypot(x, y, z)
    if (!isFeathers) {
      // White or black, and not the beak below.
      if (far < 1.05 && y < 0.8 && color && Math.abs(color.getX(i) - color.getZ(i)) < 0.1) turns[i] = -0.7
      continue
    }
    if (Math.abs(far - 1) > 0.03 || z <= 0) continue
    // From its edge, which is higher in the middle, up to the top.
    const edge = THREE.MathUtils.degToRad(14 + 34 * Math.sin(Math.atan2(z, x)))
    const share = Math.min(1, Math.max(0, (Math.asin(Math.min(1, y)) - edge) / (Math.PI / 2 - edge)))
    turns[i] = Math.atan2(y, z) - (SHUT + (Math.PI / 2 - SHUT) * share)
  }
  return new THREE.BufferAttribute(turns, 1)
}

/** Lets the heads of so many copies turn, and returns how each one is held. */
export function addHeads(mesh: THREE.InstancedMesh<THREE.BufferGeometry, THREE.Material>, most: number) {
  const { geometry, material } = mesh
  // Others draw the same shape, so what belongs to these copies goes on one that shares all the rest.
  const own = new THREE.BufferGeometry()
  own.setIndex(geometry.index)
  for (const [name, attribute] of Object.entries(geometry.attributes)) own.setAttribute(name, attribute)
  const heads = new THREE.InstancedBufferAttribute(new Float32Array(most * 4), 4)
  own.setAttribute("head", heads)
  if (geometry.attributes.position) own.setAttribute("lid", lidsOf(geometry.attributes, !material.vertexColors))
  mesh.geometry = own
  mesh.material = withHead(material)
  return heads
}
