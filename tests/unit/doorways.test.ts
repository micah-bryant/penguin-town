import { expect, test } from "vitest"
import { createDoorways } from "../../src/ui/doorways"

/** Whether a press that wanders so many pixels to the side goes into the building there. */
function goesIn(pointerType: "mouse" | "touch", wandered: number) {
  const canvas = Object.assign(new EventTarget(), { style: {}, title: "" }) as unknown as HTMLCanvasElement
  let entered = false
  createDoorways(
    canvas,
    () => "igloo",
    () => (entered = true),
  )
  const send = (type: string, clientX: number) => {
    const pointer = { pointerType, clientX, clientY: 0, isPrimary: true, button: 0, buttons: 1 }
    canvas.dispatchEvent(Object.assign(new Event(type), pointer))
  }
  send("pointerdown", 0)
  send("pointermove", wandered)
  send("pointerup", wandered)
  return entered
}

test("a tap goes into a building even if the finger wobbles, and a mouse has to be steadier", () => {
  expect([0, 8, 20].map((wandered) => goesIn("touch", wandered))).toEqual([true, true, false])
  expect([0, 3, 8].map((wandered) => goesIn("mouse", wandered))).toEqual([true, true, false])
})
