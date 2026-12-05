// The texture of the ground: sand with ripples, computed and not loaded.

export const SAND_SIZE = 128;

// A small generator of numbers in [0, 1), always the same ones for a seed.
function randomNumbers(seed) {
  let state = seed;
  return () => {
    state = (Math.imul(state, 1103515245) + 12345) & 0x7fffffff;
    return state / 0x80000000;
  };
}

// RGBA bytes of a square of SAND_SIZE pixels. The waves have a whole number of periods in the square, so it
// repeats without a seam.
export function sandPixels() {
  const pixels = new Uint8Array(SAND_SIZE * SAND_SIZE * 4);
  const random = randomNumbers(141);
  for (let y = 0; y < SAND_SIZE; y += 1) {
    for (let x = 0; x < SAND_SIZE; x += 1) {
      const u = (2 * Math.PI * x) / SAND_SIZE;
      const v = (2 * Math.PI * y) / SAND_SIZE;
      const ripple = Math.sin(
        6 * v + 0.9 * Math.sin(u) + 0.5 * Math.sin(2 * u),
      );
      const light = 0.9 + 0.055 * ripple + 0.07 * (random() - 0.5);
      const i = 4 * (y * SAND_SIZE + x);
      pixels[i] = 238 * light;
      pixels[i + 1] = 204 * light;
      pixels[i + 2] = 142 * light;
      pixels[i + 3] = 255;
    }
  }
  return pixels;
}
