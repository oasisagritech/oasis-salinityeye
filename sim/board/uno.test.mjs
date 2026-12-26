import test from "node:test"; import assert from "node:assert/strict"; import { fileURLToPath } from "node:url"; import { uno } from "./uno.mjs";
const HEX = process.env.PROGRAM || fileURLToPath(new URL("./build/salinityeye.ino.hex", import.meta.url));
const lines = (u) => u.text.split("\r\n").filter(Boolean);
test("water at 25 C, then warmer and fresher water", () => {
  const u = uno(HEX); u.run(9); assert.equal(lines(u).at(-1), "SE1,25.00,12880.00");
  u.world.waterC = 35; u.world.ec25 = 5000; u.run(12); assert.equal(lines(u).at(-1), "SE1,35.00,5000.00");
});
test("setup commands reach the EC board and are acknowledged", () => {
  const u = uno(HEX, { waterC: 22 }), sent = ["Cal,dry", "Cal,low,12880", "Cal,high,80000", "Cal,?", "K,?", "O,EC,1"];
  u.run(3); for (const c of [...sent, "Cal,low,1413"]) { u.send(c); u.run(4); }
  assert.deepEqual(u.cmds.filter((c) => !/^(T,|R$)/.test(c)), sent);
  assert.ok(u.text.includes("# accepted Cal,? ?CAL,2") && u.text.includes("# accepted K,? ?K,1.0"));
  assert.ok(u.text.includes("# command not recognised: Cal,low,1413"));
});
for (const [name, world, message] of [
  ["no thermometer", { thermometer: false }, "# temperature probe unavailable or outside bench range"],
  ["no EC board", { ezo: false }, "# EC temperature compensation failed"],
  ["EC board too slow", { fault: "busy" }, "# EC read failed"],
  ["EC reply unreadable", { fault: "garbage" }, "# invalid EC response"],
]) test(`${name}: says so and logs no reading`, () => {
  const u = uno(HEX, world); u.run(5); assert.ok(lines(u).includes(message)); assert.ok(!u.text.includes("SE1,"));
});
