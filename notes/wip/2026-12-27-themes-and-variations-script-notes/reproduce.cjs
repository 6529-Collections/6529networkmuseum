
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const crypto = require("crypto");

const dir = path.resolve(__dirname, "../../../evidence/vera-molnar-210-technical/derived/scripts");
let full = "";
for (let i = 0; i < 11; i++) {
  full += fs.readFileSync(path.join(dir, String(i).padStart(2, "0") + ".js.txt"), "utf8");
}

async function runWithTokenData(td) {
  const ops = [];
  const mathRandomCalls = [];
  let offscreenCounter = 0;

  class MockPath2D {
    constructor(d) { this.d = d; }
  }

  function makeCtx(label) {
    const state = {
      fillStyle: null, strokeStyle: null, lineWidth: 1, lineCap: "butt", lineJoin: "miter",
      globalAlpha: 1, globalCompositeOperation: "source-over", font: "",
      imageSmoothingEnabled: true, webkitImageSmoothingEnabled: true, msImageSmoothingEnabled: true
    };
    return new Proxy(state, {
      set(target, prop, val) {
        target[prop] = val;
        ops.push([label, "set", String(prop), val]);
        return true;
      },
      get(target, prop) {
        if (prop in target) return target[prop];
        return (...args) => {
          const norm = args.map(a => {
            if (a instanceof MockPath2D) return { Path2D: a.d };
            if (a && a.__canvasLabel) return { Canvas: a.__canvasLabel, w: a.width, h: a.height };
            return a;
          });
          ops.push([label, "call", String(prop), norm]);
        };
      }
    });
  }

  class MockOffscreenCanvas {
    constructor(w, h) {
      this.width = w;
      this.height = h;
      this.__canvasLabel = "offscreen-" + (++offscreenCounter);
      ops.push([this.__canvasLabel, "new", w, h]);
    }
    getContext(type) {
      return makeCtx(this.__canvasLabel);
    }
  }

  let canvasEl = null;
  const mockDoc = {
    createElement(tag) {
      if (tag === "link") return { relList: { supports: () => true } };
      if (tag === "canvas") {
        canvasEl = {
          width: 0, height: 0, style: {}, __canvasLabel: "main",
          getContext(type) { return makeCtx("main"); }
        };
        return canvasEl;
      }
      return {};
    },
    querySelectorAll() { return []; },
    body: {
      style: {},
      appendChild(el) { ops.push(["main", "appendChild", el.width, el.height]); }
    }
  };

  let onloadFn = null;
  const mockWindow = {
    innerWidth: 1000,
    innerHeight: 1000,
    addEventListener() {},
    set onload(fn) { onloadFn = fn; },
    get onload() { return onloadFn; }
  };

  const trackedMath = Object.create(Math);
  trackedMath.random = () => {
    mathRandomCalls.push(1);
    return 0.5;
  };

  const sandbox = {
    window: mockWindow,
    document: mockDoc,
    Path2D: MockPath2D,
    OffscreenCanvas: MockOffscreenCanvas,
    tokenData: td,
    Math: trackedMath,
    console,
    Promise,
    Array,
    Object,
    String,
    Number,
    Boolean,
    JSON,
    parseInt,
    parseFloat,
    isNaN,
    Map,
    Set,
    MutationObserver: class { observe() {} },
    fetch: () => { throw new Error("unexpected fetch"); }
  };
  sandbox.globalThis = sandbox;

  const script = new vm.Script(full + "\n;globalThis.__inspect = () => ({ H, T, d, j, cA, P, m, Y, tA });");
  const ctx = vm.createContext(sandbox);
  script.runInContext(ctx);
  if (onloadFn) onloadFn();
  await new Promise(r => setTimeout(r, 80));

  const serialized = JSON.stringify(ops);
  const opsHash = crypto.createHash("sha256").update(serialized).digest("hex");
  return {
    opsCount: ops.length,
    offscreenCount: offscreenCounter,
    opsHash,
    mathRandomCount: mathRandomCalls.length,
    canvasSize: canvasEl ? [canvasEl.width, canvasEl.height] : null,
    inspect: sandbox.__inspect()
  };
}

(async () => {
  try {
    const realHash = "0xd0a3be9aa1a3e101a12ec038ceb71a18846dbc62eac3e91fb425232e7820a318";
    const altHash  = "0xffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
    const zeroHash = "0x0000000000000000000000000000000000000000000000000000000000000000";

    const rReal = await runWithTokenData({ tokenId: "210", hash: realHash });
    const rAlt  = await runWithTokenData({ tokenId: "210", hash: altHash });
    const rZero = await runWithTokenData({ tokenId: "210", hash: zeroHash });
    const rNoH  = await runWithTokenData({ tokenId: "210" });
    const r710  = await runWithTokenData({ tokenId: "710", hash: altHash });
    const r211  = await runWithTokenData({ tokenId: "211", hash: realHash });

    console.log("=== RUNTIME VERIFICATION RESULTS ===");
    for (const [label, r] of [
      ["210 realHash", rReal],
      ["210 altHash (0xff..)", rAlt],
      ["210 zeroHash (0x00..)", rZero],
      ["210 no hash prop", rNoH],
      ["710 altHash (710%500=210)", r710],
      ["211 realHash", r211]
    ]) {
      console.log(label.padEnd(26), "ops:", String(r.opsCount).padStart(6), "offscreen:", String(r.offscreenCount).padStart(3), "Math.random:", r.mathRandomCount, "canvas:", r.canvasSize.join("x"), "sha256:", r.opsHash);
    }

    console.log("\nAll 210 variants + 710 identical?",
      rReal.opsHash === rAlt.opsHash &&
      rReal.opsHash === rZero.opsHash &&
      rReal.opsHash === rNoH.opsHash &&
      rReal.opsHash === r710.opsHash
    );
    console.log("211 differs from 210?", rReal.opsHash !== r211.opsHash);

    const { H, T, d, j, cA, P, m, tA } = rReal.inspect;
    console.log("\n=== TABLE & TOKEN 210 DETAILS ===");
    console.log("H length:", H.length, "T length:", T.length, "d length:", d.length, "canvas j:", j);
    console.log("T:", JSON.stringify(T));
    console.log("d:", JSON.stringify(d));
    console.log("P counts:", { N: P.N.length, F: P.F.length, T: P.T.length });
    console.log("m (pattern) keys:", Object.keys(m).length, Object.keys(m));
    console.log("tA (layout) keys:", Object.keys(tA).length, Object.keys(tA));
    console.log("H[210]:", JSON.stringify(H[210]));
    const cfg210 = cA(H[210]);
    console.log("cA(H[210]):", JSON.stringify(cfg210, null, 2));

    // Check palette chaining across H (Sotheby's claim: bg becomes next fg?)
    let chainMatches = 0;
    for (let k = 0; k < H.length - 1; k++) {
      const p0 = H[k][2];
      const p1 = H[k + 1][2];
      if (p0.some(c => p1.includes(c))) chainMatches++;
    }
    console.log("\nAdjacent rows in H sharing at least one palette colour:", chainMatches, "/", H.length - 1);
    console.log("H[209] palette:", H[209][2].map(i => T[i]));
    console.log("H[210] palette:", H[210][2].map(i => T[i]));
    console.log("H[211] palette:", H[211][2].map(i => T[i]));
  } catch (err) {
    console.error("ERROR:", err.message);
    console.error(err.stack);
    process.exit(1);
  }
})();
