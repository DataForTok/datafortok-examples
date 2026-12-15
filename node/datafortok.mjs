// A small DataForTok client with no dependencies (Node 20.3+, uses the built-in fetch).
// Docs: https://datafortok.com/docs
//
// It posts a job with ?wait=true, polls GET /v1/jobs/{id} when the job outlives the wait (202),
// sends an Idempotency-Key so retries never create a second job, and throws DataForTokError
// with the API's error code. The official client is `@datafortok/client` (see official-client.mjs
// and https://datafortok.com/docs/typescript-client); this file is the no-install alternative.

import { randomUUID } from "node:crypto";

const API_BASE = process.env.DATAFORTOK_BASE_URL ?? "https://api.datafortok.com";
const MAX_SYNC_WAIT_SECONDS = 60;
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export class DataForTokError extends Error {
  constructor(status, code, message, details) {
    super(`${code}: ${message}`);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

async function errorFrom(response) {
  let error = {};
  try {
    error = (await response.json()).error ?? {};
  } catch {
    // not JSON
  }
  return new DataForTokError(
    response.status,
    error.code ?? `http_${response.status}`,
    error.message ?? response.statusText,
    error.details,
  );
}

export class DataForTok {
  constructor({ apiKey = process.env.DATAFORTOK_API_KEY, baseUrl = API_BASE } = {}) {
    if (!apiKey) {
      throw new Error(
        "Set DATAFORTOK_API_KEY. Get a key at https://datafortok.com/dashboard/keys (sk_test_ keys are free and return sample data).",
      );
    }
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.headers = { Authorization: `Bearer ${apiKey}` };
  }

  /** One public TikTok profile: `name`, `@Name` or a profile URL. */
  profile(username) {
    return this.run("tiktok/profile", { username });
  }

  /** One public TikTok video or photo post by URL, short link or numeric id. */
  video(url) {
    return this.run("tiktok/video", { url });
  }

  async run(endpoint, body, { pollEveryMs = 2000, giveUpAfterMs = 300_000 } = {}) {
    const idempotencyKey = randomUUID();
    let response;
    for (let attempt = 0; attempt < 4; attempt++) {
      response = await fetch(`${this.baseUrl}/v1/${endpoint}?wait=true`, {
        method: "POST",
        headers: { ...this.headers, "Content-Type": "application/json", "Idempotency-Key": idempotencyKey },
        body: JSON.stringify(body),
        signal: AbortSignal.timeout((MAX_SYNC_WAIT_SECONDS + 10) * 1000),
      });
      if (response.status !== 429 || attempt === 3) break;
      await sleep(Number(response.headers.get("Retry-After") ?? 5) * 1000);
    }

    let job;
    if (response.status === 200) job = await response.json();
    else if (response.status === 202) job = await this.waitForJob((await response.json()).id, pollEveryMs, giveUpAfterMs);
    else throw await errorFrom(response);

    if (job.status === "failed") {
      throw new DataForTokError(null, job.error?.code ?? "failed", job.error?.message ?? "job failed");
    }
    return job;
  }

  async getJob(id) {
    const response = await fetch(`${this.baseUrl}/v1/jobs/${id}`, { headers: this.headers });
    if (!response.ok) throw await errorFrom(response);
    return response.json();
  }

  async waitForJob(id, pollEveryMs = 2000, giveUpAfterMs = 300_000) {
    const deadline = Date.now() + giveUpAfterMs;
    for (;;) {
      const job = await this.getJob(id);
      if (job.status === "succeeded" || job.status === "failed") return job;
      if (Date.now() > deadline) throw new Error(`job ${id} still ${job.status}; fetch it later with getJob()`);
      await sleep(pollEveryMs);
    }
  }

  /** Credit balance and limits. Free. */
  async account() {
    const response = await fetch(`${this.baseUrl}/v1/account`, { headers: this.headers });
    if (!response.ok) throw await errorFrom(response);
    return response.json();
  }
}

/**
 * The single result of a profile or video job, or null when TikTok had no data. "No data" is
 * not an error: the job succeeds with no results and `unavailable` set (charged as one result).
 */
export function firstResult(job) {
  return job.results?.[0] ?? null;
}
