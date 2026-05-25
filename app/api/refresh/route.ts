import { revalidateTag } from "next/cache";
import { NextRequest, NextResponse } from "next/server";
import { SBDB_CACHE_TAG } from "@/lib/sbdb";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const auth = req.headers.get("authorization");
  const expected = process.env.CRON_SECRET;
  const triggeredBy = expected && auth === `Bearer ${expected}` ? "cron" : "manual";

  revalidateTag(SBDB_CACHE_TAG);

  return NextResponse.json({
    revalidated: true,
    tag: SBDB_CACHE_TAG,
    triggered_by: triggeredBy,
    at: new Date().toISOString(),
  });
}
