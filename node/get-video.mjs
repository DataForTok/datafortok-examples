// Get a public TikTok video's stats, caption, author, sound and hashtags.
//
//   export DATAFORTOK_API_KEY=sk_live_...
//   node get-video.mjs https://www.tiktok.com/@user/video/1234567890123456789 [--json]
//
// Counts are rounded by TikTok once large. Media URLs (cover, play, download) expire about
// 48 hours after the scrape.

import { DataForTok, DataForTokError, firstResult } from "./datafortok.mjs";

const args = process.argv.slice(2);
const asJson = args.includes("--json");
const urls = args.filter((arg) => arg !== "--json");
if (urls.length === 0) {
  console.error("usage: node get-video.mjs <video URL|short link|id>... [--json]");
  process.exit(2);
}

const api = new DataForTok();
for (const url of urls) {
  try {
    const job = await api.video(url);
    const video = firstResult(job);
    if (!video) {
      console.log(`${url}: no data (${job.unavailable.reason})`);
      continue;
    }
    if (asJson) {
      console.log(JSON.stringify(video, null, 2));
      continue;
    }
    const s = video.stats;
    console.log(`${video.url}  (${video.type}, posted ${video.createdAt})`);
    console.log(`  by @${video.author.username}: ${JSON.stringify(video.description.slice(0, 80))}`);
    console.log(
      `  plays ${s.plays.toLocaleString("en")} | likes ${s.likes.toLocaleString("en")} | comments ${s.comments.toLocaleString("en")}` +
        ` | shares ${s.shares.toLocaleString("en")} | saves ${s.saves.toLocaleString("en")}`,
    );
    if (video.hashtags.length) console.log(`  hashtags: ${video.hashtags.map((tag) => `#${tag}`).join(" ")}`);
  } catch (error) {
    if (!(error instanceof DataForTokError)) throw error;
    console.error(`${url}: refused (${error.message})`);
  }
}
