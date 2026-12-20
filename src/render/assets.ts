import * as THREE from "three"
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { OBJECT_TYPES, type ObjectType } from "../sim/catalog"

/** A shape and the materials for each of its parts. */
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
}

const loader = new GLTFLoader()

async function loadModel(name: string): Promise<Model> {
  const { scene } = await loader.loadAsync(FILES[`../models/${name}.glb`]!)
  const parts: THREE.Mesh[] = []
  scene.traverse((node) => {
    if (node instanceof THREE.Mesh) parts.push(node)
  })
  return {
    geometry: mergeGeometries(
      parts.map((part) => part.geometry),
      true,
    ),
    materials: parts.map((part) => MATERIALS[(part.material as THREE.Material).name]!),
  }
}

/** Everything that can be placed on the island. Rejects if any file can't be fetched. */
export async function loadObjectModels(): Promise<Record<ObjectType, Model>> {
  const models = await Promise.all(OBJECT_TYPES.map(loadModel))
  return Object.fromEntries(OBJECT_TYPES.map((type, i) => [type, models[i]])) as Record<ObjectType, Model>
}
