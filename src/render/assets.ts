import * as THREE from "three"
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { OBJECT_TYPES, type ObjectType } from "../sim/catalog"

/** The share of a model that has one material. */
export interface Part {
  geometry: THREE.BufferGeometry
  material: THREE.Material
}

/** A whole shape, with the materials for each of its parts. */
export interface Model {
  geometry: THREE.BufferGeometry
  materials: THREE.Material[]
}

// Bundled like code, so addresses change with the content and browsers never mix old and new files.
const FILES = import.meta.glob<string>("../models/*.glb", { query: "?url", import: "default", eager: true })

/** The material names written by blender/lib.py, shared by every model. */
const MATERIALS: Record<string, THREE.Material> = {
  body: new THREE.MeshLambertMaterial({ vertexColors: true, shadowSide: THREE.DoubleSide }),
  /** Windows and lamps: always bright, whatever the sun does. */
  glow: new THREE.MeshBasicMaterial({ vertexColors: true }),
  /** Feathers: each penguin brings its own color. */
  tint: new THREE.MeshLambertMaterial(),
}

const loader = new GLTFLoader()

async function loadParts(name: string): Promise<Part[]> {
  const { scene } = await loader.loadAsync(FILES[`../models/${name}.glb`]!)
  const parts: Part[] = []
  scene.traverse((node) => {
    if (!(node instanceof THREE.Mesh)) return
    const { geometry, material } = node as THREE.Mesh<THREE.BufferGeometry, THREE.Material>
    parts.push({ geometry, material: MATERIALS[material.name]! })
  })
  return parts
}

async function loadModel(name: string): Promise<Model> {
  const parts = await loadParts(name)
  const shapes = parts.map(({ geometry }) => geometry)
  return { geometry: mergeGeometries(shapes, true), materials: parts.map(({ material }) => material) }
}

/** In parts, because only the feathers take each penguin's own color. */
export const loadPenguin = () => loadParts("penguin")

/** Everything that can be placed on the island. Rejects if any file can't be fetched. */
export async function loadObjectModels(): Promise<Record<ObjectType, Model>> {
  const models = await Promise.all(OBJECT_TYPES.map(loadModel))
  return Object.fromEntries(OBJECT_TYPES.map((type, i) => [type, models[i]])) as Record<ObjectType, Model>
}
