// The compiled SalinityEye program on a model of the Arduino Uno, with an EZO-EC on I2C and a DS18B20 on pin 2.
import { readFileSync } from "node:fs";
import { CPU, avrInstruction, AVRIOPort, portDConfig, PinState, AVRTimer, timer0Config, AVRUSART, usart0Config, AVRTWI, twiConfig } from "avr8js";
const HZ = 16e6;
export function uno(hexFile, w = {}) {
  const world = { waterC: 25, ec25: 12880, thermometer: true, ezo: true, k: "1.0", cal: 0, allOutputs: true, fault: "", ...w };
  const prog = new Uint8Array(0x8000);
  for (const l of readFileSync(hexFile, "utf8").split("\n")) if (l[0] === ":" && l.slice(7, 9) === "00") { const n = parseInt(l.slice(1, 3), 16), a = parseInt(l.slice(3, 7), 16); for (let i = 0; i < n; i++) prog[a + i] = parseInt(l.slice(9 + 2 * i, 11 + 2 * i), 16); }
  const cpu = new CPU(new Uint16Array(prog.buffer)); new AVRTimer(cpu, timer0Config);
  const usart = new AVRUSART(cpu, usart0Config, HZ), twi = new AVRTWI(cpu, twiConfig, HZ), port = new AVRIOPort(cpu, portDConfig);
  const us = () => cpu.cycles / 16, after = (d, f) => cpu.addClockEvent(f, d * 16); let text = ""; usart.onByteTransmit = (b) => (text += String.fromCharCode(b));
  // --- DS18B20
  const crc = (b) => { let c = 0; for (let x of b) for (let i = 0; i < 8; i++) { const m = (c ^ x) & 1; c >>= 1; if (m) c ^= 0x8c; x >>= 1; } return c; };
  const rom = [0x28, 1, 2, 3, 4, 5, 6]; rom.push(crc(rom)); const bits = (b) => b.flatMap((x) => [...Array(8)].map((_, i) => (x >> i) & 1)); const romBits = bits(rom);
  let sp = [0x50, 5, 0x4b, 0x46, 0x7f, 0xff, 0, 0x10], state = "idle", inb = [], outb = [], fell = 0, low = false, sIdx = 0, sPhase = 0, convEnd = 0, resetAt = 0;
  const line = (v) => port.setPin(2, v); line(true);
  const cmd = (c) => { if (state === "rom") { if (c === 0xf0) { state = "search"; sIdx = sPhase = 0; } else if (c === 0x55) state = "match"; else if (c === 0xcc) state = "fn"; else state = "idle"; }
    else if (state === "fn") { if (c === 0x44) { state = "conv"; convEnd = us() + 750e3; const t = Math.round(world.waterC * 16); sp[0] = t & 255; sp[1] = (t >> 8) & 255; } else if (c === 0xbe) { outb = bits([...sp, crc(sp)]); state = "send"; } else if (c === 0xb4) state = "power"; else if (c === 0x4e) state = "wsp"; else state = "idle"; } };
  const nextOut = () => state === "send" ? (outb.length ? outb.shift() : 1) : state === "conv" ? (us() >= convEnd ? 1 : 0) : state === "power" ? 1 : state === "search" && sPhase < 2 ? (sPhase++ === 0 ? romBits[sIdx] : 1 - romBits[sIdx]) : null;
  let slotOut = null;
  port.addListener(() => { const drive = port.pinState(2) === PinState.Low; if (drive === low || !world.thermometer) return; low = drive;
    if (drive) { fell = us(); slotOut = nextOut(); if (slotOut === 0) { line(false); after(35, () => line(true)); } else line(true); return; }
    const d = us() - fell; if (d > 400) { state = "rom"; inb = []; slotOut = null; after(30, () => line(false)); after(150, () => line(true)); return; }
    if (slotOut !== null) return; const b = d < 20 ? 1 : 0;
    if (state === "search") { if (b === romBits[sIdx]) { sIdx++; sPhase = 0; if (sIdx === 64) state = "fn"; } else state = "idle"; return; }
    inb.push(b); if (state === "match") { if (inb.length === 64) { state = inb.every((x, i) => x === romBits[i]) ? "fn" : "idle"; inb = []; } } else if (state === "wsp") { if (inb.length === 24) { for (let i = 0; i < 3; i++) sp[2 + i] = inb.slice(8 * i, 8 * i + 8).reduce((a, x, j) => a | (x << j), 0); state = "idle"; inb = []; } } else if (inb.length === 8) { const c = inb.reduce((a, x, i) => a | (x << i), 0); inb = []; cmd(c); } });
  // --- EZO-EC: temperature-compensated conductivity
  let buf = "", reply = [255], ready = 0, ri = 0, compC = 25; const cmds = [];
  const ezo = (c) => { cmds.push(c); let r = "", code = 1, ms = 300, m; if ((m = /^T,([\d.-]+)$/.exec(c))) compC = +m[1]; else if (c === "R") { ms = 600; const raw = world.ec25 * (1 + 0.019 * (world.waterC - 25)), ec = raw / (1 + 0.019 * (compC - 25)); r = ec >= 1e5 ? ec.toFixed(0) : String(+ec.toPrecision(4)); if (world.fault === "garbage") r = "x?1"; if (world.allOutputs) r += `,${(ec * 0.54).toFixed(0)},1.00,1.005`; }
    else if (c === "K,?") r = "?K," + world.k; else if (c === "Cal,?") r = "?CAL," + world.cal; else if (c === "Cal,dry") world.cal = 0; else if (/^Cal,(low|high),\d+$/.test(c)) { world.cal++; ms = 600; } else if (c === "O,EC,1") ; else if (c === "K,1.0") world.k = "1.0"; else code = 2; if (world.fault === "busy" && c === "R") ms = 5000; reply = [code, ...Buffer.from(r), 0]; ready = us() + ms * 1000; };
  let reading = false; twi.eventHandler = { start: () => twi.completeStart(), stop: () => { if (!reading && buf) ezo(buf); buf = ""; twi.completeStop(); }, connectToSlave: (a, wr) => { reading = !wr; ri = 0; twi.completeConnect(world.ezo && a === 100); }, writeByte: (v) => { buf += String.fromCharCode(v); twi.completeWrite(true); }, readByte: () => twi.completeRead(us() < ready ? (ri++ ? 255 : 254) : reply[ri++] ?? 255) };
  const run = (sec, until = () => false) => { const end = cpu.cycles + sec * HZ; while (cpu.cycles < end && !until()) for (let i = 0; i < 2000; i++) { avrInstruction(cpu); cpu.tick(); } };
  const queue = []; const send = (s) => { queue.push(...Buffer.from(s + "\n")); const pump = () => { if (queue.length) { if (usart.writeByte(queue[0])) queue.shift(); after(1100, pump); } }; pump(); };
  return { world, run, send, cmds, get text() { return text; }, sec: () => us() / 1e6 };
}
