const whole = new Intl.NumberFormat("en", { maximumFractionDigits: 0 })

/** Rounds down, so the display never promises a coin that can't be spent yet. */
export function formatCoins(coins: number): string {
  return whole.format(Math.floor(coins))
}

export function formatRate(perMinute: number): string {
  return `${whole.format(perMinute)}/min`
}
