/* What a channel says it is for, under its name on the chat page, changed by a
   moderator (Ryan's ask, 2026-12-26). A base pass, POST:
     { action: 'look' }               every changed description this pass may read
     { action: 'set', room, text }    say this in place of the room's own words
     { action: 'clear', room }        the room's own words again
   Every radio is told them with /cb/rooms, once a page. Nothing is logged.
   See ../cb/lib.mjs, what a channel says it is for. */
import { readPass, channelAbouts, setChannelAbout, json, body, sameSite } from '../cb/lib.mjs';

const QUIET = { 'x-robots-tag': 'noindex', 'cache-control': 'no-store' };

export default async (req) => {
  if (!sameSite(req)) return json(403, { error: 'The CB only answers stimpunks.world.' }, QUIET);
  const who = await readPass(req);
  if (!who) return json(401, { error: 'signed off' }, QUIET);
  if (who.role !== 'base') return json(403, { error: 'Only a moderator can change what a channel says it is for.' }, QUIET);
  const b = (await body(req)) || {};
  try {
    if (b.action === 'look') return json(200, { abouts: await channelAbouts(who) }, QUIET);
    if (b.action !== 'set' && b.action !== 'clear') return json(400, { error: 'Do what with it?' }, QUIET);
    const r = await setChannelAbout(who, b.room, b.action === 'clear' ? null : String(b.text == null ? '' : b.text));
    return json(r.error ? 400 : 200, r, QUIET);
  } catch (e) {
    return json(503, { error: 'The channels are busy just now. Nothing was changed. Try again in a moment.' }, QUIET);
  }
};

/* Netlify counts the requests per address and never tells us the address. */
export const config = {
  path: '/cb/channel-about',
  method: 'POST',
  rateLimit: { windowLimit: 60, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};
