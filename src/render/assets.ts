import * as THREE from "three"
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { OBJECT_TYPES, type ObjectType } from "../sim/catalog"
import { type Activity, type GameName, GAMES, type RoomName } from "../sim/rooms"
import type { Point, RoomPlan } from "../sim/visitors"

export type LimbName = "penguin" | "leftFlipper" | "rightFlipper" | "leftFoot" | "rightFoot"

/** The share of the penguin that moves around one joint and has one material. "penguin" is the body. */
export interface Limb {
  name: LimbName
  joint: THREE.Vector3
  geometry: THREE.BufferGeometry
  material: THREE.Material
}

/** A whole shape, with the materials for each of its parts. */
export interface Model {
  geometry: THREE.BufferGeometry
  materials: THREE.Material[]
  /** Where the model has a screen that shows the time, if it has one. The screen faces along this place's Z. */
  clock?: THREE.Matrix4
}

// Bundled like code, so addresses change with the content and browsers never mix old and new files.
const FILES = import.meta.glob<string>("../models/**/*.glb", { query: "?url", import: "default", eager: true })

/** The material names written by blender/lib.py, shared by every model. */
const MATERIALS: Record<string, THREE.Material> = {
  body: new THREE.MeshLambertMaterial({ vertexColors: true, shadowSide: THREE.DoubleSide }),
  /** Windows and lamps: always bright, whatever the sun does. */
  glow: new THREE.MeshBasicMaterial({ vertexColors: true }),
  /** Panes one can see through, from both sides. */
  glass: new THREE.MeshLambertMaterial({
    vertexColors: true,
    transparent: true,
    opacity: 0.4,
    depthWrite: false,
    side: THREE.DoubleSide,
  }),
  /** Feathers: each penguin brings its own color. */
  tint: new THREE.MeshLambertMaterial(),
}

const loader = new GLTFLoader()

async function loadScene(name: string): Promise<THREE.Group> {
  const { scene } = await loader.loadAsync(FILES[`../models/${name}.glb`]!)
  return scene
}

/** Every shape inside a node, with the material that belongs to it. */
function partsOf(node: THREE.Object3D): { geometry: THREE.BufferGeometry; material: THREE.Material }[] {
  const parts: ReturnType<typeof partsOf> = []
  node.traverse((each) => {
    if (!(each instanceof THREE.Mesh)) return
    const { geometry, material } = each as THREE.Mesh<THREE.BufferGeometry, THREE.Material>
    parts.push({ geometry, material: MATERIALS[material.name]! })
  })
  return parts
}

function toModel(scene: THREE.Group): Model {
  const parts = partsOf(scene)
  const shapes = parts.map(({ geometry }) => geometry)
  const model: Model = { geometry: mergeGeometries(shapes, true), materials: parts.map(({ material }) => material) }
  const clock = scene.children.find(({ name }) => /^clock-\d+$/.test(name))
  if (clock) {
    clock.updateMatrix()
    model.clock = clock.matrix
  }
  return model
}

export const loadModel = async (name: string) => toModel(await loadScene(name))

/** The penguin, in separate limbs so that poses can move them. */
export async function loadPenguin(): Promise<Limb[]> {
  const { children } = await loadScene("penguin")
  return children.flatMap((node) =>
    partsOf(node).map(({ geometry, material }) => ({
      name: node.name as LimbName,
      joint: node.position,
      geometry,
      material,
    })),
  )
}

export interface Room {
  model: Model
  /** The places the model marks for penguins. */
  plan: RoomPlan
  /** Where the ways to other rooms are, for the player. */
  doors: Point[]
  /** What the player can tap to play a game, such as a table or an arcade machine. */
  games: (Point & { game: GameName })[]
}

export async function loadRoom(room: RoomName): Promise<Room> {
  const scene = await loadScene(`rooms/${room}`)
  const doors: Point[] = []
  const games: Room["games"] = []
  const plan: RoomPlan = { spots: [], starts: [], aisle: [] }
  const forward = new THREE.Vector3()
  for (const { name, position, quaternion, scale } of scene.children) {
    const [, kind] = name.match(/^([a-zA-Z]+)-\d+$/) ?? []
    if (!kind) continue
    const { x, y, z } = position
    if (kind === "door") doors.push({ x, y, z })
    else if (kind in GAMES) games.push({ x, y, z, game: kind as GameName })
    else if (kind === "aisle") plan.aisle.push({ x, y, z })
    else if (kind === "start") plan.starts.push({ x, y, z })
    else {
      forward.set(0, 0, 1).applyQuaternion(quaternion)
      plan.spots.push({
        x,
        y,
        z,
        heading: Math.atan2(forward.x, forward.z),
        scale: scale.x,
        activity: kind as Activity,
      })
    }
  }
  return { model: toModel(scene), plan, doors, games }
}

/** Everything that can be placed on the island. Rejects if any file can't be fetched. */
export async function loadObjectModels(): Promise<Record<ObjectType, Model>> {
  const models = await Promise.all(OBJECT_TYPES.map(loadModel))
  return Object.fromEntries(OBJECT_TYPES.map((type, i) => [type, models[i]])) as Record<ObjectType, Model>
}
