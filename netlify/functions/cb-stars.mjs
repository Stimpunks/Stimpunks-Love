/* Starred, on the chat page (a request from our community, and Ryan's go,
   2026-12-31): the channels, conversations and groups somebody keeps at the
   top of their list. POST, so nobody a star names is in an address:

     {}                                 { stars }: yours, in your order
     { star: { ch } | { with }, on }    one on or off
     { order: [{ ch } | { with }, …] }  the ones there are, in this order

   Every answer is the whole list. readStars, setStar and orderStars in
   ../cb/lib.mjs have the rules, and privacy.html#starred says what is kept. */
import { readPass, readStars, setStar, orderStars, forumReader, STAR_KEEP, json, body, sameSite } from '../cb/lib.mjs';

const NOINDEX = { 'x-robots-tag': 'noindex' };
const SAID = {
  which: 'That could not be starred. Nothing changed.',
  full: `That is ${STAR_KEEP} starred, the most one list holds. Unstar something first.`,
  shut: 'Starred is shut just now. Nothing changed.',
};

export default async (req) => {
  if (!sameSite(req)) return json(403, { error: 'The CB only answers stimpunks.world.' });
  const who = await readPass(req);
  if (!who) return json(401, { error: 'signed off' });
  if (!forumReader(who)) return json(403, { error: 'Starred is for a claimed username.' }, NOINDEX);
  const b = (await body(req)) || {};
  try {
    const r = b.star && typeof b.star === 'object' && typeof b.on === 'boolean' ? await setStar(who, b.star, b.on)
      : b.order !== undefined ? await orderStars(who, b.order)
      : await readStars(who);
    if (r.error) return json(r.error === 'full' ? 409 : r.error === 'shut' ? 503 : 400, { error: SAID[r.error] || SAID.which }, NOINDEX);
    return json(200, r, NOINDEX);
  } catch (e) {
    return json(503, { error: 'That did not work just now. Nothing changed.' }, NOINDEX);
  }
};

/* Netlify counts the requests per address and never tells us the address. */
export const config = {
  path: '/cb/stars',
  method: ['POST'],
  rateLimit: { windowLimit: 60, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};
