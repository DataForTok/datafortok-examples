// Look up public TikTok profiles.
//
//   export DATAFORTOK_API_KEY=sk_live_...   # or a free sk_test_... key for sample data
//   node get-profile.mjs tiktok @SomeCreator https://www.tiktok.com/@another
//
// Cost: one result per profile (4 credits). A username that does not exist succeeds with no
// result and unavailable.reason "not_found", charged as one result.

import { DataForTok, DataForTokError, firstResult } from "./datafortok.mjs";

const usernames = process.argv.slice(2);
if (usernames.length === 0) {
  console.error("usage: node get-profile.mjs <username|@handle|profile URL>...");
  process.exit(2);
}

const api = new DataForTok();
for (const username of usernames) {
  try {
    const job = await api.profile(username);
    const profile = firstResult(job);
    if (!profile) {
      console.log(`${username}: no data (${job.unavailable.reason})`);
      continue;
    }
    console.log(
      `@${profile.username}: ${profile.followers.toLocaleString("en")} followers, ` +
        `${profile.likes.toLocaleString("en")} likes, ${profile.videos.toLocaleString("en")} videos` +
        (profile.private ? " (private)" : "") +
        `  [charged ${job.creditsCharged} credits]`,
    );
  } catch (error) {
    if (!(error instanceof DataForTokError)) throw error;
    console.error(`${username}: refused (${error.message})`);
    if (["unauthenticated", "insufficient_credits", "api_key_cap_reached"].includes(error.code)) process.exit(1);
  }
}
