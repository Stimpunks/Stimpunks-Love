/* Tasks, the team's to-do list. Every answer needs the pass of a claimed
   username holding one of TASK_SEE's roles, or administrator; everybody else
   is told nothing. GET, with ?view=:
     list                    every task, without its description, who a task can be assigned to,
                             the reader's own saved filters, every recurring task and every template;
                             any task a recurring task owes is made first
     recur    &id=           one recurring task, its description as words and as nodes, and the tasks it made
     template &id=           one template, its description as words and as nodes, and the tasks made from it
     task     &id=           one task, its description as words and as nodes, its comments, oldest
                             first, and its activity, newest first
     inbox                   the reader's own notifications, newest first, how many are unread, and the
                             tasks of theirs due by tomorrow or overdue
     feed     &ids=          up to FEED_PAGE tasks, each whole, with its latest changes, its latest
                             comments and how many it has: one page of the Feed, whose order and
                             filters the page works out
   POST, with the same pass:
     { action: 'save', id?, espo?, notion?, name?, status?, priority?, start?, due?, body?, who?, with?, tags? }
         a new task, or a change to the one `id` names; only the fields sent change.
         espo: EspoCRM's id for a task brought over, so bringing it again changes it
         rather than making it twice; with it, t, done and by may say EspoCRM's own.
         notion: a Notion page's id, the same for a task brought from Notion, where
         by and done may be null because Notion does not say.
     { action: 'tick', id, n, text, on }             checkbox n in a task's description ticked (on) or
                                                     not; text is the words the page saw beside it
     { action: 'remove', id }                        a task deleted
     { action: 'attach', id, files: [{ id, alt? }] } pictures and files put up at /cb/tasks/file attached
                                                     to a task; alt, a picture's description
     { action: 'detach', id, f }                     picture or file f taken off a task, and deleted
     { action: 'describe', id, f, alt }              picture f's description written, changed or taken off
     { action: 'comment', id, body, files? }         a comment on a task; files: [{ id, alt? }], uploads from
                                                     /cb/tasks/file, and then body may be empty
     { action: 'comment-edit', id, c, body, files? } comment c changed, by whoever wrote it; files, when sent,
                                                     is everything it is to hold, the ones it had included
     { action: 'comment-remove', id, c }             comment c deleted, by whoever wrote it or an administrator
     { action: 'comment-tick', id, c, n, text, on }  box n in comment c, whose words were text, ticked (on) or not,
                                                     by whoever wrote it
     { action: 'comment-import', id, notion, by, t, body }
         a comment brought from a task's page in Notion: notion is its id there (32 hex), by
         the username of whoever wrote it, t when, in milliseconds; bringing it again changes it
         rather than adding it twice, and it tells nobody
     { action: 'inbox-read', ids | all: true }       the reader's notifications marked read: those ids, or all
     { action: 'preview', body, comment? }           how a description, or with comment: true a comment, will set
     { action: 'links', q }                          what [[ offers for q: tasks, topics and the office's records
                                                     the reader can open (findLinks), by POST so q is in no address
     { action: 'view-save', id?, name, address }     a saved filter: a name and the #/ or #/board
                                                     address of a list or a board, new or in place of `id`
     { action: 'view-remove', id }                   a saved filter deleted
     { action: 'recur-save', id?, espo?, name?, body?, who?, with?, tags?, priority?, repeats?, next?,
       startAfter?, dueAfter?, on? }                 a recurring task, new or changed; only the fields sent change
     { action: 'recur-remove', id }                  a recurring task deleted; the tasks it made stay
     { action: 'template-save', id?, name?, body?, who?, with?, tags?, priority?, startAfter?, dueAfter? }
                                                     a template, new or changed; only the fields sent change
     { action: 'template-remove', id }               a template deleted; the tasks made from it stay
     { action: 'snippets' }                          every snippet, by name, words and all, for ! in a box, with put:
                                                     its words with {directors}, {board}, {administrators} and {me} filled
     { action: 'snippet-save', id?, name?, body? }   a snippet, new or changed; only the fields sent change
     { action: 'snippet-remove', id }                a snippet deleted; the words it was put into stay
   A task saved with tpl, a template's id, keeps which template it was made from.
   Nothing a person types is logged. See ../cb/lib.mjs, tasks. */
import { staffReady, readPass, forumReader, mentionableRoles, rolesOf, tasksAllow, taskPeople, availabilityFor, tasksList, taskOne, saveTask, moveTasks, TASK_MOVE_MAX, tickTask, removeTask, taskViews, saveTaskView,
  attachTask, detachTask, describeTaskFile, TASK_ATTACH_MAX, TASK_COMMENT_FILES_MAX, FILE_MAX, FILE_PART, FORUM_FILE_TYPES, FORUM_ALT_MAX,
  taskInbox, readTaskInbox, taskActivity, taskFeed, FEED_PAGE, taskComments, commentTask, editTaskComment, removeTaskComment, tickTaskComment, importTaskComment, TASK_COMMENT_MAX,
  removeTaskView, taskRecurs, taskRecur, saveRecur, removeRecur, makeRecurring, taskTemplates, taskTemplate, saveTaskTemplate, removeTaskTemplate, taskSnippets, saveTaskSnippet, removeTaskSnippet, TASK_SNIPPET_NAME_MAX, TASK_SNIPPET_MAX, SNIPPET_FILL_INS, parseBrass, nameRefs, findLinks, backlinksTo,
  cleanForumBody, json, body, sameSite, TASK_STATUSES, TASK_DONE, TASK_PRIORITIES, TASK_DEFAULT_PRIORITY,
  TASK_TAGS, TASK_NAME_MAX, TASK_BODY_MAX, TASK_BOARD_HIDES, TASK_FILL_INS, TASK_VIEW_NAME_MAX, TASK_REPEATS, TASK_AFTER_MAX, TASK_COLOURS, TASK_TAG_COLOURS, TASK_STATUS_COLOURS } from '../cb/lib.mjs';

// Never for search engines, and never cached anywhere.
const QUIET = { 'x-robots-tag': 'noindex' };
const settings = { statuses: TASK_STATUSES, done: TASK_DONE, priorities: TASK_PRIORITIES, priority: TASK_DEFAULT_PRIORITY,
  tags: TASK_TAGS, nameMax: TASK_NAME_MAX, bodyMax: TASK_BODY_MAX, boardHides: TASK_BOARD_HIDES, viewNameMax: TASK_VIEW_NAME_MAX,
  repeats: Object.keys(TASK_REPEATS), afterMax: TASK_AFTER_MAX, colours: TASK_COLOURS, tagColours: TASK_TAG_COLOURS, statusColours: TASK_STATUS_COLOURS, feedPage: FEED_PAGE, moveMax: TASK_MOVE_MAX,
  commentMax: TASK_COMMENT_MAX, fillIns: TASK_FILL_INS, snippetNameMax: TASK_SNIPPET_NAME_MAX, snippetMax: TASK_SNIPPET_MAX, snippetFillIns: SNIPPET_FILL_INS,
  attachMax: TASK_ATTACH_MAX, commentFilesMax: TASK_COMMENT_FILES_MAX, fileMax: FILE_MAX, part: FILE_PART, kinds: Object.keys(FORUM_FILE_TYPES), altMax: FORUM_ALT_MAX };

/* A task a recurring task made says which, while that recurring task is there, and so does one made
   from a template. */
async function withFrom(who, t) {
  if (t && t.recur) { const r = await taskRecur(who, t.recur); t.from = r ? { id: r.id, name: r.name } : null; }
  if (t && t.tpl) { const p = await taskTemplate(who, t.tpl); t.fromTpl = p ? { id: p.id, name: p.name } : null; }
  return t;
}

export default async (req) => {
  // Sealed at rest with CB_STAFF_KEY (lib.mjs): without it, shut rather than written in the clear.
  if (!staffReady()) return json(503, { error: 'Tasks are shut just now. Nothing was read or changed.' });
  if (!sameSite(req)) return json(403, { error: 'Tasks only answer stimpunks.world.' }, QUIET);
  const who = await readPass(req);
  if (!who) return json(401, { error: 'signed off' }, QUIET);
  if (!tasksAllow(who)) {
    return json(403, forumReader(who)
      ? { error: 'Tasks are for our directors, board members and administrators.' }
      : { error: 'Tasks are for our directors, board members and administrators, on a claimed username. Claim yours under Account on the radio.', claim: true }, QUIET);
  }
  // An administrator may delete anybody's comment, so the page offers it.
  // mention: the roles a description or comment can call with an @; roles: the reader's own, so a call of one is marked.
  const me = { handle: who.handle, admin: who.roles.has('administrator'), mention: mentionableRoles(who), roles: rolesOf(who) };
  // away: the availability each of Tasks' people chose (2026-10-29), so assigning shows who is out of office.
  try { me.away = await availabilityFor(taskPeople()); } catch (e) { me.away = {}; }
  // Every answer's links to tasks, topics and the office named for this reader, last.
  const answer = async (code, b, h) => json(code, await nameRefs(b, who), h);
  const url = new URL(req.url);
  try {
    if (req.method === 'GET') {
      const view = url.searchParams.get('view') || 'list';
      if (view === 'list') {
        // Whatever a recurring task owes is made before the list is read, so nobody waits for the hour.
        try { await makeRecurring(); } catch (e) { /* the hourly run makes it */ }
        const [tasks, views, recurs, templates, inbox] = await Promise.all([tasksList(who), taskViews(who), taskRecurs(who), taskTemplates(who), taskInbox(who)]);
        return answer(200, { me, settings, people: taskPeople(), tasks, views, recurs, templates, unread: inbox.unread }, QUIET);
      }
      if (view === 'recur') {
        const r = await taskRecur(who, url.searchParams.get('id'));
        if (!r) return json(404, { error: 'That recurring task has been deleted.' }, QUIET);
        const made = (await tasksList(who)).filter((t) => t.recur === r.id);
        return answer(200, { me, settings, people: taskPeople(), recur: r, made }, QUIET);
      }
      if (view === 'template') {
        const p = await taskTemplate(who, url.searchParams.get('id'));
        if (!p) return json(404, { error: 'That template has been deleted.' }, QUIET);
        const made = (await tasksList(who)).filter((t) => t.tpl === p.id);
        return answer(200, { me, settings, people: taskPeople(), template: p, made }, QUIET);
      }
      if (view === 'task') {
        const t = await taskOne(who, url.searchParams.get('id'));
        if (t) await withFrom(who, t);
        if (!t) return json(404, { error: 'That task has been deleted.' }, QUIET);
        const [activity, comments, inbox] = await Promise.all([taskActivity(who, t.id), taskComments(who, t.id), taskInbox(who)]);
        return answer(200, { me, settings, people: taskPeople(), task: t, comments, activity, unread: inbox.unread, backlinks: await backlinksTo(who, 'task', t.id) }, QUIET);
      }
      if (view === 'inbox') return answer(200, { me, settings, inbox: await taskInbox(who) }, QUIET);
      if (view === 'feed') return answer(200, { me, settings, feed: await taskFeed(who, String(url.searchParams.get('ids') || '').split(',')) }, QUIET);
      return json(400, { error: 'Show what?' }, QUIET);
    }
    const b = (await body(req)) || {};
    if (b.action === 'preview') {
      // A comment sets as a comment does: shorter, with its [ ] drawn as boxes, as a description's are.
      const most = b.comment === true ? TASK_COMMENT_MAX : TASK_BODY_MAX;
      const text = cleanForumBody(b.body, most);
      if (!text) return json(400, { error: `Between one and ${most} characters.` }, QUIET);
      return answer(200, { blocks: parseBrass(text, { boxes: true, refs: true }) }, QUIET);
    }
    if (b.action === 'links') return answer(200, { found: await findLinks(who, typeof b.q === 'string' ? b.q : '') }, QUIET);
    // A snippet's words go into a box as they are: words, with no link in them to name.
    if (b.action === 'snippets') return answer(200, { snippets: await taskSnippets(who) }, QUIET);
    if (b.action === 'snippet-save') {
      const r = await saveTaskSnippet(who, b);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { snippet: r.snippet }, QUIET);
    }
    if (b.action === 'snippet-remove') {
      const r = await removeTaskSnippet(who, String(b.id || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, r, QUIET);
    }
    if (b.action === 'save') {
      const r = await saveTask(who, b);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { task: await withFrom(who, r.task) }, QUIET);
    }
    if (b.action === 'move') {
      const r = await moveTasks(who, b.field, b.rows);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { moved: r.moved, left: r.left }, QUIET);
    }
    if (b.action === 'tick') {
      const r = await tickTask(who, String(b.id || ''), b.n, b.text, b.on);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { task: await withFrom(who, r.task) }, QUIET);
    }
    if (b.action === 'remove') {
      const r = await removeTask(who, String(b.id || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { gone: true }, QUIET);
    }
    if (b.action === 'attach') {
      const r = await attachTask(who, String(b.id || ''), b.files);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { task: await withFrom(who, r.task) }, QUIET);
    }
    if (b.action === 'detach') {
      const r = await detachTask(who, String(b.id || ''), String(b.f || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { task: await withFrom(who, r.task) }, QUIET);
    }
    if (b.action === 'describe') {
      const r = await describeTaskFile(who, String(b.id || ''), String(b.f || ''), b.alt);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { task: await withFrom(who, r.task) }, QUIET);
    }
    if (b.action === 'comment') {
      const r = await commentTask(who, String(b.id || ''), b.body, undefined, undefined, undefined, b.files);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { comment: r.comment }, QUIET);
    }
    if (b.action === 'comment-edit') {
      const r = await editTaskComment(who, String(b.id || ''), String(b.c || ''), b.body, undefined, undefined, undefined, Array.isArray(b.files) ? b.files : undefined);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { comment: r.comment }, QUIET);
    }
    if (b.action === 'comment-tick') {
      const r = await tickTaskComment(who, String(b.id || ''), String(b.c || ''), b.n, b.text, b.on);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { comment: r.comment }, QUIET);
    }
    if (b.action === 'comment-remove') {
      const r = await removeTaskComment(who, String(b.id || ''), String(b.c || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { gone: true }, QUIET);
    }
    if (b.action === 'comment-import') {
      const r = await importTaskComment(who, b);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { comment: r.comment, made: r.made }, QUIET);
    }
    if (b.action === 'inbox-read') {
      const r = await readTaskInbox(who, b.all === true ? 'all' : b.ids);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { unread: r.unread }, QUIET);
    }
    if (b.action === 'view-save') {
      const r = await saveTaskView(who, b);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { views: r.views }, QUIET);
    }
    if (b.action === 'view-remove') {
      const r = await removeTaskView(who, String(b.id || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { views: r.views }, QUIET);
    }
    if (b.action === 'recur-save') {
      const r = await saveRecur(who, b);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { recur: r.recur }, QUIET);
    }
    if (b.action === 'recur-remove') {
      const r = await removeRecur(who, String(b.id || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { gone: true }, QUIET);
    }
    if (b.action === 'template-save') {
      const r = await saveTaskTemplate(who, b);
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { template: r.template }, QUIET);
    }
    if (b.action === 'template-remove') {
      const r = await removeTaskTemplate(who, String(b.id || ''));
      return r.error ? json(400, { error: r.error }, QUIET) : answer(200, { gone: true }, QUIET);
    }
    return json(400, { error: 'Do what with it?' }, QUIET);
  } catch (e) {
    return json(503, { error: 'Tasks are busy just now. Look again in a moment before trying again.' }, QUIET);
  }
};

/* Netlify counts the requests per address and never tells us the address. */
export const config = {
  path: '/cb/tasks',
  method: ['GET', 'POST'],
  rateLimit: { windowLimit: 240, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};
