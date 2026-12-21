import { isChristmas } from "./sim/holiday"

/** Whether the game is dressed for Christmas today, which stays the same until the page is reloaded. */
export const CHRISTMAS = isChristmas(new Date(), location.search)
