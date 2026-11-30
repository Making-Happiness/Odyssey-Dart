// Install the pinned, isolated package with the command in MILESTONE_1.md first.
import {readFile, writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const runtime = new URL('../.tools/routing/node_modules/valhalla-server/dist/runtime/', import.meta.url);
const metadata = JSON.parse(await readFile(new URL('../runtime.json', runtime), 'utf8'));
const bytes = await readFile(new URL('valhalla.wasm', runtime));
const expected = metadata.artifacts['public/wasm/valhalla.wasm'].sha256;
if (createHash('sha256').update(bytes).digest('hex') !== expected) throw Error('Runtime integrity failure');
globalThis.fetch = async () => { throw Error('Network disabled during local probe'); };
globalThis.readbuffer = (path) => {
  if (path !== 'valhalla.wasm') throw Error('Unexpected runtime file');
  return new Uint8Array(bytes);
};
const factory = (await import(new URL('valhalla.js', runtime))).default;
const started = performance.now();
const memory = new WebAssembly.Memory({initial: 1024, maximum: 4096});
const engine = await factory({
  wasmBinary: bytes,
  wasmMemory: memory,
  print: () => {}, printErr: () => {},
});
const report = {
  sdk: metadata.sdk, valhalla: metadata.versions.valhallaRelease,
  runtimeBytes: bytes.length, initializationMs: Math.round(performance.now()-started),
  memoryBytes: memory.buffer.byteLength,
  exportedOperations: Object.keys(engine).filter(k => /route|init|version|destroy/i.test(k)),
  network: 'disabled', graphAvailable: false, routeValidated: false,
  sdkAdvertisedProfiles: ['auto', 'pedestrian', 'bicycle', 'truck'],
  unsupportedProfiles: ['motorcycle', 'motor_scooter'],
};
await writeFile(new URL('../.data/routing_probe.json', import.meta.url), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
