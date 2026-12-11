// usage: node encode.cjs <basis_encoder.js> <uastc|etc1s> <out.ktx2> <in.png>
const fs = require("fs"), path = require("path");
const [encJs, mode, out, input] = process.argv.slice(2);
const BASIS = require(path.resolve(encJs));
BASIS({ locateFile: (f) => path.join(path.dirname(path.resolve(encJs)), f) }).then((M) => {
  M.initializeBasis();
  const png = new Uint8Array(fs.readFileSync(input));
  const e = new M.BasisEncoder();
  e.setSliceSourceImage(0, png, 0, 0, M.ldr_image_type.cPNGImage.value);
  e.setCreateKTX2File(true); e.setKTX2SRGBTransferFunc(true); e.setPerceptual(true); e.setMipSRGB(true);
  e.setMipGen(true); e.setCheckForAlpha(true); e.setYFlip(true); e.setDebug(false); e.setComputeStats(false);
  if (mode === "uastc") { e.setUASTC(true); e.setKTX2UASTCSupercompression(true); e.setPackUASTCFlags(2); e.setRDOUASTC(true); e.setRDOUASTCQualityScalar(1.0); }
  else { e.setUASTC(false); e.setQualityLevel(230); e.setCompressionLevel(2); }
  const buf = new Uint8Array(32 << 20);
  const t0 = Date.now(); const n = e.encode(buf); e.delete();
  if (!n) { console.error("encode failed", input); process.exit(1); }
  fs.writeFileSync(out, buf.subarray(0, n));
  console.log(path.basename(out), n, (Date.now() - t0) + "ms");
});
