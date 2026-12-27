import * as THREE from "three"
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js"
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { CHRISTMAS } from "../christmas"
import { type Activity, type GameName, GAMES, type RoomName } from "../sim/rooms"
import { GREEN, type PetStop, PLAY_FLOOR, RACING } from "../sim/pets"
import type { Point3 } from "../sim/plan"
import type { RoomPlan, Lane } from "../sim/visitors"
import { isMoving, type Moving } from "./moving"
import { download, downloadAhead, hasModel } from "./files"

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
  /** What a lamp that goes off shines with, panes in its light, and what it throws on things and into the air. */
  lamplight: new THREE.MeshBasicMaterial({ vertexColors: true }),
  lampglass: new THREE.MeshBasicMaterial({
    vertexColors: true,
    transparent: true,
    opacity: 0.4,
    depthWrite: false,
    side: THREE.DoubleSide,
  }),
  lampshine: new THREE.MeshBasicMaterial({
    vertexColors: true,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  }),
  /** Feathers: each penguin brings its own color. */
  tint: new THREE.MeshLambertMaterial(),
}

/** The colors of the lamp's things and of its panes when it is off, and how much one sees of those then and when it shines. */
const [OFF, OFF_GLASS, WHITE] = [new THREE.Color(0xbcbcc4), new THREE.Color(0x8fa6d8), new THREE.Color(0xffffff)]
const PANES = { off: 0.24, on: 0.4 }
const colorOf = (name: string) => (MATERIALS[name] as THREE.MeshBasicMaterial).color

/** Has the lamp shine so brightly, 0 to 1. */
export function setLamp(shine: number) {
  colorOf("lamplight").lerpColors(OFF, WHITE, shine)
  colorOf("lampglass").lerpColors(OFF_GLASS, WHITE, shine)
  MATERIALS.lampglass!.opacity = THREE.MathUtils.lerp(PANES.off, PANES.on, shine)
  colorOf("lampshine").setScalar(shine)
}

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder) // for the rooms, which scripts/pack.ts packs

const read = (model: string) => download(model, (file) => loader.parseAsync(file, ""))

/** The files of a model: its own, and at Christmas its decoration, which is a model of its own in models/holiday. */
const filesOf = (model: string) => [model, ...(CHRISTMAS && hasModel(`holiday/${model}`) ? [`holiday/${model}`] : [])]

/** Quietly fetches a room that the player may open next. */
export const loadAhead = (room: RoomName) => filesOf(`rooms/${room}`).forEach(downloadAhead)

/** A model, with its Christmas decoration added at Christmas. */
async function loadScene(model: string): Promise<THREE.Group> {
  const [scene, decoration] = (await Promise.all(filesOf(model).map(read))).map((file) => file.scene)
  if (decoration) scene!.add(...decoration.children.slice())
  return scene!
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
  // Merging also brings the packed directions of surfaces, which come with gaps, into the form that the next merge takes.
  return [...shapes].map(([material, list]) => ({ material, geometry: mergeGeometries(list) }))
}

function toModel(scene: THREE.Object3D): Model {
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

/** Parts of a room's model that the game moves, each around its joint, by their names in the script. */
export type Pieces = Record<string, THREE.Mesh>

export interface Room {
  model: Model
  pieces: Pieces
  /** The places the model marks for penguins and pets. */
  plan: RoomPlan
  /** What moves there by itself. */
  moving: Moving[]
  /** Where the ways to other rooms are, for the player. */
  doors: Partial<Record<RoomName, Point3>>
  /** The doorway that penguins come in by. */
  entrance: Point3
  /** What the player can tap to play a game, such as a table or an arcade machine. */
  games: (Point3 & { game: GameName })[]
}

/** Points of a pet's round from 0 up to this are on the floor, and others in a tube. */
const FLOOR = 0.04
/** How high the middle of a doorway is. */
const DOORWAY_MIDDLE = 0.8

/** How far up one comes by a stair, at least, which is the way in then, without a doorway over it. */
const STAIR_CLIMBS = 0.3

/** The aisle starts out of sight outside, and its second and third points are on either side of the doorway, or on a stair. */
export function entranceOf({ aisle }: Pick<RoomPlan, "aisle">): Point3 {
  const [, outside, inside] = aisle as [Point3, Point3, Point3]
  const isStair = inside.y - outside.y > STAIR_CLIMBS
  const y = isStair ? (outside.y + inside.y) / 2 : inside.y + DOORWAY_MIDDLE
  return { x: (outside.x + inside.x) / 2, y, z: (outside.z + inside.z) / 2 }
}

export async function loadRoom(room: RoomName): Promise<Room> {
  const scene = await loadScene(`rooms/${room}`)
  const doors: Room["doors"] = {}
  const games: Room["games"] = []
  const plan: RoomPlan = { spots: [], aisle: [], tables: [], pets: [], petCare: [] }
  const moving: Moving[] = []
  const stairs: Record<string, Point3[]> = {}
  const lanes: Record<string, Point3[]> = {}
  /** The round that some pets race along, such as through the tube in the Pet Shop. */
  const round: PetStop[] = []
  const pieces: Pieces = {}
  for (const node of scene.children.filter(({ name }) => name.startsWith("piece_"))) {
    scene.remove(node)
    const { geometry, materials } = toModel(node)
    const piece = (pieces[node.name.slice("piece_".length)] = new THREE.Mesh(geometry, materials))
    piece.position.copy(node.position)
    piece.castShadow = piece.receiveShadow = true
  }
  const forward = new THREE.Vector3()
  for (const { name, position, quaternion, scale } of scene.children) {
    const [, kind, to] = name.match(/^([a-zA-Z]+)(?:_([a-zA-Z]+))?-\d+$/) ?? []
    if (!kind) continue
    const { x, y, z } = position
    if (kind === "door") doors[to as RoomName] = { x, y, z }
    else if (kind in GAMES) games.push({ x, y, z, game: kind as GameName })
    else if (isMoving(kind)) moving.push({ what: kind, x, y, z, heading: 0, tilt: quaternion, size: scale.x })
    else if (kind === "aisle") plan.aisle.push({ x, y, z })
    else if (kind === "table") plan.tables!.push({ x, y, z, radius: scale.x })
    else if (kind === "ladder") (plan.ladder ??= []).push({ x, y, z })
    else if (kind === "rigging") (plan.rigging ??= []).push({ x, y, z })
    else if (kind === "stairs") (stairs[to!] ??= []).push({ x, y, z })
    else if (kind === "lane") (lanes[to!] ??= []).push({ x, y, z })
    else {
      forward.set(0, 0, 1).applyQuaternion(quaternion)
      const place = { x, y, z, heading: Math.atan2(forward.x, forward.z) }
      if (kind === "petHome") plan.pets.push(place)
      else if (kind === "petBouncer") plan.pets.push({ ...place, bounces: GREEN })
      else if (kind === "petCannon") plan.pets.push({ ...place, flies: scale.x })
      else if (kind === "lift") plan.lift = place
      else if (kind === "mat") plan.mat = place
      else if (kind === "backDoor") plan.backDoor = place
      else if (kind === "kitchen") plan.kitchen = place
      else if (kind === "paperBin" || kind === "paperFeed") plan[kind] = place
      else if (kind === "petFloor") plan.pets.push({ ...place, roams: PLAY_FLOOR, isForSale: true })
      else if (kind === "petForSale") plan.pets.push({ ...place, isForSale: true })
      else if (kind === "petCare") plan.petCare!.push(place)
      else if (kind === "petRacer") plan.pets.push({ ...place, round })
      else if (kind === "petRound")
        round.push({ x, y, z, slide: y < 0 || y > FLOOR ? RACING : undefined }) // hops over the floor
      else plan.spots.push({ ...place, scale: scale.x, activity: kind as Activity })
    }
  }
  plan.stairs = Object.values(stairs)
  plan.lanes = Object.values(lanes) as Lane[]
  return { model: toModel(scene), pieces, plan, moving, doors, entrance: entranceOf(plan), games }
}

/** Several models, by their names. Rejects if any file can't be fetched. */
export async function loadModels<Name extends string>(names: readonly Name[]): Promise<Record<Name, Model>> {
  const models = await Promise.all(names.map(loadModel))
  return Object.fromEntries(names.map((name, i) => [name, models[i]])) as Record<Name, Model>
}
