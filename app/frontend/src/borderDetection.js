// Search for a continuous contrast transition along a card side. The slope
// range accommodates moderately tilted photos, and the samples avoid corners.
function findSides(contrast, extent, length, far, minimumContrast) {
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
        const difference = Math.abs(contrast(position + slope * offset, length / 2 + offset));
        strength += Math.min(difference, minimumContrast === 12 ? 70 : 14);
        support += Number(difference >= minimumContrast);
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

function outlineArea(corners) {
  return corners.reduce((sum, [x, y], index) => {
    const [nx, ny] = corners[(index + 1) % 4];
    return sum + x * ny - y * nx;
  }, 0) / 2;
}

function findOutline(width, height, sideSets, contrast, minimumContrast) {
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
      if (minimumContrast !== 12 && corners.some(([x, y]) =>
        Math.min(x, y, width - x, height - y) < Math.min(width, height) * 0.015
      )) continue;
      const edges = corners.map((point, index) => length(point, corners[(index + 1) % 4]));
      const ratio = (edges[0] + edges[2]) / (edges[1] + edges[3]);
      if (ratio < 0.49 || ratio > 1.06 || Math.abs(left.slope - right.slope) > 0.36
          || Math.abs(top.slope - bottom.slope) > 0.65) continue;
      const area = outlineArea(corners) / (width * height);
      if (area < 0.09) continue;

      let total = 0;
      let weakest = Infinity;
      for (let side = 0; side < 4; side += 1) {
        const [x, y] = corners[side];
        const [nx, ny] = corners[(side + 1) % 4];
        let score = 0;
        let support = 0;
        let direction = 0;
        for (let index = 0; index < 16; index += 1) {
          const t = 0.07 + index * 0.86 / 15;
          const px = x + (nx - x) * t;
          const py = y + (ny - y) * t;
          const edge = side % 2 ? contrast[0](px, py) : contrast[1](py, px);
          const magnitude = Math.abs(edge);
          score += Math.min(magnitude, minimumContrast === 12 ? 45 : 14);
          if (magnitude >= minimumContrast) {
            support += 1;
            direction += Math.sign(edge);
          }
        }
        if (minimumContrast !== 12 && (support + Math.abs(direction)) / 2 < 11) support = 0;
        weakest = Math.min(weakest, support);
        total += score / 16 + support;
      }
      if (weakest < (minimumContrast === 12 ? 7 : 12)) continue;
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
      support += Number(edge >= 8);
      stableRim += Number(difference(rim, before) < 17);
    }
    if (support < 15 || stableRim < 23) continue;
    const score = strength / 36 + support + stableRim * 0.5 - depth * 1.15;
    if (!best || score > best.score) best = { position: offset + distance * depth, score };
  }
  return best;
}

function detectPortrait(data, width, height, index) {
  const empty = { outer: [], inner: [] };
  if (Math.min(width, height) < 32) return empty;

  function pixel(x, y) {
    x = Math.round(x);
    y = Math.round(y);
    return x >= 0 && x < width && y >= 0 && y < height ? index(x, y) * 4 : -1;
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
  function search(xContrast, yContrast, threshold) {
    return findOutline(width, height, [
      findSides(xContrast, width, height, false, threshold), findSides(xContrast, width, height, true, threshold),
      findSides(yContrast, height, width, false, threshold), findSides(yContrast, height, width, true, threshold),
    ], [xContrast, yContrast], threshold);
  }
  const strong = search(acrossX, acrossY, 12);
  // Use the median signed transition across adjacent scan lines to retain
  // faint edges while suppressing isolated changes in background texture.
  const smooth = (contrast) => (position, along) => {
    const a = contrast(position, along - 1);
    const b = contrast(position, along);
    const c = contrast(position, along + 1);
    return a + b + c - Math.max(a, b, c) - Math.min(a, b, c);
  };
  function signedDifference(first, second) {
    if (first < 0 || second < 0) return 0;
    // Keep the direction of the strongest color transition. Background
    // texture tends to alternate directions even when its contrast is high.
    let strongest = 0;
    for (let channel = 0; channel < 3; channel += 1) {
      const change = data[second + channel] - data[first + channel];
      if (Math.abs(change) > Math.abs(strongest)) strongest = change;
    }
    return strongest;
  }
  const weak = search(
    smooth((x, y) => signedDifference(pixel(x - 2, y), pixel(x + 2, y))),
    smooth((y, x) => signedDifference(pixel(x, y - 2), pixel(x, y + 2))),
    5,
  );
  const enclosesStrong = weak.length && strong.every(([x, y]) =>
    weak.every(([ax, ay], index) => {
      const [bx, by] = weak[(index + 1) % 4];
      return (bx - ax) * (y - ay) - (by - ay) * (x - ax) >= -5 * Math.hypot(bx - ax, by - ay);
    })
  );
  const outer = !strong.length || (enclosesStrong && outlineArea(weak) > 1.15 * outlineArea(strong))
    ? weak : strong;
  if (!outer.length) return empty;
  const project = projectCard(outer);
  if (!project) return empty;

  // Compare strips on opposite sides of each edge. A false rectangle can
  // enclose artwork yet have one side running entirely through the background.
  const separation = outer.map(([x, y], side) => {
    const [nx, ny] = outer[(side + 1) % 4];
    const dx = nx - x;
    const dy = ny - y;
    const length = Math.hypot(dx, dy);
    const changes = [];
    for (let i = 0; i < 21; i += 1) {
      const t = 0.1 + i * 0.04;
      const px = x + dx * t;
      const py = y + dy * t;
      const offsetX = -dy / length * 4;
      const offsetY = dx / length * 4;
      changes.push(difference(pixel(px - offsetX, py - offsetY), pixel(px + offsetX, py + offsetY)));
    }
    return changes.sort((a, b) => a - b)[7];
  });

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
  if (details < 20) return empty;

  const swap = (y, x) => cardPixel(x, y);
  function printedPair(extent, length, sample) {
    let near = findPrintedEdge(0, extent, length, 1, sample, difference);
    let far = findPrintedEdge(extent, extent, length, -1, sample, difference);
    // A deep line with no opposing border is often a text box on full-art cards.
    if (!far && near?.position > extent * 0.1) near = null;
    if (!near && far?.position < extent * 0.9) far = null;
    return [near, far];
  }
  const [innerLeft, innerRight] = printedPair(cardWidth, cardHeight, cardPixel);
  const [innerTop, innerBottom] = printedPair(cardHeight, cardWidth, swap);
  const inner = [
    [innerLeft?.position ?? cardWidth * 0.045, innerTop?.position ?? cardHeight * 0.045],
    [innerRight?.position ?? cardWidth * 0.955, innerTop?.position ?? cardHeight * 0.045],
    [innerRight?.position ?? cardWidth * 0.955, innerBottom?.position ?? cardHeight * 0.955],
    [innerLeft?.position ?? cardWidth * 0.045, innerBottom?.position ?? cardHeight * 0.955],
  ].map(([x, y]) => project(x / cardWidth, y / cardHeight));
  return { outer, inner, separation, estimated: !innerLeft || !innerRight || !innerTop || !innerBottom };
}

export function detectBorders({ data, width, height }) {
  const upright = detectPortrait(data, width, height, (x, y) => y * width + x);
  const sideways = detectPortrait(data, height, width, (x, y) => x * width + width - 1 - y);

  function score({ outer, separation }) {
    if (!outer.length) return 0;
    const lengths = outer.map(([x, y], i) => {
      const [nextX, nextY] = outer[(i + 1) % 4];
      return Math.hypot(nextX - x, nextY - y);
    });
    const ratio = (lengths[0] + lengths[2]) / (lengths[1] + lengths[3]);
    const weakest = Math.min(...separation);
    const edgeWeight = 1 + Math.min(weakest, 48) / 12;
    return outlineArea(outer) * edgeWeight / (1 + 2 * Math.abs(Math.log(ratio / 0.715)));
  }

  const landscape = score(sideways) > score(upright);
  const { outer, inner, estimated } = landscape ? sideways : upright;
  if (!landscape) return { outer, inner, estimated };
  // Map both outlines back in matching top-left, clockwise order.
  const toPhoto = (points) => [3, 0, 1, 2].map((i) => {
    const [x, y] = points[i];
    return [width - 1 - y, x];
  });
  return { outer: toPhoto(outer), inner: toPhoto(inner), estimated };
}

export function seedBorders(width, height) {
  const ratio = width > height ? 1 / 0.715 : 0.715;
  const cardHeight = Math.min(height * 0.8, width * 0.8 / ratio);
  const cardWidth = cardHeight * ratio;
  const rectangle = (scale) => [
    [-1, -1], [1, -1], [1, 1], [-1, 1],
  ].map(([x, y]) => [(width + x * cardWidth * scale) / 2, (height + y * cardHeight * scale) / 2]);
  return { outer: rectangle(1), inner: rectangle(0.86), estimated: true };
}

export function detectImageBorders(image) {
  const canvas = document.createElement("canvas");
  const scale = Math.min(1, 480 / Math.max(image.naturalWidth, image.naturalHeight));
  canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
  canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
  const context = canvas.getContext("2d", { willReadFrequently: true });
  const fallback = () => seedBorders(image.naturalWidth, image.naturalHeight);
  if (!context) return fallback();
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
  const { outer, inner, estimated } = detectBorders(
    context.getImageData(0, 0, canvas.width, canvas.height),
  );
  if (!outer.length) return fallback();
  const toPhoto = (points) => points.map(([x, y]) => [
    x * image.naturalWidth / canvas.width,
    y * image.naturalHeight / canvas.height,
  ]);
  return { outer: toPhoto(outer), inner: toPhoto(inner), estimated };
}
