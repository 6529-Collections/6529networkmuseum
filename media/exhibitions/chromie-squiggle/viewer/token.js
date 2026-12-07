// Chromie Squiggle by Snowfro, run from the 6529 Network Museum's copies on
// IPFS. squiggle.js is the project 0 script exactly as the original Art
// Blocks contract (0x059edd72cd353df5106d2b9cc5ab83a52287ac3a) stores it;
// p5.min.js is the p5.js 1.0.0 the script names. This file only sets the
// token the script draws, as Art Blocks' own pages do, from the address:
// index.html#token=6529&hash=0x... (the hash the contract records for it).
var tokenData = (function () {
  var params = new URLSearchParams(location.hash.slice(1));
  var hash = (params.get("hash") || "").toLowerCase();
  var token = params.get("token") || "";
  // Without a well-formed hash there is nothing to draw, and the page stays
  // blank.
  return {
    tokenId: /^\d{1,4}$/.test(token) ? token : "",
    hashes: /^0x[0-9a-f]{64}$/.test(hash) ? [hash] : [],
  };
})();
