/* The desk's dashboard (desk.html): what is waiting for a moderator, who is
   timed out or banned now, how many usernames there are, the notice and the
   invites about to stop (deskSummary in lib.mjs). Only a base pass, and it only
   reads: every tool on the desk has a function of its own. It never answers
   with the words of a call or a report. */
import { readPass, deskSummary, json, sameSite } from '../cb/lib.mjs';

const NOINDEX = { 'x-robots-tag': 'noindex, nofollow, noarchive' };

export default async (req) => {
  if (!sameSite(req)) return json(403, { error: 'The desk only answers stimpunks.world.' });
  const who = await readPass(req);
  if (!who) return json(401, { error: 'signed off' });
  if (who.role !== 'base') return json(403, { error: 'The desk is for moderators signed on as the base.' });
  try {
    return json(200, await deskSummary(who), NOINDEX);
  } catch (e) {
    return json(503, { error: 'The desk could not be read just now. Try again in a moment.' });
  }
};

export const config = {
  path: '/cb/desk',
  method: 'POST',
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};
