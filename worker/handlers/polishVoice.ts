import path from "node:path";
import fs from "node:fs";
import { getStorage } from "../../src/lib/storage";
import { logCost, type Job } from "../../src/lib/queue";
import { polishVoice, type PolishOptions } from "../../src/lib/voicePolish";

/**
 * Job `polish_voice`: { inputKey, outputKey?, projectId?, options? }.
 * Idempotent: if the polished file already exists it is returned untouched.
 */
export async function polishVoiceJob(job: Job) {
  const p = job.payload as { inputKey: string; outputKey?: string; projectId?: string; options?: PolishOptions };
  if (!p?.inputKey) throw new Error("polish_voice: inputKey is required");
  const storage = getStorage();
  const ext = path.extname(p.inputKey);
  const outputKey = p.outputKey ?? p.inputKey.slice(0, p.inputKey.length - ext.length) + ".polished.wav";
  if (await storage.exists(outputKey)) return { outputKey, skipped: true };
  const out = storage.localPath(outputKey);
  const tmp = out.replace(/(\.\w+)$/, `.tmp-${job.id}$1`); // write then rename, so a crash never leaves a half file that looks "done"
  const r = await polishVoice(storage.localPath(p.inputKey), tmp, p.options);
  fs.renameSync(tmp, out);
  await logCost({ jobId: job.id, projectId: p.projectId, provider: "ffmpeg_voice_polish", unit: "files", quantity: 1, costUsd: 0 });
  return { outputKey, inputLufs: r.inputLufs, outputLufs: r.outputLufs };
}
