import { describe, it, expect, beforeAll, afterAll } from "vitest";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { run, probeDuration } from "../src/lib/media";
import { polishVoice, polishChain } from "../src/lib/voicePolish";

let tmp: string, raw: string;
beforeAll(async () => {
  tmp = fs.mkdtempSync(path.join(os.tmpdir(), "vp-"));
  raw = path.join(tmp, "raw.wav");
  // quiet "voice" (220 Hz + harmonics) with low rumble and hiss, like an untreated room
  await run("ffmpeg", ["-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=220:d=4", "-f", "lavfi", "-i", "sine=f=40:d=4", "-f", "lavfi", "-i", "anoisesrc=d=4:c=white:a=0.01",
    "-filter_complex", "[0]volume=0.08[v];[1]volume=0.05[r];[v][r][2]amix=inputs=3:normalize=0", raw]);
});
afterAll(() => fs.rmSync(tmp, { recursive: true, force: true }));

describe("voice polish", () => {
  it("builds the chain in order and can disable denoise", () => {
    const c = polishChain();
    expect(c.indexOf("afftdn")).toBeLessThan(c.indexOf("highpass"));
    expect(c.indexOf("acompressor")).toBeLessThan(c.indexOf("deesser"));
    expect(polishChain({ denoise: 0 })).not.toContain("afftdn");
  });
  it("normalizes a quiet take to about -16 LUFS without changing its length", async () => {
    const out = path.join(tmp, "out.wav");
    const r = await polishVoice(raw, out);
    expect(r.inputLufs).toBeLessThan(-20);
    expect(Math.abs(r.outputLufs - -16)).toBeLessThan(1.5);
    expect(Math.abs((await probeDuration(out)) - 4)).toBeLessThan(0.1);
    expect(r.costUsd).toBe(0);
  });
});
