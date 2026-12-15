// A TikTok profile with DataForTok's official TypeScript/JavaScript client (Node 20.3+, no dependencies).
//
// The client is not on npm yet: datafortok.com serves it, and the address changes with each
// version, so copy the current one from https://datafortok.com/docs/typescript-client.
//
//   npm install https://datafortok.com/downloads/datafortok-client-0.4.0.tgz
//   export DATAFORTOK_API_KEY=sk_live_...        # or a free sk_test_... key for sample data
//   node official-client.mjs tiktok

import { DataForTok, DataForTokError, JobFailedError } from "@datafortok/client";

const username = process.argv[2] ?? "tiktok";
const api = new DataForTok({
  apiKey: process.env.DATAFORTOK_API_KEY,
  baseUrl: process.env.DATAFORTOK_BASE_URL ?? "https://api.datafortok.com",
});

try {
  // Creates the job, waits for it (the API waits first, then the client polls) and retries
  // 429/5xx with the same Idempotency-Key, so a retry is never charged twice.
  const job = await api.run("tiktokProfile", { username });
  if (job.unavailable) {
    // not_found or private: a finished lookup, charged as one result
    console.log(`@${username}: ${job.unavailable.reason}`);
  } else {
    const p = job.results[0];
    console.log(`@${p.username}: ${p.followers.toLocaleString()} followers, ${p.likes.toLocaleString()} likes, ${p.videos} videos`);
    console.log(`credits left: ${(await api.getAccount()).creditsAvailable.toLocaleString()}`);
  }
} catch (error) {
  if (error instanceof JobFailedError) console.error(`job failed (${error.code}): ${error.message}`); // free
  else if (error instanceof DataForTokError) console.error(`API error ${error.status} ${error.code}: ${error.message}`);
  else throw error;
  process.exitCode = 1;
}
