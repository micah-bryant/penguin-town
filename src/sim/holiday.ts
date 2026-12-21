/**
 * Whether Penguin Town is dressed for Christmas: from 1 to 30 December, by the player's own clock, every year. Adding
 * ?christmas=on or ?christmas=off to the address shows it on any day, or not at all.
 */
export function isChristmas(date: Date, query: string): boolean {
  const asked = new URLSearchParams(query).get("christmas")
  if (asked === "on" || asked === "off") return asked === "on"
  return date.getMonth() === 11 && date.getDate() <= 30
}
