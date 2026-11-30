// Search for a continuous contrast transition along a card side. The slope
// range accommodates moderately tilted photos, and the samples avoid corners.
function findSides(contrast, extent, length, far) {
  const min = Math.max(2, Math.ceil(extent * 0.01));
  const max = Math.floor(extent * 0.55);
  const candidates = [];
  for (let distance = min; distance <= max; distance += 1) {
    const position = far ? extent - 1 - distance : distance;
    for (let slope = -0.5; slope <= 0.501; slope += 0.025) {
      let strength = 0;
      let support = 0;
      for (let index = 0; index < 32; index += 1) {
        const offset = (index / 31 - 0.5) * length * 0.52;
        const difference = contrast(position + slope * offset, length / 2 + offset);
        strength += Math.min(difference, 70);
        support += Number(difference >= 12);
      }
      if (support < 13) continue;
      const score = strength / 32 + support - (distance / extent) * 55;
      candidates.push({ position, slope, score });
    }
  }
  const distinct = [];
  candidates.sort((a, b) => b.score - a.score);
  for (const line of candidates) {
    if (distinct.some((other) => Math.abs(line.position - other.position) < 5
        && Math.abs(line.slope - other.slope) < 0.075)) continue;
    distinct.push(line);
    if (distinct.length === 9) break;
  }
  return distinct;
}

function intersect(vertical, horizontal, width, height) {
  const xIntercept = vertical.position - vertical.slope * height / 2;
  const yIntercept = horizontal.position - horizontal.slope * width / 2;
  const x = (xIntercept + vertical.slope * yIntercept) / (1 - vertical.slope * horizontal.slope);
  return [x, yIntercept + horizontal.slope * x];
}

function projectCard([[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) {
  const corners = [[x0, y0], [x1, y1], [x2, y2], [x3, y3]];
  const convex = corners.every(([x, y], index) => {
    const [nx, ny] = corners[(index + 1) % 4];
    const [ex, ey] = corners[(index + 2) % 4];
    return (nx - x) * (ey - ny) - (ny - y) * (ex - nx) > 0;
  });
  if (!convex) return null;
  const dx1 = x1 - x2;
  const dx2 = x3 - x2;
  const dy1 = y1 - y2;
  const dy2 = y3 - y2;
  const dx = x0 - x1 + x2 - x3;
  const dy = y0 - y1 + y2 - y3;
  const determinant = dx1 * dy2 - dx2 * dy1;
  if (Math.abs(determinant) < 1) return null;
  const g = (dx * dy2 - dx2 * dy) / determinant;
  const h = (dx1 * dy - dx * dy1) / determinant;
  return (u, v) => {
    const scale = 1 + g * u + h * v;
    return [
      (x0 + ((1 + g) * x1 - x0) * u + ((1 + h) * x3 - x0) * v) / scale,
      (y0 + ((1 + g) * y1 - y0) * u + ((1 + h) * y3 - y0) * v) / scale,
    ];
  };
}

function findOutline(width, height, sideSets, contrast) {
  const length = ([x, y], [a, b]) => Math.hypot(x - a, y - b);
  let best = null;
  for (const left of sideSets[0]) for (const right of sideSets[1]) {
    if (right.position - left.position < width * 0.24) continue;
    for (const top of sideSets[2]) for (const bottom of sideSets[3]) {
      if (bottom.position - top.position < height * 0.24) continue;
      const corners = [
        intersect(left, top, width, height), intersect(right, top, width, height),
        intersect(right, bottom, width, height), intersect(left, bottom, width, height),
      ];
      if (corners.some(([x, y]) => x < 2 || x > width - 3 || y < 2 || y > height - 3)) continue;
      const edges = corners.map((point, index) => length(point, corners[(index + 1) % 4]));
      const ratio = (edges[0] + edges[2]) / (edges[1] + edges[3]);
      if (ratio < 0.49 || ratio > 1.06 || Math.abs(left.slope - right.slope) > 0.36
          || Math.abs(top.slope - bottom.slope) > 0.65) continue;
      const area = corners.reduce((sum, [x, y], index) => {
        const [nx, ny] = corners[(index + 1) % 4];
        return sum + x * ny - y * nx;
      }, 0) / (2 * width * height);
      if (area < 0.09) continue;

      let total = 0;
      let weakest = Infinity;
      for (let side = 0; side < 4; side += 1) {
        const [x, y] = corners[side];
        const [nx, ny] = corners[(side + 1) % 4];
        let score = 0;
        let support = 0;
        for (let index = 0; index < 16; index += 1) {
          const t = 0.07 + index * 0.86 / 15;
          const px = x + (nx - x) * t;
          const py = y + (ny - y) * t;
          const edge = side % 2 ? contrast[0](px, py) : contrast[1](py, px);
          score += Math.min(edge, 45);
          support += Number(edge >= 12);
        }
        weakest = Math.min(weakest, support);
        total += score / 16 + support;
      }
      if (weakest < 7) continue;
      const score = total + 190 * area - 60 * Math.abs(Math.log(ratio / 0.715));
      if (!best || score > best.score) best = { corners, score };
    }
  }
  return best?.corners ?? [];
}

function findPrintedEdge(offset, extent, length, distance, pixel, difference) {
  let best = null;
  for (let depth = Math.ceil(extent * 0.025); depth <= extent * 0.16; depth += 1) {
    let strength = 0;
    let support = 0;
    let stableRim = 0;
    for (let index = 0; index < 36; index += 1) {
      const along = length * (0.13 + 0.74 * index / 35);
      const rim = pixel(offset + distance * Math.max(2, depth - 4), along);
      const before = pixel(offset + distance * (depth - 1), along);
      const after = pixel(offset + distance * (depth + 1), along);
      const edge = difference(before, after);
      strength += Math.min(edge, 65);
      support += Number(edge >= 12);
      stableRim += Number(difference(rim, before) < 17);
    }
    if (support < 15 || stableRim < 23) continue;
    const score = strength / 36 + support + stableRim * 0.5 - depth * 1.15;
    if (!best || score > best.score) best = { position: offset + distance * depth, score };
  }
  return best;
}

export function detectBorders({ data, width, height }, markedOuter = null) {
  const empty = { outer: [], inner: [] };
  if (Math.min(width, height) < 32) return empty;

  function pixel(x, y) {
    x = Math.round(x);
    y = Math.round(y);
    return x >= 0 && x < width && y >= 0 && y < height ? (y * width + x) * 4 : -1;
  }
  function difference(first, second) {
    if (first < 0 || second < 0) return 0;
    return Math.max(
      Math.abs(data[first] - data[second]),
      Math.abs(data[first + 1] - data[second + 1]),
      Math.abs(data[first + 2] - data[second + 2]),
    );
  }

  const acrossX = (x, y) => difference(pixel(x - 2, y), pixel(x + 2, y));
  const acrossY = (y, x) => difference(pixel(x, y - 2), pixel(x, y + 2));
  const outer = markedOuter ?? findOutline(width, height, [
    findSides(acrossX, width, height, false), findSides(acrossX, width, height, true),
    findSides(acrossY, height, width, false), findSides(acrossY, height, width, true),
  ], [acrossX, acrossY]);
  if (!outer.length) return empty;
  const project = projectCard(outer);
  if (!project) return empty;

  // Sample the printed border in perspective-corrected card coordinates.
  const cardWidth = 160;
  const cardHeight = 224;
  const cardPixel = (x, y) => pixel(...project(x / cardWidth, y / cardHeight));
  // A textureless interior can be a sleeve or an unrelated rectangular object.
  let details = 0;
  for (let y = 28; y < 200; y += 7) {
    for (let x = 20; x < 145; x += 7) {
      details += Number(difference(cardPixel(x, y), cardPixel(x + 3, y + 3)) >= 15);
    }
  }
  if (!markedOuter && details < 20) return empty;

  const swap = (y, x) => cardPixel(x, y);
  const innerLeft = findPrintedEdge(0, cardWidth, cardHeight, 1, cardPixel, difference);
  const innerRight = findPrintedEdge(cardWidth, cardWidth, cardHeight, -1, cardPixel, difference);
  const innerTop = findPrintedEdge(0, cardHeight, cardWidth, 1, swap, difference);
  const innerBottom = findPrintedEdge(cardHeight, cardHeight, cardWidth, -1, swap, difference);
  if (!innerLeft || !innerRight || !innerTop || !innerBottom) return { outer, inner: [] };

  const inner = [
    [innerLeft.position, innerTop.position],
    [innerRight.position, innerTop.position],
    [innerRight.position, innerBottom.position],
    [innerLeft.position, innerBottom.position],
  ].map(([x, y]) => project(x / cardWidth, y / cardHeight));
  return { outer, inner };
}

export function detectImageBorders(image, markedOuter = null) {
  const canvas = document.createElement("canvas");
  const scale = Math.min(1, 480 / Math.max(image.naturalWidth, image.naturalHeight));
  canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
  canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
  const context = canvas.getContext("2d", { willReadFrequently: true });
  if (!context) return { outer: [], inner: [] };
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
  const scaledOuter = markedOuter?.map(([x, y]) => [
    x * canvas.width / image.naturalWidth,
    y * canvas.height / image.naturalHeight,
  ]);
  const { outer, inner } = detectBorders(
    context.getImageData(0, 0, canvas.width, canvas.height), scaledOuter,
  );
  const toPhoto = (points) => points.map(([x, y]) => [
    x * image.naturalWidth / canvas.width,
    y * image.naturalHeight / canvas.height,
  ]);
  return { outer: toPhoto(outer), inner: toPhoto(inner) };
}
