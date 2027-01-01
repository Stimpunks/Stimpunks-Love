/* The CB's notifications (Ryan, 2026-10-18): the one service worker on this
   street. The radio registers it only when somebody presses Notify me on this
   device, and it does two things and nothing else: shows a notification when
   the street sends one, and opens the room it is about when it is pressed.

   IT HAS NO FETCH HANDLER, ON PURPOSE. It never sees a page, a request or a
   cache, so it cannot change what any room serves or keep a copy of one;
   tools/check-push.py refuses a fetch listener, a cache and storage here.

   What a notification says is worked out here from what the street sent:
   who, where, why, and the words if this device asked for them. A room's
   name comes from the street's own list, /cb-rooms.json, the radio's; the
   address it opens is a path on this site and nothing else, a post in the
   forums (Ryan, 2026-10-18: an @mention there tells the devices that asked),
   or the street with #cb=props, where the radio opens Profile at Your props
   (props given to you, the same evening), or the chat page with #cb=messages,
   where it opens Direct messages (a direct message, the same evening; the
   chat page since 2026-10-28, as a message opens its channel there), or a task in Tasks,
   or Tasks' Notifications when the task has been deleted (2026-10-21). A
   forum category's room (forum-coping) is in no public list, so the street
   sends its name and its address with it, and the address is a category's in
   the forums and nothing else (2026-10-21). An event (2026-10-23) opens the
   chat page at Events, on that event, which is the one place every event a
   pass can see is listed. */
'use strict';

var ROOMS = null;
function rooms() {
  if (ROOMS) return Promise.resolve(ROOMS);
  return fetch('/cb-rooms.json', { credentials: 'omit' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) { ROOMS = (d && d.rooms) || []; return ROOMS; })
    .catch(function () { return []; });
}
/* notice-words:begin
   HOW EACH NOTIFICATION IS SAID, in a factory that takes how to get the
   street's list of rooms. It is in cb.js character for character, so Your
   page (you.html) says each past notification the way the notification said
   it; tools/check-notices.py refuses the two apart. Change both. */
function noticeWords(rooms) {
  function placeOf(list, tag) {
    for (var i = 0; i < list.length; i++) if (list[i].tag === tag) return list[i];
    return null;
  }
  function safePath(p) {
    if (typeof p !== 'string') return '/';
    if (/^\/(?:[a-z0-9]+(?:-[a-z0-9]+)*\.html)?(?:#cb=(?:props|messages|todos))?$/.test(p)) return p;
    if (/^\/tasks\.html#\/(?:t\/k[A-Za-z0-9_-]{12}(?:\/c\/m[A-Za-z0-9_-]{12})?|inbox)$/.test(p)) return p;
    if (/^\/office\.html#\/(?:(?:c|g|k|mailings|templates)\/[cgknt][A-Za-z0-9_-]{12}|m\/[0-9a-f]{8,32})(?:\/c\/m[A-Za-z0-9_-]{12})?$/.test(p)) return p;
    if (/^\/forum\.html#\/c\/[a-z0-9]+(?:-[a-z0-9]+)*$/.test(p)) return p;
    if (p === '/desk.html#/reports') return p;
    if (/^\/chat\.html#events(?:\/e[A-Za-z0-9_-]{12})?$/.test(p)) return p;
    if (/^\/chat\.html#[a-z0-9]+(?:-[a-z0-9]+)*$/.test(p)) return p;
    if (/^\/chat\.html#[a-z0-9]+(?:-[a-z0-9]+)*\/m\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(p)) return p;
    if (/^\/sandbox\.html#suggestion-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(p)) return p;
    return /^\/forum\.html#\/t\/t[A-Za-z0-9_-]{12}(?:\/p[A-Za-z0-9_-]{11})?$/.test(p) ? p : '/';
  }
  // A forum category's room, as the street named it in the notification.
  function forumPlace(d, tag) {
    var p = d.place;
    if (!/^forum-[a-z0-9]+(?:-[a-z0-9]+)*$/.test(tag) || !p || typeof p.name !== 'string' || typeof p.path !== 'string') return null;
    var path = safePath(p.path);
    return path === '/' ? null : { name: p.name.slice(0, 120), path: path };
  }

  /* A task's notification, in the words Tasks' own list uses. */
  function taskSays(d) {
    var by = d.handle ? String(d.handle).slice(0, 40) : '';
    if (d.did === 'office') {
      // A comment in the office: what it is on, never its name, which is sealed.
      var what = { contact: 'a contact', grant: 'a grant request', 'case': 'a case', mailing: 'a mailing', template: 'a template', email: 'an email' }[d.what] || 'something';
      var at = { contact: 'c', grant: 'g', 'case': 'k', mailing: 'mailings', template: 'templates', email: 'm' }[d.what];
      // An email's comments go by email- and its Gmail id, and its page by the Gmail id alone.
      var rec = typeof d.rec !== 'string' ? '' : d.what === 'email' ? ((/^email-([0-9a-f]{8,32})$/.exec(d.rec) || [])[1] || '')
        : /^[cgknt][A-Za-z0-9_-]{12}$/.test(d.rec) ? d.rec : '';
      var on = rec && typeof d.comment === 'string' && /^m[A-Za-z0-9_-]{12}$/.test(d.comment) ? '/c/' + d.comment : '';
      return { title: by + (d.why === 'mentioned' ? ' mentioned you in a comment on ' : d.why === 'commented' ? ' also commented on ' : ' commented on ') + what + ' in the office',
        body: 'Open it in the office.', url: safePath(rec && at ? '/office.html#/' + at + '/' + rec + on : '/tasks.html#/inbox'), tag: 'cb-office-' + (rec || 'gone') };
    }
    var name = typeof d.name === 'string' && d.name ? '“' + d.name + '”' : '';
    // Several moved at once (2027-01-01): how many, told once.
    var several = (d.n > 0 && d.n < 1000 ? Math.floor(d.n) : 'several') + ' tasks';
    var title = d.did === 'recurred' ? (d.why === 'assigned' ? 'A recurring task came round for you' : 'A recurring task came round')
      : d.did === 'formed' ? (d.why === 'assigned' ? 'A form made a task for you' : 'A form made a task')
      : d.did === 'moved' ? by + (d.why === 'assigned' ? ' assigned you ' + several : d.why === 'removed' ? ' took you off ' + several : ' moved ' + several + ' of yours')
      : d.why === 'assigned' ? by + ' assigned you a task'
      : d.why === 'added' ? by + ' put you on a task'
      : d.why === 'removed' ? by + ' took you off a task'
      : d.why === 'mentioned' ? by + (d.did === 'commented' ? ' mentioned you in a comment on a task' : ' mentioned you in a task')
      : d.did === 'commented' ? by + (d.why === 'commented' ? ' also commented on a task' : ' commented on a task')
      : d.did === 'made' ? by + ' made a task'
      : d.did === 'deleted' ? by + ' deleted a task'
      : d.did === 'ticked' ? by + ' ticked a box on a task' : by + ' changed a task';
    var body = name ? name + (d.box ? ': “' + d.box + '”' : '') : 'Open Notifications in Tasks to see ' + (d.did === 'moved' ? 'them.' : 'it.');
    var task = typeof d.task === 'string' && /^k[A-Za-z0-9_-]{12}$/.test(d.task) ? d.task : '';
    // A comment opens on itself.
    var said = task && typeof d.comment === 'string' && /^m[A-Za-z0-9_-]{12}$/.test(d.comment) ? '/c/' + d.comment : '';
    return { title: title, body: body, url: safePath(task ? '/tasks.html#/t/' + task + said : '/tasks.html#/inbox'), tag: 'cb-task-' + (task || 'gone') };
  }

  /* An event's notification: starting, for somebody who said they are
     interested, or new, for somebody who follows where it is. Its title only if
     the street sent it (the words switch), its place by the street's own list,
     and when, in this device's own clock. Never who else is interested. */
  function eventSays(d, list) {
    var tag = typeof d.room === 'string' ? d.room : '';
    var place = tag && tag !== 'world' ? placeOf(list, tag) || forumPlace(d, tag) : null;
    var where = tag === 'world' ? 'on World' : place ? 'in ' + place.name : tag ? 'in #' + tag : 'on the CB';
    var title = typeof d.title === 'string' && d.title ? '\u201c' + d.title.slice(0, 180) + '\u201d' : '';
    var at = typeof d.at === 'number' ? new Date(d.at) : null;
    var when = at && !isNaN(at) ? at.toLocaleString(undefined, { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }) : '';
    var id = typeof d.id === 'string' && /^e[A-Za-z0-9_-]{12}$/.test(d.id) ? d.id : '';
    var url = safePath('/chat.html#events' + (id ? '/' + id : ''));
    if (d.why === 'new') {
      var by = String(d.handle || 'Somebody').slice(0, 40);
      var bits = [];
      if (title) bits.push(title);
      if (when) bits.push((title ? 'first on ' : 'First on ') + when);
      return { title: by + ' scheduled an event ' + where, body: (bits.length ? bits.join(', ') + '. ' : '') + 'Open Events on the CB to see it.',
        url: url, tag: 'cb-event-' + (id || 'new') };
    }
    return { title: (title ? title + ' is starting ' : 'An event you are interested in is starting ') + where,
      body: (when ? 'On ' + when + '. ' : '') + 'Open Events on the CB to go to it.', url: url, tag: 'cb-event-' + (id || 'start') };
  }

  /* Who a mention named: you, or a role you hold (Ryan's ask, 2026-10-23:
     @moderator, @director, @board and @administrator), by the role's own word. */
  function called(d) {
    return ['administrator', 'board', 'director', 'moderator'].indexOf(d.as) >= 0 ? '@' + d.as : 'you';
  }

  /* Something new in the suggestion box (2026-10-25): for a moderator, a
     suggestion dropped in or a reply from whoever asked; for whoever asked, a
     moderator's reply, and whether it marked the suggestion. Its title and
     words only if the device wants the words. Pressing it opens the box on it. */
  function suggestionSays(d) {
    var by = String(d.handle || 'Somebody').slice(0, 40);
    var title = typeof d.title === 'string' && d.title ? '\u201c' + d.title.slice(0, 180) + '\u201d' : '';
    var did = d.made ? ' dropped a suggestion in the box'
      : d.mark === 'done' ? ' marked your suggestion done'
      : d.mark === 'denied' ? ' marked your suggestion not doing'
      : d.mark === 'open' ? ' opened your suggestion again'
      : d.to === 'mods' ? ' replied to their suggestion' : ' replied to your suggestion';
    var id = typeof d.id === 'string' ? d.id : '';
    return { title: by + did, body: title ? title + (d.text ? ': ' + d.text : '') : 'Open the suggestion box in The Sandbox to see it.',
      url: safePath('/sandbox.html#suggestion-' + id), tag: 'cb-suggestion-' + (id || 'box') };
  }

  function say(d) {
    if (!d || typeof d !== 'object') return Promise.resolve(null);
    if (d.kind === 'suggestion') return Promise.resolve(suggestionSays(d));
    // A report is waiting, for a moderator, and nothing about it (2026-12-31).
    if (d.kind === 'report') return Promise.resolve({ title: 'A reported message is waiting', body: 'Open the desk to see it.', url: safePath('/desk.html#/reports'), tag: 'cb-report' });
    if (d.kind === 'forum') {
      var by = String(d.handle || 'Somebody').slice(0, 40);
      var cat = typeof d.cat === 'string' && d.cat ? d.cat.slice(0, 80) : 'the forums';
      var said = typeof d.title === 'string' && d.title ? '“' + d.title + '”' + (d.text ? ': ' + d.text : '') : 'A post in ' + cat + '.';
      return Promise.resolve({ title: by + ' mentioned ' + called(d) + ' in ' + cat, body: said,
        url: safePath('/forum.html#/t/' + String(d.t || '') + (d.p ? '/' + String(d.p) : '')), tag: 'cb-forum-' + String(d.p || d.t || '') });
    }
    if (d.kind === 'props') {
      var from = String(d.handle || 'Somebody').slice(0, 40);
      return Promise.resolve({ title: from + ' gave you props',
        body: typeof d.text === 'string' && d.text ? d.text : 'They wait in Profile on the CB for you to Confirm or Reject.',
        url: '/#cb=props', tag: 'cb-props-' + from });
    }
    if (d.kind === 'dm') {
      var sender = String(d.handle || 'Somebody').slice(0, 40);
      /* A group's (2026-12-26): its name only if the street sent it (the words
         switch). It opens the group, by its address. */
      if (typeof d.to === 'string' && /^group:[A-Za-z0-9_-]{32}$/.test(d.to)) {
        var named = typeof d.name === 'string' && d.name ? 'the group \u201c' + d.name.slice(0, 60) + '\u201d' : 'a group';
        return Promise.resolve({ title: sender + (d.call === true ? ' is ringing ' : d.asked ? ' asks you into ' : ' in ') + named,
          body: d.call === true ? 'Open the group on the chat page to join: Join call is under the \u2026 beside it.'
            : d.asked ? 'Open Messages on the CB to see who is in it, and to join or say no.'
            : typeof d.text === 'string' && d.text ? d.text
            : d.what === 'picture' ? 'A picture. Open Messages on the CB to see it.'
            : d.what === 'sticker' ? 'A sticker. Open Messages on the CB to see it.' : 'Open Messages on the CB to read it.',
          url: '/chat.html#cb=messages', tag: (d.call === true ? 'cb-dmcall-' : 'cb-dm-') + d.to, dm: d.to });
      }
      /* A ring (2026-10-29): somebody you are messaging opened your call. It
         opens the conversation, where Join call is, as a message does. */
      if (d.call === true) {
        return Promise.resolve({ title: sender + ' opened a call with you',
          body: 'Open your conversation on the chat page to join it: Join call is under the \u2026 beside it.',
          url: '/chat.html#cb=messages', tag: 'cb-dmcall-' + sender, dm: d.handle ? sender : '' });
      }
      return Promise.resolve({ title: d.asked ? sender + ' asks to message you' : sender + ' sent you a message',
        body: typeof d.text === 'string' && d.text ? d.text : d.asked ? 'It waits under Messages on the CB for you to answer it, accept it or reject it.'
          : d.what === 'picture' ? 'A picture. Open Messages on the CB to see it.'
          : d.what === 'sticker' ? 'A sticker. Open Messages on the CB to see it.' : 'Open Messages on the CB to read it.',
        url: '/chat.html#cb=messages', tag: 'cb-dm-' + sender, dm: d.handle ? sender : '' });
    }
    if (d.kind === 'task') return Promise.resolve(taskSays(d));
    if (d.kind === 'event') return rooms().then(function (list) { return eventSays(d, list); });
    if (d.kind === 'test') {
      return Promise.resolve({ title: 'Notifications are on', body: 'This is how a notification from the CB looks on this device.', url: '/', tag: 'cb-test' });
    }
    return rooms().then(function (list) {
      var tag = typeof d.room === 'string' ? d.room : '';
      var place = tag && tag !== 'world' ? placeOf(list, tag) || forumPlace(d, tag) : null;
      var where = place ? place.name : (tag && tag !== 'world' ? '#' + tag : 'World');
      // World's channel is the World room's, so a World notification opens that
      // room when the street's list has it.
      var world = placeOf(list, 'world');
      var url = place ? safePath(place.path) : (tag && tag !== 'world' ? safePath('/' + tag + '.html') : (world ? safePath(world.path) : '/'));
      if (d.kind === 'call') {
        return { title: tag === 'world' ? 'The World call has started' : 'A call has started in ' + where,
          body: 'Open the CB to join it.', url: url, tag: 'cb-call-' + (tag || 'world') };
      }
      if (d.kind !== 'message') return null;
      /* A message opens its channel on the chat page (Ryan's ask, 2026-10-28),
         World's as #world, the chat page's own link to it, so a chat window
         open on another channel is not taken for it. A room the street's list
         does not name (one that keeps to itself) is no channel there, so its
         message still opens its own page. */
      if (place || !tag || tag === 'world') url = '/chat.html#' + (place ? tag : 'world');
      var who = String(d.handle || 'Somebody').slice(0, 40);
      // A reminder about a to-do (2026-12-30) opens To-dos.
      if (d.why === 'todo') {
        return { title: 'Reminder: a to-do of yours', body: typeof d.text === 'string' && d.text ? d.text : 'Open To-dos on the chat page to see it.',
          url: safePath('/chat.html#cb=todos'), tag: 'cb-todo-' + String(d.todo || '') };
      }
      /* A reminder you set (2026-10-29) opens the chat page on the message
         itself, and says so if the message has gone. */
      if (d.why === 'remind') {
        return { title: 'Reminder: ' + (d.handle ? who + '’s message' : 'a message') + ' ' + (place || tag ? 'in ' + where : 'on World'),
          body: typeof d.text === 'string' && d.text ? d.text : d.what === 'gone' ? 'That message is no longer on the channel.'
            : d.what === 'picture' ? 'A picture.' : d.what === 'sticker' ? 'A sticker.' : 'A message you asked to be reminded about.',
          url: d.what === 'gone' ? url : safePath('/chat.html#' + (tag || 'world') + '/m/' + String(d.id || '')), tag: 'cb-remind-' + String(d.id || '') };
      }
      var title = d.why === 'mention'
        ? who + ' mentioned ' + called(d) + ' ' + (place || tag ? 'in ' + where : 'on World')
        : d.why === 'reply' ? who + ' replied to you ' + (place || tag ? 'in ' + where : 'on World')
          : who + (place || tag ? ' in ' + where : ' on World');
      var body = typeof d.text === 'string' && d.text ? d.text
        : d.what === 'picture' ? 'Sent a picture.' : d.what === 'sticker' ? 'Sent a sticker.' : 'Sent a message.';
      return { title: title, body: body, url: url, tag: d.why === 'mention' || d.why === 'reply' ? 'cb-' + d.why + '-' + String(d.id || '') : 'cb-' + (tag || 'world') };
    });
  }

  return { say: say, safePath: safePath };
}
/* notice-words:end */
var NOTICE = noticeWords(rooms), say = NOTICE.say, safePath = NOTICE.safePath;

/* The badge is the small picture in Android's status bar, which Android draws
   from its transparency alone: badge-96.png is the heart in white on nothing,
   rendered by tools/make-icons.py, because icon-192's ground is opaque and came
   out as a plain square. */
self.addEventListener('push', function (e) {
  var d = null;
  try { d = e.data ? e.data.json() : null; } catch (err) { d = null; }
  e.waitUntil(say(d).then(function (n) {
    if (!n) return null;
    return self.registration.showNotification(n.title, {
      body: n.body, tag: n.tag, renotify: true, icon: '/icon-192.png', badge: '/badge-96.png', data: { url: n.url, dm: n.dm || '' },
    });
  }));
});

/* A DIRECT MESSAGE OPENS ITS CONVERSATION (Ryan's ask, 2026-10-28), and the
   conversation is never in the address, because the address goes into the
   browser's history. So the worker opens the chat page at #cb=messages, or
   puts a chat page already open in front, and then hands that page the
   sender's handle in a message; love.js keeps it for the radio (loveDmFrom),
   which opens the conversation. Nothing is stored anywhere on the way. */
function dmHandle(h) {
  return typeof h === 'string' && h.length && h.length <= 40 && !/[\u0000-\u001f\u007f]/.test(h) ? h : '';
}
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var data = e.notification.data || {};
  var url = safePath(data.url), dm = url === '/chat.html#cb=messages' ? dmHandle(data.dm) : '';
  function hand(w) {
    if (dm && w && 'postMessage' in w) w.postMessage({ type: 'cb-dm', handle: dm });
    return w;
  }
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (wins) {
    for (var i = 0; i < wins.length; i++) {
      var w = wins[i];
      try {
        var u = new URL(w.url);
        // A direct message is at home on any chat page open on this site.
        var same = dm ? u.pathname === '/chat.html' : u.pathname + (url.indexOf('#') >= 0 ? u.hash : '') === url;
        if (same && 'focus' in w) return w.focus().then(hand);
      } catch (err) { /* another site's window */ }
    }
    return self.clients.openWindow ? self.clients.openWindow(url).then(hand) : null;
  }));
});
