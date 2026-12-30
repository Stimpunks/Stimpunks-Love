/* The radio's Inbox, after Discord's (a request from our community,
   2026-10-29): its Mentions, Replies to you, Bookmarks and Reminders, for a claimed username.
   Unreads is /cb/unread's. A POST with a pass:
     { view: 'mentions' }              { channel, forum }: where you have been
                                       @mentioned, worked out now, kept nowhere
     { view: 'replies' }               { replies }: messages answering yours,
                                       worked out now, kept nowhere
     { view: 'unread', rooms, all }    { channels }: what is new on up to
                                       UNREAD_ROOMS channels, in full, or
                                       further back with all (unreadIn). The
                                       names are kept nowhere
     {} or { view: 'saved' }           { saved, remind }: your bookmarks and
                                       reminders, each read off its channel now
     { save: { room, id }, on }        bookmark a message, or take it off (on
                                       true or false; neither turns it over)
     { remind: { room, id }, due }     remind me about a message at due
     { done: r }                       a reminder done with, or taken back
     { view: 'files', mine }           { files }: pictures and files in the
                                       forums you can read, yours alone if mine
     { view: 'todos' }                 { todos }: your to-dos
     { todo: { text } | { room, msg } }          a new one
     { todo: { id, text } | { id, done } }       its words, or ticked or not
     { todo: { id, due } }             remind me about it
     { todo: { id, gone: true } | { cleared: true } }   delete it, or every ticked one
   room is a room's tag, or world. See the Inbox in ../cb/lib.mjs. */
import { readPass, forumReader, inboxMentions, inboxReplies, unreadIn, inboxSaved, listTodos, addTodo, setTodo, dropTodos, remindTodo, forumFiles, TODO_MAX, TODO_KEEP, bookmark, remindMe, reminderDone, WORLD_CALL, json, body, sameSite } from '../cb/lib.mjs';

// Every answer asks search engines not to index or archive it.
const NOINDEX = { 'x-robots-tag': 'noindex, nofollow, noarchive' };
const SAID = {
  which: 'That message is not on a channel you can hear.',
  gone: 'That message is no longer on the channel.',
  full: 'Your Inbox is full: take off a bookmark or a reminder you are done with first.',
  shut: 'To-dos are switched off just now.',
  long: `A to-do is at most ${TODO_MAX} characters.`,
  empty: 'Write something first.',
  todos: `That is ${TODO_KEEP} to-dos, the most one list holds. Clear the ticked ones, under Done, first.`,
  todo: 'That to-do is not there any more.',
  when: 'A reminder has to be in the future, and within a year.',
};

export default async (req) => {
  if (!sameSite(req)) return json(403, { error: 'This radio only answers stimpunks.world.' });
  const who = await readPass(req);
  if (!who) return json(401, { error: 'signed off' });
  if (!forumReader(who)) return json(403, { error: 'The Inbox is for a claimed username: claim yours under Account on this radio.' }, NOINDEX);
  const b = (await body(req)) || {};
  const room = (w) => (w && w.room === 'world' ? WORLD_CALL : w && w.room);
  try {
    let r;
    if (b.save) r = await bookmark(who, room(b.save), b.save.id, typeof b.on === 'boolean' ? b.on : undefined);
    else if (b.remind) r = await remindMe(who, room(b.remind), b.remind.id, b.due);
    else if (b.done !== undefined) r = await reminderDone(who, b.done);
    else if (b.todo && typeof b.todo === 'object') {
      const t = b.todo;
      if (t.cleared === true) r = await dropTodos(who, null);
      else if (t.id === undefined) r = await addTodo(who, { text: t.text, room: room(t), msg: t.msg });
      else if (t.gone === true) r = await dropTodos(who, String(t.id));
      else if (t.due !== undefined) r = await remindTodo(who, String(t.id), t.due);
      else r = await setTodo(who, String(t.id), t);
    } else if (b.view === 'todos') r = await listTodos(who);
    else if (b.view === 'files') r = { files: await forumFiles(who, b.mine === true) };
    else if (b.view === 'mentions') r = await inboxMentions(who);
    else if (b.view === 'unread') r = await unreadIn(who, b.rooms, b.all === true);
    else if (b.view === 'replies') r = await inboxReplies(who);
    else r = await inboxSaved(who);
    if (r && r.error) return json(r.error === 'full' || r.error === 'todos' ? 409 : r.error === 'shut' ? 503 : 400, { error: SAID[r.error] || 'Which message?' }, NOINDEX);
    return json(200, r, NOINDEX);
  } catch (e) {
    return json(503, { error: 'busy' }, NOINDEX);
  }
};

/* Netlify counts the tries per address and never tells us the address. */
export const config = {
  path: '/cb/inbox',
  method: 'POST',
  rateLimit: { windowLimit: 60, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};
