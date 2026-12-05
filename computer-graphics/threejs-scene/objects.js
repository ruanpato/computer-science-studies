// What is in the scene, as plain data: no three.js here, so another renderer can draw the same objects.
//
// A part has a `shape` with its `size`, in metres, centred on its own origin:
//   box       [width, height, depth]               along x, y and z
//   cylinder  [top radius, bottom radius, height]  along y; a cone when the top radius is 0
//   sphere    [radius]
// and, all optional, `at` (position), `turn` (degrees about x, y and z, applied as Rx Ry Rz), `stretch` (scale) and
// `detail` (faces around, and for a sphere also from pole to pole). A part with `parts` is a group: what is in it is
// placed in its frame. `name` is for what moves. y points up, and the ground is at y = 0.

const SNOW = "#f4f8ff";
const COAL = "#23232b";
const WOOD = "#8a5a33";
const IRON = "#4b5563";
const GREEN = "#3f8f4f";

const eyes = (x, y, z, radius) =>
  [-x, x].flatMap((side) => [
    { shape: "sphere", size: [radius], at: [side, y, z], color: "#ffffff" },
    {
      shape: "sphere",
      size: [radius * 0.5],
      at: [side + radius * 0.2, y, z + radius * 0.65],
      color: COAL,
    },
  ]);

// The bus has not come yet. The clock has no hands, so it is never late.
const busStop = {
  name: "bus stop",
  at: [0, 0, -1.6],
  parts: [
    { shape: "box", size: [6, 0.16, 2.4], at: [0, 0.08, 0], color: "#b9b4a7" },
    ...[-2.7, 2.7].flatMap((x) =>
      [-0.95, 0.95].map((z) => ({
        shape: "cylinder",
        size: [0.06, 0.06, 2.6],
        at: [x, 1.46, z],
        color: IRON,
      })),
    ),
    {
      shape: "box",
      size: [6.2, 0.12, 2.6],
      at: [0, 2.82, 0],
      turn: [-4, 0, 0],
      color: "#c2413a",
    },
    {
      shape: "box",
      size: [5.2, 1.5, 0.05],
      at: [0, 1.5, -0.95],
      color: "#9cc7d8",
    },
    { shape: "box", size: [3.4, 0.1, 0.5], at: [0, 0.66, -0.5], color: WOOD },
    ...[-1.5, 1.5].map((x) => ({
      shape: "box",
      size: [0.1, 0.5, 0.45],
      at: [x, 0.38, -0.5],
      color: IRON,
    })),
    {
      name: "sign",
      at: [3.6, 0, 1.2],
      parts: [
        {
          shape: "cylinder",
          size: [0.05, 0.05, 2.9],
          at: [0, 1.45, 0],
          color: IRON,
        },
        {
          shape: "cylinder",
          size: [0.42, 0.42, 0.08],
          at: [0, 2.95, 0.02],
          turn: [90, 0, 0],
          detail: [32],
          color: "#f2c230",
        },
        {
          shape: "cylinder",
          size: [0.34, 0.34, 0.1],
          at: [0, 2.95, 0.02],
          turn: [90, 0, 0],
          detail: [32],
          color: "#fffdf2",
        },
        {
          shape: "sphere",
          size: [0.035],
          at: [0, 2.95, 0.08],
          color: COAL,
        },
        // The timetable has one line, and it is crossed out.
        {
          shape: "box",
          size: [0.6, 0.8, 0.05],
          at: [0, 1.9, 0.06],
          color: "#fffdf2",
        },
        {
          shape: "box",
          size: [0.44, 0.05, 0.02],
          at: [0, 2.1, 0.09],
          color: COAL,
        },
        {
          shape: "box",
          size: [0.5, 0.03, 0.02],
          at: [0, 2.1, 0.11],
          turn: [0, 0, 12],
          color: "#c2413a",
        },
      ],
    },
  ],
};

// A snowman on holiday. The puddle is the part of the holiday that is already over.
const snowman = {
  name: "snowman",
  at: [1.5, 0, 0.9],
  turn: [0, -12, 0],
  parts: [
    {
      shape: "cylinder",
      size: [0.95, 0.95, 0.02],
      at: [0.1, 0.01, 0.1],
      stretch: [1.15, 1, 0.8],
      detail: [32],
      color: "#8fc7e8",
    },
    {
      shape: "sphere",
      size: [0.6],
      at: [0, 0.5, 0],
      stretch: [1.1, 0.85, 1.1],
      color: SNOW,
    },
    { shape: "sphere", size: [0.42], at: [0, 1.25, 0], color: SNOW },
    { shape: "sphere", size: [0.3], at: [0, 1.82, 0], color: SNOW },
    ...[1.1, 1.28, 1.46].map((y, i) => ({
      shape: "sphere",
      size: [0.04],
      at: [0, y, [0.4, 0.43, 0.37][i]],
      color: COAL,
    })),
    {
      shape: "cylinder",
      size: [0, 0.05, 0.36],
      at: [0, 1.78, 0.44],
      turn: [90, 0, 0],
      color: "#f08a24",
    },
    {
      shape: "box",
      size: [0.5, 0.05, 0.04],
      at: [0, 1.94, 0.28],
      color: COAL,
    },
    ...[-0.13, 0.13].map((x) => ({
      shape: "box",
      size: [0.2, 0.14, 0.05],
      at: [x, 1.89, 0.28],
      color: COAL,
    })),
    {
      shape: "cylinder",
      size: [0.5, 0.5, 0.04],
      at: [0, 2.06, 0],
      detail: [32],
      color: "#e3c16f",
    },
    {
      shape: "cylinder",
      size: [0.22, 0.28, 0.24],
      at: [0, 2.18, 0],
      color: "#e3c16f",
    },
    {
      shape: "cylinder",
      size: [0.29, 0.29, 0.06],
      at: [0, 2.11, 0],
      color: "#c2413a",
    },
    ...[
      { at: [-0.62, 1.4, 0], turn: [0, 0, 60] },
      { at: [0.62, 1.4, 0], turn: [0, 0, -60] },
    ].map((arm) => ({
      shape: "cylinder",
      size: [0.02, 0.03, 0.6],
      ...arm,
      color: WOOD,
    })),
  ],
};

// A cactus that waves at every bus, and hugs nobody.
const arm = (side) => ({
  name: side < 0 ? "left arm" : "right arm",
  at: [side * 0.3, 1.2, 0],
  parts: [
    {
      shape: "cylinder",
      size: [0.13, 0.13, 0.4],
      at: [side * 0.2, 0, 0],
      turn: [0, 0, 90],
      color: GREEN,
    },
    { shape: "sphere", size: [0.13], at: [side * 0.4, 0, 0], color: GREEN },
    {
      shape: "cylinder",
      size: [0.12, 0.13, 0.6],
      at: [side * 0.4, 0.3, 0],
      color: GREEN,
    },
    { shape: "sphere", size: [0.12], at: [side * 0.4, 0.6, 0], color: GREEN },
  ],
});
const cactus = {
  name: "cactus",
  at: [-1.7, 0, 1.1],
  turn: [0, 18, 0],
  parts: [
    {
      name: "cactus body",
      parts: [
        {
          shape: "cylinder",
          size: [0.34, 0.38, 1.9],
          at: [0, 0.95, 0],
          color: GREEN,
        },
        { shape: "sphere", size: [0.34], at: [0, 1.9, 0], color: GREEN },
        arm(-1),
        arm(1),
        ...eyes(0.13, 1.72, 0.3, 0.09),
        {
          shape: "box",
          size: [0.2, 0.03, 0.03],
          at: [0, 1.48, 0.36],
          color: COAL,
        },
        {
          shape: "cylinder",
          size: [0.16, 0.02, 0.14],
          at: [0.1, 2.28, 0],
          turn: [0, 0, -14],
          detail: [8],
          color: "#e85d9e",
        },
        {
          shape: "sphere",
          size: [0.05],
          at: [0.12, 2.36, 0],
          color: "#f2c230",
        },
      ],
    },
  ],
};

// A barrel with nothing in it but ambition. Its origin is its centre, so it rolls about it.
const barrel = {
  name: "barrel",
  at: [3.6, 0.62, 1.6],
  parts: [
    {
      shape: "cylinder",
      size: [0.36, 0.46, 0.6],
      at: [0, 0.3, 0],
      detail: [20],
      color: WOOD,
    },
    {
      shape: "cylinder",
      size: [0.46, 0.36, 0.6],
      at: [0, -0.3, 0],
      detail: [20],
      color: WOOD,
    },
    ...[-0.42, -0.14, 0.14, 0.42].map((y) => ({
      shape: "cylinder",
      size: [1, 1, 0.07].map((value, i) =>
        i < 2 ? 0.475 - Math.abs(y) / 6 : value,
      ),
      at: [0, y, 0],
      detail: [20],
      color: IRON,
    })),
    {
      shape: "cylinder",
      size: [0.05, 0.05, 0.06],
      at: [0, 0.08, 0.46],
      turn: [90, 0, 0],
      color: "#e3c16f",
    },
  ],
};

// A boulder. It was here first, and has seen the bus once.
const boulder = {
  name: "boulder",
  at: [-3.9, 0, 0.2],
  turn: [0, 25, 0],
  parts: [
    {
      shape: "sphere",
      size: [0.9],
      at: [0, 0.55, 0],
      stretch: [1.2, 0.85, 0.95],
      detail: [9, 6],
      color: "#8d8579",
    },
    {
      shape: "sphere",
      size: [0.5],
      at: [0.7, 0.2, 0.5],
      detail: [7, 5],
      color: "#7d766b",
    },
    ...eyes(0.2, 0.92, 0.72, 0.13),
  ],
};

const dune = (x, z, width, height) => ({
  shape: "sphere",
  size: [1],
  at: [x, 0, z],
  stretch: [width, height, width * 0.55],
  detail: [48, 24],
  color: "#dcb878",
});
const dunes = {
  name: "dunes",
  parts: [
    dune(-26, -34, 22, 5),
    dune(14, -46, 30, 7.5),
    dune(44, -24, 18, 4),
    dune(-48, -8, 16, 3.5),
  ],
};

export const OBJECTS = [busStop, snowman, cactus, barrel, boulder, dunes];

// The moves of the cactus. Each track takes one part through `turns`, in degrees, or `places`, in metres from
// where the part is, at the given seconds. The last value is the first one, so that the move repeats.
export const ACTIONS = {
  Wave: [
    {
      part: "right arm",
      seconds: [0, 0.4, 0.7, 1, 1.3, 1.6, 2],
      turns: [
        [0, 0, 0],
        [0, 0, -45],
        [0, 0, -15],
        [0, 0, -45],
        [0, 0, -15],
        [0, 0, -45],
        [0, 0, 0],
      ],
    },
  ],
  Hop: [
    {
      part: "cactus body",
      seconds: [0, 0.15, 0.45, 0.75, 1.1],
      places: [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0.7, 0],
        [0, 0, 0],
        [0, 0, 0],
      ],
    },
  ],
  "Look for the bus": [
    {
      part: "cactus body",
      seconds: [0, 0.8, 1.6, 2.6, 3.4, 4],
      turns: [
        [0, 0, 0],
        [0, 70, 0],
        [0, 70, 0],
        [0, -70, 0],
        [0, -70, 0],
        [0, 0, 0],
      ],
    },
  ],
};
