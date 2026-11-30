import assert from "node:assert/strict";
import test from "node:test";
import { detectBorders, detectImageBorders, seedBorders } from "../src/borderDetection.js";

test("finds a faint tilted perimeter around stronger printed lines", () => {
  const width = 400;
  const height = 480;
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const u = x - 0.1 * (y - 240);
      const v = y + 0.1 * (x - 200);
      const onCard = u >= 75 && u < 325 && v >= 65 && v < 415;
      const onPrint = u >= 104 && u < 296 && v >= 93 && v < 387;
      const noise = (x * 13 + y * 17) % 3 - 1;
      const value = (onPrint ? 100 + ((Math.floor(u / 11) + Math.floor(v / 14)) % 2) * 35
        : onCard ? 194 : 188) + noise;
      data.set([value, value, value, 255], (y * width + x) * 4);
    }
  }
  const { outer, inner } = detectBorders({ data, width, height });
  for (const [actual, expected] of [
    [outer, [[75, 65], [325, 65], [325, 415], [75, 415]]],
    [inner, [[104, 93], [296, 93], [296, 387], [104, 387]]],
  ]) {
    assert.equal(actual.length, 4);
    actual.forEach(([x, y], index) => {
      assert.ok(Math.abs(x - 0.1 * (y - 240) - expected[index][0]) < 5);
      assert.ok(Math.abs(y + 0.1 * (x - 200) - expected[index][1]) < 5);
    });
  }

  for (const clockwise of [true, false]) {
    const rotated = new Uint8ClampedArray(data.length);
    const rotate = (x, y) => clockwise ? [height - 1 - y, x] : [y, width - 1 - x];
    for (let y = 0; y < height; y += 1) {
      for (let x = 0; x < width; x += 1) {
        const [rx, ry] = rotate(x, y);
        const start = (y * width + x) * 4;
        rotated.set(data.subarray(start, start + 4), (ry * height + rx) * 4);
      }
    }

    const result = detectBorders({ data: rotated, width: height, height: width });
    const order = clockwise ? [3, 0, 1, 2] : [1, 2, 3, 0];
    for (const [actual, original] of [[result.outer, outer], [result.inner, inner]]) {
      assert.equal(actual.length, 4);
      actual.forEach(([x, y], i) => {
        const [expectedX, expectedY] = rotate(...original[order[i]]);
        assert.ok(Math.hypot(x - expectedX, y - expectedY) < 6);
      });
    }
  }
});

test("provides both sets of draggable corners when no edge can be detected", () => {
  const width = 100;
  const height = 200;
  const data = new Uint8ClampedArray(width * height * 4);
  globalThis.document = {
    createElement: () => ({
      getContext: () => ({ drawImage() {}, getImageData: () => ({ width, height, data }) }),
    }),
  };
  try {
    const result = detectImageBorders({ naturalWidth: width, naturalHeight: height });
    assert.deepEqual(result, seedBorders(width, height));
    assert.equal(result.outer.length, 4);
    assert.equal(result.inner.length, 4);
    assert.equal(result.estimated, true);
  } finally {
    delete globalThis.document;
  }
});
