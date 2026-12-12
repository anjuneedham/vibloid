import { run } from "./media";

/**
 * "Voice polish": makes a home-recorded voiceover (e.g. Blue Yeti in a normal room) sound closer to a studio read.
 * Chain, in order: light noise reduction -> 80 Hz high-pass (rumble) -> cut mud ~300 Hz -> lift clarity ~4 kHz
 * -> 3:1 compression -> de-ess -> two-pass loudness normalization (default -16 LUFS, the render mix target).
 * Pure FFmpeg, no paid provider, so it costs $0.
 */
export type PolishOptions = {
  lufs?: number;      // integrated loudness target
  tp?: number;        // true-peak ceiling, dBTP
  denoise?: number;   // afftdn noise reduction in dB (0 disables); keep light or the voice gets watery
  highpassHz?: number;
  mudCutDb?: number;  // negative = cut around 300 Hz
  presenceDb?: number; // positive = boost around 4 kHz
};

export function polishChain(o: PolishOptions = {}): string {
  const dn = o.denoise ?? 12;
  return [
    dn > 0 ? `afftdn=nr=${dn}:nf=-40:tn=1` : "",
    `highpass=f=${o.highpassHz ?? 80}:poles=2`,
    `equalizer=f=300:t=q:w=1.2:g=${o.mudCutDb ?? -3}`,
    `equalizer=f=4000:t=q:w=1.0:g=${o.presenceDb ?? 2.5}`,
    "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2",
    "deesser=i=0.4:m=0.5:f=0.5:s=o",
  ].filter(Boolean).join(",");
}

export type PolishResult = { outPath: string; inputLufs: number; outputLufs: number; costUsd: 0 };

/** Polish `input` into `output` (wav/mp3/m4a by extension; 48 kHz mono-safe stereo). */
export async function polishVoice(input: string, output: string, o: PolishOptions = {}): Promise<PolishResult> {
  const lufs = o.lufs ?? -16, tp = o.tp ?? -1.5;
  const chain = polishChain(o);
  // pass 1: measure loudness after the tone chain
  const m = await run("ffmpeg", ["-hide_banner", "-nostats", "-i", input, "-af", `${chain},loudnorm=I=${lufs}:TP=${tp}:LRA=11:print_format=json`, "-f", "null", "-"]);
  const j = JSON.parse(m.stderr.slice(m.stderr.lastIndexOf("{"), m.stderr.lastIndexOf("}") + 1));
  // pass 2: apply with measured values (linear, no pumping)
  const ln = `loudnorm=I=${lufs}:TP=${tp}:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`;
  await run("ffmpeg", ["-y", "-v", "error", "-i", input, "-af", `${chain},${ln}`, "-ar", "48000", output]);
  const chk = await run("ffmpeg", ["-hide_banner", "-nostats", "-i", output, "-af", "ebur128", "-f", "null", "-"]);
  const outI = chk.stderr.match(/I:\s+(-?[\d.]+) LUFS\s*\n\s*Threshold/);
  return { outPath: output, inputLufs: +j.input_i, outputLufs: outI ? +outI[1] : NaN, costUsd: 0 };
}
