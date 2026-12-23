import * as THREE from "three"
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { CHRISTMAS } from "../christmas"
import { type Activity, type GameName, GAMES, type RoomName } from "../sim/rooms"
import { type PetStop, PLAY_FLOOR, RACING } from "../sim/pets"
import type { Point3 } from "../sim/plan"
import type { RoomPlan, Lane } from "../sim/visitors"

/** The parts of the penguin that move. Santa's suit is in parts too, which move with the body and the flippers. */
const LIMB_NAMES = [
  "penguin",
  "leftFlipper",
  "rightFlipper",
  "leftFoot",
  "rightFoot",
  "santa",
  "santaLeftFlipper",
  "santaRightFlipper",
] as const
export type LimbName = (typeof LIMB_NAMES)[number]
const isLimbName = (name: string): name is LimbName => (LIMB_NAMES as readonly string[]).includes(name)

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

/** Seconds to wait before each further try at a file, since a server or a phone's connection can fail for a moment. */
const TRY_AGAIN_AFTER = [0.5, 2]

/** Calls `fetchIt` until it works, and rejects with the last problem if it still doesn't after the last try. */
export async function persistently<T>(fetchIt: () => Promise<T>): Promise<T> {
  for (const seconds of TRY_AGAIN_AFTER)
    try {
      return await fetchIt()
    } catch {
      await new Promise((resolve) => setTimeout(resolve, seconds * 1000))
    }
  return fetchIt()
}

const download = (file: string) => persistently(() => loader.loadAsync(FILES[file]!))

/** A model, with its Christmas decoration added at Christmas. The decoration is a model of its own, in models/holiday. */
async function loadScene(name: string): Promise<THREE.Group> {
  const decoration = `../models/holiday/${name}.glb`
  const [{ scene }, extra] = await Promise.all([
    download(`../models/${name}.glb`),
    CHRISTMAS && decoration in FILES ? download(decoration) : undefined,
  ])
  if (extra) scene.add(...extra.scene.children.slice())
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

/**
 * Parts with the same material merged into one shape, so that each material is drawn once however many parts, such as
 * a Christmas decoration's, a model is made of.
 */
function byMaterial(parts: ReturnType<typeof partsOf>): ReturnType<typeof partsOf> {
  const shapes = new Map<THREE.Material, THREE.BufferGeometry[]>()
  for (const { geometry, material } of parts) {
    if (!shapes.has(material)) shapes.set(material, [])
    shapes.get(material)!.push(geometry)
  }
  return [...shapes].map(([material, list]) => ({
    material,
    geometry: list.length > 1 ? mergeGeometries(list) : list[0]!,
  }))
}

function toModel(scene: THREE.Group): Model {
  const parts = byMaterial(partsOf(scene))
  const shapes = parts.map(({ geometry }) => geometry)
  const model: Model = { geometry: mergeGeometries(shapes, true), materials: parts.map(({ material }) => material) }
  const clock = scene.children.find(({ name }) => /^clock-\d+$/.test(name))
  if (clock) {
    clock.updateMatrix()
    model.clock = clock.matrix
  }
  return model
}

const loadModel = async (name: string) => toModel(await loadScene(name))

/** The penguin, or the simple one for far away, in separate limbs so that poses can move them. */
export async function loadPenguin(model: "penguin" | "penguinFar" = "penguin"): Promise<Limb[]> {
  const limbs = new Map<LimbName, { joint: THREE.Vector3; parts: ReturnType<typeof partsOf> }>()
  for (const node of (await loadScene(model)).children) {
    // What a Christmas decoration adds to the penguin itself, such as its hat, is part of its body.
    const limb = isLimbName(node.name) ? node.name : "penguin"
    if (!limbs.has(limb)) limbs.set(limb, { joint: node.position, parts: [] })
    limbs.get(limb)!.parts.push(...partsOf(node))
  }
  return [...limbs].flatMap(([name, { joint, parts }]) =>
    byMaterial(parts).map(({ geometry, material }) => ({ name, joint, geometry, material })),
  )
}

export interface Room {
  model: Model
  /** The places the model marks for penguins and pets. */
  plan: RoomPlan
  /** Where the ways to other rooms are, for the player. */
  doors: Partial<Record<RoomName, Point3>>
  /** The doorway that penguins come in by. */
  entrance: Point3
  /** What the player can tap to play a game, such as a table or an arcade machine. */
  games: (Point3 & { game: GameName })[]
}

/** How high the middle of a doorway is. */
const DOORWAY_MIDDLE = 0.8

/** The aisle starts out of sight outside, and its second and third points are on either side of the doorway. */
export function entranceOf({ aisle }: Pick<RoomPlan, "aisle">): Point3 {
  const [, outside, inside] = aisle as [Point3, Point3, Point3]
  return { x: (outside.x + inside.x) / 2, y: inside.y + DOORWAY_MIDDLE, z: (outside.z + inside.z) / 2 }
}

export async function loadRoom(room: RoomName): Promise<Room> {
  const scene = await loadScene(`rooms/${room}`)
  const doors: Room["doors"] = {}
  const games: Room["games"] = []
  const plan: RoomPlan = { spots: [], aisle: [], tables: [], pets: [], petCare: [] }
  const stairs: Record<string, Point3[]> = {}
  const lanes: Record<string, Point3[]> = {}
  /** The round that some pets race along, such as through the tube in the Pet Shop. */
  const round: PetStop[] = []
  const forward = new THREE.Vector3()
  for (const { name, position, quaternion, scale } of scene.children) {
    const [, kind, to] = name.match(/^([a-zA-Z]+)(?:_([a-zA-Z]+))?-\d+$/) ?? []
    if (!kind) continue
    const { x, y, z } = position
    if (kind === "door") doors[to as RoomName] = { x, y, z }
    else if (kind in GAMES) games.push({ x, y, z, game: kind as GameName })
    else if (kind === "aisle") plan.aisle.push({ x, y, z })
    else if (kind === "table") plan.tables!.push({ x, y, z, radius: scale.x })
    else if (kind === "stairs") (stairs[to!] ??= []).push({ x, y, z })
    else if (kind === "lane") (lanes[to!] ??= []).push({ x, y, z })
    else {
      forward.set(0, 0, 1).applyQuaternion(quaternion)
      const place = { x, y, z, heading: Math.atan2(forward.x, forward.z) }
      if (kind === "petHome") plan.pets.push(place)
      else if (kind === "lift") plan.lift = place
      else if (kind === "petFloor") plan.pets.push({ ...place, roams: PLAY_FLOOR, isForSale: true })
      else if (kind === "petForSale") plan.pets.push({ ...place, isForSale: true })
      else if (kind === "petCare") plan.petCare!.push(place)
      else if (kind === "petRacer") plan.pets.push({ ...place, round })
      else if (kind === "petRound")
        round.push({ x, y, z, slide: y > 0.1 ? RACING : undefined }) // hops over the floor
      else plan.spots.push({ ...place, scale: scale.x, activity: kind as Activity })
    }
  }
  plan.stairs = Object.values(stairs)
  plan.lanes = Object.values(lanes) as Lane[]
  return { model: toModel(scene), plan, doors, entrance: entranceOf(plan), games }
}

/** Several models, by their names. Rejects if any file can't be fetched. */
export async function loadModels<Name extends string>(names: readonly Name[]): Promise<Record<Name, Model>> {
  const models = await Promise.all(names.map(loadModel))
  return Object.fromEntries(names.map((name, i) => [name, models[i]])) as Record<Name, Model>
}
