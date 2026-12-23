import { isChristmas } from "./sim/holiday"

/**
 * Whether the game is dressed for Christmas today, which stays the same until the page is reloaded. It never is where
 * there is no page, as in the tests.
 */
export const CHRISTMAS = "location" in globalThis && isChristmas(new Date(), location.search)
