/* =============================================================================
   forum-export.js: a forum topic saved as Markdown, as a Word document, or
   printed (and so saved as a PDF), by whoever is reading it. Ryan's ask,
   2026-12-16, to send a staff topic to our accountants.

   EVERYTHING IS MADE HERE, IN THE READER'S BROWSER, FROM WHAT THE PAGE ALREADY
   HAS. Nothing is sent anywhere to be converted: forum.js hands this file the
   topic it drew, the nodes the server already read every post into, and a way
   to fetch a post's pictures with the reader's own pass, as the page fetches
   them. So an export holds exactly what the reader can read, and nothing they
   cannot: a link to a task, a topic or a record of the office is named only
   where the server named it for them, and a post from somebody they ignore or
   blocked is the same one line the page shows.

   ONE WALK OVER THE NODES, THREE WRITERS. markdown(t, o) answers a string;
   docx(t, o) answers a Blob, a Word document this file zips itself (stored,
   not compressed: no library); print(t, o) builds a plain page in a frame of
   its own, built with createElement through markdown.js, the street's one
   builder, and opens the browser's print dialog, where Save as PDF is. No
   word anybody typed becomes markup in any of the three: the Word document's
   XML is escaped, character by character, and the printed page is elements.

   A PICTURE goes into the Word document and onto the printed page, and into
   the Markdown as its description, because a Markdown file cannot carry one
   and the forums' pictures have no public address to link. A FILE is named,
   with its size, in all three: it is saved by its own button, as ever.

   It keeps nothing, stores nothing and asks nothing but the pictures.
   tools/make-forum.py (check_export) holds it.
   ============================================================================= */
(function () {
  'use strict';

  var SITE = 'https://stimpunks.world';

  /* ── shared ──────────────────────────────────────────────────────────── */

  function day(t) {
    try {
      var d = new Date(t);
      return d.toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' }) + ', ' +
        d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
    } catch (e) { return ''; }
  }
  function size(n) {
    if (n >= 1048576) return (n / 1048576).toFixed(1).replace(/\.0$/, '') + ' MB';
    if (n >= 1024) return Math.round(n / 1024) + ' KB';
    return n + ' bytes';
  }
  function absolute(href) {
    if (typeof href !== 'string') return '';
    if (/^\//.test(href)) return SITE + href;
    return href;
  }
  var WORDS = { task: 'a task', topic: 'a forum topic', grant: 'a grant request', 'case': 'a case', contact: 'a contact' };
  var KIND = { task: 'Task', topic: 'Forum topic', grant: 'Grant request', 'case': 'Case', contact: 'Contact' };
  function refWords(n) {
    var w = WORDS[n.kind] || 'a link';
    return n.gone ? w + (n.kind === 'topic' ? ' that has gone' : ' since deleted') : w + ' you can’t open';
  }
  function named(n) { return n.name && typeof n.href === 'string' && /^\/[a-z-]+\.html#\//.test(n.href); }
  // The words of some inline nodes, as they read.
  function plain(nodes) {
    return (nodes || []).map(function (n) {
      if (n.t === 'text' || n.t === 'code') return n.v;
      if (n.t === 'br') return '\n';
      if (n.t === 'pic') return n.alt || '';
      if (n.t === 'ref') return named(n) ? n.name : refWords(n);
      return plain(n.c);
    }).join('');
  }
  function fileName(title, ext) {
    var base = String(title || 'topic').normalize('NFKD').replace(/[̀-ͯ]/g, '')
      .replace(/[^A-Za-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80) || 'topic';
    return base + '.' + ext;
  }

  // What the export says, top to bottom, the same for all three: the topic,
  // then each post with who posted it and when, its words, a chat copied into
  // it, and the pictures and files below its words.
  function outline(t, o) {
    var parts = [];
    parts.push({ k: 'title', text: t.title });
    var meta = [];
    if (o.label) meta.push(o.label);
    meta.push('Started by ' + t.handle + ', ' + day(t.t));
    if (t.tags && t.tags.length) meta.push('Tags: ' + t.tags.join(', '));
    parts.push({ k: 'meta', text: meta.join(' · ') });
    parts.push({ k: 'meta', text: 'From the Stimpunks.World forums, saved ' + day(Date.now()) + ':', href: SITE + '/forum.html#/t/' + t.id });
    (t.posts || []).forEach(function (p, i) {
      var head = (i ? '' : (p.wiki ? 'Wiki page started by ' : '')) + p.handle + (p.bot ? ' (bot)' : '') + ', ' + day(p.t);
      if (p.edited) head += ' (edited ' + (p.editedBy && p.editedBy !== p.handle ? 'by ' + p.editedBy + ' ' : '') + day(p.edited) + ')';
      parts.push({ k: 'post', text: head, id: p.id });
      var to = p.reply && t.posts.filter(function (x) { return x.id === p.reply; })[0];
      var hush = o.hush ? o.hush(p.handle) : null;
      if (hush) { parts.push({ k: 'note', text: o.hushSays(hush, 'post') }); return; }
      if (to) parts.push({ k: 'note', text: 'In reply to ' + (o.hush && o.hush(to.handle) ? 'a post you have hidden' : to.handle + '’s post') + '.' });
      if (p.cb && p.cb.messages && p.cb.messages.length) {
        parts.push({ k: 'note', text: 'Copied from the CB: ' + (p.cb.room ? (o.room(p.cb.room) ? '#' + o.room(p.cb.room) : 'a room on the street') : 'World') + '.' });
        p.cb.messages.forEach(function (m) {
          var mh = o.hush ? o.hush(m.handle) : null;
          parts.push({ k: 'cb', head: m.handle + ', ' + day(m.t) + (m.edited ? ' (edited)' : ''), blocks: mh ? null : m.blocks, hushed: mh ? o.hushSays(mh, 'message') : null });
        });
      }
      parts.push({ k: 'body', blocks: p.blocks || [], post: p });
      var pics = (p.files || []).filter(function (f) { return f.kind === 'pic' && !f.placed; });
      var docs = (p.files || []).filter(function (f) { return f.kind === 'file'; });
      pics.forEach(function (f) { parts.push({ k: 'pic', post: p, file: f, alt: f.alt || (p.handle + ' posted a picture, with no description.') }); });
      if (docs.length) parts.push({ k: 'files', list: docs.map(function (f) { return f.name + ' (' + (f.name.split('.').pop() || '').toUpperCase() + ', ' + size(f.size) + ')'; }) });
      if (i === 0 && t.poll) parts.push({ k: 'poll', poll: t.poll });
    });
    if (!(t.posts || []).length && t.poll) parts.push({ k: 'poll', poll: t.poll });
    return parts;
  }
  function pollLines(poll) {
    var out = [];
    var sealed = poll.kind === 'sealed';
    out.push((sealed ? 'A sealed ballot' : 'A show of hands') + (poll.shut ? ', closed ' + day(poll.shutAt || poll.closes) : ', still open') + '.');
    poll.choices.forEach(function (c) {
      var n = c.n == null ? '' : ': ' + (c.n === 1 ? '1 vote' : c.n ? c.n + ' votes' : 'no votes') + (c.who && c.who.length ? ' (' + c.who.join(', ') + ')' : '');
      out.push(c.text + n);
    });
    if (sealed && !poll.shut) out.push('Nobody sees a number until it closes.');
    return out;
  }

  /* ── Markdown ────────────────────────────────────────────────────────── */

  // Escaped only where a character would otherwise be read as Markdown.
  function esc(s) { return String(s).replace(/([\\`*_<]|~~|\](?=\())/g, '\\$1'); }
  function escLine(s) { return esc(s).replace(/^(\s*)([#>+-]|\d+[.)])(\s)/gm, '$1\\$2$3'); }
  function mdInline(nodes, o) {
    return (nodes || []).map(function (n) {
      if (n.t === 'text') return esc(n.v);
      if (n.t === 'br') return '  \n';
      if (n.t === 'code') { var tick = /`/.test(n.v) ? '`` ' : '`'; return tick + n.v + (tick === '`' ? '`' : ' ``'); }
      if (n.t === 'b') return '**' + mdInline(n.c, o) + '**';
      if (n.t === 'i') return '*' + mdInline(n.c, o) + '*';
      if (n.t === 's') return '~~' + mdInline(n.c, o) + '~~';
      if (n.t === 'spoil') return '||' + mdInline(n.c, o) + '||';
      if (n.t === 'pic') return '*[Picture: ' + esc(n.alt || 'no description') + ']*';
      if (n.t === 'ref') return named(n) ? '[' + esc(KIND[n.kind] + ': ' + n.name) + '](' + absolute(n.href) + ')' : '*' + esc(refWords(n)) + '*';
      if (n.t === 'a') return '[' + mdInline(n.c, o) + '](' + absolute(n.href).replace(/[()\s]/g, function (c) { return c === '(' ? '%28' : c === ')' ? '%29' : '%20'; }) + ')';
      return mdInline(n.c, o);
    }).join('');
  }
  function mdBlocks(nodes, o) {
    var out = [];
    (nodes || []).forEach(function (b) {
      if (b.t === 'p') out.push(mdInline(b.c, o).replace(/^(\s*)([#>+-]|\d+[.)])(\s)/, '$1\\$2$3'));
      else if (b.t === 'h') out.push(new Array(Math.min(6, b.level + 2) + 1).join('#') + ' ' + mdInline(b.c, o));
      else if (b.t === 'hr') out.push('---');
      else if (b.t === 'code') { var f = /```/.test(b.v) ? '~~~~' : '```'; out.push(f + '\n' + b.v + '\n' + f); }
      else if (b.t === 'quote') out.push(mdBlocks(b.c, o).split('\n').map(function (l) { return l ? '> ' + l : '>'; }).join('\n'));
      else if (b.t === 'ul' || b.t === 'ol') {
        out.push(b.items.map(function (it, k) {
          var mark = b.t === 'ol' ? (b.start + k) + '. ' : '- ';
          var bx = b.box && b.box[k];
          if (bx) mark += bx.on ? '[x] ' : '[ ] ';
          var inner = mdBlocks(it, o).split('\n');
          var pad = new Array(mark.length + 1 - (bx ? 4 : 0)).join(' ');
          return mark + inner.map(function (l, j) { return j && l ? pad + l : l; }).join('\n');
        }).join('\n'));
      } else if (b.t === 'table') {
        var cell = function (c) { return mdInline(c, o).replace(/\n/g, ' ').replace(/\|/g, '\\|'); };
        var rows = [b.head.map(cell), b.head.map(function (x, k) { var a = b.align[k]; return a === 'center' ? ':---:' : a === 'right' ? '---:' : a === 'left' ? ':---' : '---'; })]
          .concat(b.rows.map(function (r) { return r.map(cell); }));
        out.push(rows.map(function (r) { return '| ' + r.join(' | ') + ' |'; }).join('\n'));
      } else if (b.t === 'preview') {
        if (b.kind === 'video') out.push('[' + esc((b.title || 'A video') + (b.channel ? ', from ' + b.channel : '')) + '](https://www.youtube.com/watch?v=' + b.id + ')');
        else if (b.kind === 'page' && b.title) out.push('[' + esc(b.title) + '](' + absolute(b.href) + ')' + (b.about ? '  \n' + esc(b.about) : ''));
        else out.push('<' + absolute(b.href) + '>');
      }
    });
    return out.join('\n\n');
  }
  function markdown(t, o) {
    var out = [];
    outline(t, o).forEach(function (x) {
      if (x.k === 'title') out.push('# ' + escLine(x.text));
      else if (x.k === 'meta') out.push('*' + esc(x.text) + '*' + (x.href ? ' <' + x.href + '>' : ''));
      else if (x.k === 'post') out.push('---\n\n## ' + escLine(x.text));
      else if (x.k === 'note') out.push('*' + esc(x.text) + '*');
      else if (x.k === 'cb') out.push(('**' + esc(x.head) + '**\n\n' + (x.hushed ? '*' + esc(x.hushed) + '*' : mdBlocks(x.blocks, o))).split('\n').map(function (l) { return l ? '> ' + l : '>'; }).join('\n'));
      else if (x.k === 'body') { var md = mdBlocks(x.blocks, o); if (md) out.push(md); }
      else if (x.k === 'pic') out.push('*[Picture: ' + esc(x.alt) + ']*');
      else if (x.k === 'files') out.push('Files attached to this post, saved from the forums separately:\n\n' + x.list.map(function (l) { return '- ' + esc(l); }).join('\n'));
      else if (x.k === 'poll') out.push('### ' + escLine(x.poll.q || t.title) + '\n\n' + pollLines(x.poll).map(function (l, i) { return i ? '- ' + esc(l) : '*' + esc(l) + '*'; }).join('\n'));
    });
    return out.join('\n\n') + '\n';
  }

  /* ── pictures, fetched once with the reader's pass ───────────────────── */

  function picsOf(t, o, want) {
    var jobs = [];
    var got = {};
    (t.posts || []).forEach(function (p) {
      if (o.hush && o.hush(p.handle)) return;
      (p.files || []).forEach(function (f) {
        if (f.kind !== 'pic') return;
        jobs.push(Promise.resolve(o.pic(t, p, f)).then(function (blob) {
          if (!blob || !/^image\/(jpeg|png|gif)$/.test(blob.type)) return null;
          return want(blob).then(function (v) { got[p.id + '/' + f.id] = v; });
        }, function () { return null; }).catch(function () { return null; }));
      });
    });
    return Promise.all(jobs).then(function () { return got; });
  }
  function measure(blob) {
    return blob.arrayBuffer().then(function (buf) {
      var done = function (w, h) { return { bytes: new Uint8Array(buf), type: blob.type, w: w || 600, h: h || 400 }; };
      if (window.createImageBitmap) {
        return createImageBitmap(blob).then(function (b) { var r = done(b.width, b.height); if (b.close) b.close(); return r; }, function () { return done(); });
      }
      return done();
    });
  }

  /* ── Word ────────────────────────────────────────────────────────────── */

  // XML 1.0 refuses most control characters; they are dropped rather than written.
  function x(s) {
    return String(s == null ? '' : s).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F￾￿]/g, '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function Word(pics) {
    this.rels = [];
    this.media = [];
    this.nums = [];
    this.pics = pics;
    this.drawn = 0;
  }
  Word.prototype.rel = function (type, target, external) {
    var id = 'rIdX' + (this.rels.length + 1);
    this.rels.push('<Relationship Id="' + id + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/' + type + '" Target="' + x(target) + '"' + (external ? ' TargetMode="External"' : '') + '/>');
    return id;
  };
  Word.prototype.run = function (text, fmt) {
    fmt = fmt || {};
    var pr = (fmt.style ? '<w:rStyle w:val="' + fmt.style + '"/>' : '') + (fmt.b ? '<w:b/>' : '') + (fmt.i ? '<w:i/>' : '') + (fmt.s ? '<w:strike/>' : '') +
      (fmt.code ? '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>' : '');
    return String(text).split('\n').map(function (line, k) {
      return (k ? '<w:r><w:br/></w:r>' : '') + (line ? '<w:r>' + (pr ? '<w:rPr>' + pr + '</w:rPr>' : '') + '<w:t xml:space="preserve">' + x(line) + '</w:t></w:r>' : '');
    }).join('');
  };
  Word.prototype.picture = function (key, alt) {
    var p = this.pics[key];
    if (!p) return this.run('[Picture: ' + (alt || 'no description') + ']', { i: true });
    var n = this.media.length + 1, ext = p.type === 'image/png' ? 'png' : p.type === 'image/gif' ? 'gif' : 'jpeg';
    var name = 'image' + n + '.' + ext;
    this.media.push({ name: 'word/media/' + name, bytes: p.bytes, ext: ext });
    var id = this.rel('image', 'media/' + name);
    var EMU = 9525, most = 5943600;
    var cx = p.w * EMU, cy = p.h * EMU;
    if (cx > most) { cy = Math.round(cy * most / cx); cx = most; }
    var d = ++this.drawn;
    return '<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="' + cx + '" cy="' + cy + '"/>' +
      '<wp:docPr id="' + d + '" name="Picture ' + d + '" descr="' + x(alt) + '"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>' +
      '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="' + d + '" name="' + name + '" descr="' + x(alt) + '"/><pic:cNvPicPr/></pic:nvPicPr>' +
      '<pic:blipFill><a:blip r:embed="' + id + '"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>' +
      '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="' + cx + '" cy="' + cy + '"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>';
  };
  Word.prototype.inline = function (nodes, fmt, post) {
    var self = this;
    fmt = fmt || {};
    return (nodes || []).map(function (n) {
      if (n.t === 'text') return self.run(n.v, fmt);
      if (n.t === 'br') return '<w:r><w:br/></w:r>';
      if (n.t === 'code') return self.run(n.v, Object.assign({}, fmt, { code: true }));
      if (n.t === 'b' || n.t === 'i' || n.t === 's') { var f = Object.assign({}, fmt); f[n.t] = true; return self.inline(n.c, f, post); }
      if (n.t === 'spoil') return self.inline(n.c, fmt, post) + self.run(' (spoiler)', { i: true });
      if (n.t === 'pic') return post ? self.picture(post.id + '/' + n.id, n.alt) : self.run(n.alt || '', fmt);
      if (n.t === 'ref') {
        if (!named(n)) return self.run(refWords(n), Object.assign({}, fmt, { i: true }));
        return self.link(absolute(n.href), self.run(KIND[n.kind] + ': ' + n.name, Object.assign({}, fmt, { style: 'Hyperlink' })));
      }
      if (n.t === 'a') {
        var href = absolute(n.href);
        if (!/^(https?:|mailto:)/.test(href)) return self.inline(n.c, fmt, post);
        return self.link(href, self.inline(n.c, Object.assign({}, fmt, { style: 'Hyperlink' }), post));
      }
      return self.inline(n.c, fmt, post);
    }).join('');
  };
  Word.prototype.link = function (href, runs) {
    return '<w:hyperlink r:id="' + this.rel('hyperlink', href, true) + '" w:history="1">' + runs + '</w:hyperlink>';
  };
  Word.prototype.para = function (runs, o) {
    o = o || {};
    var pr = (o.style ? '<w:pStyle w:val="' + o.style + '"/>' : '') + (o.num ? '<w:numPr><w:ilvl w:val="' + o.num.lvl + '"/><w:numId w:val="' + o.num.id + '"/></w:numPr>' : '') +
      (o.rule ? '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="999999"/></w:pBdr>' : '') +
      (o.indent ? '<w:ind w:left="' + o.indent + '"/>' : '') + (o.jc ? '<w:jc w:val="' + o.jc + '"/>' : '');
    return '<w:p>' + (pr ? '<w:pPr>' + pr + '</w:pPr>' : '') + (runs || '') + '</w:p>';
  };
  Word.prototype.list = function (ordered, start) {
    var id = this.nums.length + 1;
    this.nums.push({ id: id, abs: ordered ? 1 : 0, start: start || 1 });
    return id;
  };
  Word.prototype.blocks = function (nodes, ctx, post) {
    var self = this;
    ctx = ctx || {};
    var indent = (ctx.quote || 0) * 567;
    return (nodes || []).map(function (b) {
      if (b.t === 'p') return self.para(self.inline(b.c, {}, post), { style: ctx.quote ? 'Quote' : ctx.num ? 'ListParagraph' : null, num: ctx.num, indent: ctx.num ? 0 : indent });
      if (b.t === 'h') return self.para(self.inline(b.c, {}, post), { style: 'Heading' + Math.min(6, b.level + 2) });
      if (b.t === 'hr') return self.para('', { rule: true });
      if (b.t === 'code') return self.para(self.run(b.v, { code: true }), { style: 'Code', indent: indent });
      if (b.t === 'quote') return self.blocks(b.c, Object.assign({}, ctx, { quote: (ctx.quote || 0) + 1, num: null }), post);
      if (b.t === 'ul' || b.t === 'ol') {
        var lvl = ctx.lvl == null ? 0 : ctx.lvl + 1;
        var id = self.list(b.t === 'ol', b.start);
        return b.items.map(function (it, k) {
          var bx = b.box && b.box[k];
          var first = true;
          return it.map(function (blk) {
            var mark = first ? { id: id, lvl: Math.min(8, lvl) } : null;
            if (blk.t === 'p' && first) {
              first = false;
              return self.para((bx ? self.run(bx.on ? '☒ ' : '☐ ') : '') + self.inline(blk.c, {}, post), { style: 'ListParagraph', num: mark });
            }
            if ((blk.t === 'ul' || blk.t === 'ol') && first) {
              first = false;
              return self.para(bx ? self.run(bx.on ? '☒' : '☐') : '', { style: 'ListParagraph', num: mark }) + self.blocks([blk], Object.assign({}, ctx, { lvl: lvl }), post);
            }
            if (blk.t === 'ul' || blk.t === 'ol') return self.blocks([blk], Object.assign({}, ctx, { lvl: lvl }), post);
            first = false;
            return self.blocks([blk], Object.assign({}, ctx, { num: null }), post);
          }).join('') || self.para('', { style: 'ListParagraph', num: { id: id, lvl: Math.min(8, lvl) } });
        }).join('');
      }
      if (b.t === 'table') {
        var cols = b.head.length || 1, w = Math.floor(9360 / cols);
        var cell = function (c, k, head) {
          var jc = { left: 'left', center: 'center', right: 'right' }[b.align[k]];
          return '<w:tc><w:tcPr><w:tcW w:w="' + w + '" w:type="dxa"/></w:tcPr>' + self.para(self.inline(c, head ? { b: true } : {}, post), { jc: jc }) + '</w:tc>';
        };
        var grid = '';
        for (var g = 0; g < cols; g++) grid += '<w:gridCol w:w="' + w + '"/>';
        return '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tblGrid>' + grid + '</w:tblGrid>' +
          '<w:tr><w:trPr><w:tblHeader/></w:trPr>' + b.head.map(function (c, k) { return cell(c, k, true); }).join('') + '</w:tr>' +
          b.rows.map(function (r) {
            var row = r.slice(0, cols);
            while (row.length < cols) row.push([]);
            return '<w:tr>' + row.map(function (c, k) { return cell(c, k, false); }).join('') + '</w:tr>';
          }).join('') + '</w:tbl>' + self.para('');
      }
      if (b.t === 'preview') {
        var href = b.kind === 'video' ? 'https://www.youtube.com/watch?v=' + b.id : absolute(b.href);
        var words = b.kind === 'video' ? (b.title || 'A video') + (b.channel ? ', from ' + b.channel : '') : b.title || href;
        return self.para(self.link(href, self.run(words, { style: 'Hyperlink' })) + (b.kind === 'page' && b.about ? '<w:r><w:br/></w:r>' + self.run(b.about) : ''), { indent: indent });
      }
      return '';
    }).join('');
  };

  var NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"';
  var HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';

  function styles() {
    var h = function (n, sz) {
      return '<w:style w:type="paragraph" w:styleId="Heading' + n + '"><w:name w:val="heading ' + n + '"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>' +
        '<w:pPr><w:keepNext/><w:spacing w:before="' + (n < 3 ? 360 : 240) + '" w:after="120"/><w:outlineLvl w:val="' + (n - 1) + '"/></w:pPr><w:rPr><w:b/><w:sz w:val="' + sz + '"/></w:rPr></w:style>';
    };
    return HEAD + '<w:styles ' + NS + '>' +
      '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri" w:eastAsia="Calibri"/><w:sz w:val="22"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>' +
      '<w:pPrDefault><w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>' +
      '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>' +
      '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="120"/></w:pPr><w:rPr><w:b/><w:sz w:val="40"/></w:rPr></w:style>' +
      '<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="60"/></w:pPr><w:rPr><w:color w:val="595959"/><w:sz w:val="20"/></w:rPr></w:style>' +
      h(1, 36) + h(2, 30) + h(3, 26) + h(4, 24) + h(5, 22) + h(6, 22) +
      '<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="BFBFBF"/></w:pBdr><w:ind w:left="567"/></w:pPr><w:rPr><w:color w:val="404040"/></w:rPr></w:style>' +
      '<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:basedOn w:val="Normal"/><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/><w:spacing w:after="160" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="20"/></w:rPr></w:style>' +
      '<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="60"/><w:ind w:left="720"/><w:contextualSpacing/></w:pPr></w:style>' +
      '<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr></w:style>' +
      '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders>' +
      ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(function (s) { return '<w:' + s + ' w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/>'; }).join('') +
      '</w:tblBorders><w:tblCellMar><w:left w:w="108" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>' +
      '</w:styles>';
  }
  function numbering(nums) {
    var abs = function (id, ordered) {
      var lv = '';
      for (var l = 0; l < 9; l++) {
        var fmt = ordered ? ['decimal', 'lowerLetter', 'lowerRoman'][l % 3] : 'bullet';
        var text = ordered ? '%' + (l + 1) + '.' : ['•', '◦', '▪'][l % 3];
        lv += '<w:lvl w:ilvl="' + l + '"><w:start w:val="1"/><w:numFmt w:val="' + fmt + '"/><w:lvlText w:val="' + text + '"/><w:lvlJc w:val="left"/>' +
          '<w:pPr><w:ind w:left="' + (720 * (l + 1)) + '" w:hanging="360"/></w:pPr></w:lvl>';
      }
      return '<w:abstractNum w:abstractNumId="' + id + '"><w:multiLevelType w:val="hybridMultilevel"/>' + lv + '</w:abstractNum>';
    };
    return HEAD + '<w:numbering ' + NS + '>' + abs(0, false) + abs(1, true) +
      nums.map(function (n) {
        return '<w:num w:numId="' + n.id + '"><w:abstractNumId w:val="' + n.abs + '"/>' +
          (n.abs ? '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="' + n.start + '"/></w:lvlOverride>' : '') + '</w:num>';
      }).join('') + '</w:numbering>';
  }

  function docx(t, o) {
    return picsOf(t, o, measure).then(function (pics) {
      var w = new Word(pics);
      var body = '';
      outline(t, o).forEach(function (p) {
        if (p.k === 'title') body += w.para(w.run(p.text), { style: 'Title' });
        else if (p.k === 'meta') body += w.para(w.run(p.text) + (p.href ? w.run(' ') + w.link(p.href, w.run(p.href, { style: 'Hyperlink' })) : ''), { style: 'Subtitle' });
        else if (p.k === 'post') body += w.para('', { rule: true }) + w.para(w.run(p.text), { style: 'Heading2' });
        else if (p.k === 'note') body += w.para(w.run(p.text, { i: true }));
        else if (p.k === 'cb') body += w.para(w.run(p.head, { b: true }), { style: 'Quote' }) + (p.hushed ? w.para(w.run(p.hushed, { i: true }), { style: 'Quote' }) : w.blocks(p.blocks, { quote: 1 }));
        else if (p.k === 'body') body += w.blocks(p.blocks, {}, p.post);
        else if (p.k === 'pic') body += w.para(w.picture(p.post.id + '/' + p.file.id, p.alt)) + w.para(w.run(p.alt, { i: true }), { style: 'Subtitle' });
        else if (p.k === 'files') {
          body += w.para(w.run('Files attached to this post, saved from the forums separately:', { i: true }));
          var id = w.list(false);
          p.list.forEach(function (l) { body += w.para(w.run(l), { style: 'ListParagraph', num: { id: id, lvl: 0 } }); });
        } else if (p.k === 'poll') {
          body += w.para(w.run(p.poll.q || t.title), { style: 'Heading3' });
          pollLines(p.poll).forEach(function (l, i) { body += w.para(w.run(l, { i: !i })); });
        }
      });
      var doc = HEAD + '<w:document ' + NS + ' xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><w:body>' +
        body + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr></w:body></w:document>';
      var rels = HEAD + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' +
        '<Relationship Id="rIdNumbering" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>' +
        w.rels.join('') + '</Relationships>';
      var exts = {};
      w.media.forEach(function (m) { exts[m.ext] = true; });
      var types = HEAD + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>' +
        Object.keys(exts).map(function (e) { return '<Default Extension="' + e + '" ContentType="image/' + e + '"/>'; }).join('') +
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>' +
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>' +
        '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>' +
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>';
      var now = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
      var core = HEAD + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">' +
        '<dc:title>' + x(t.title) + '</dc:title><dc:creator>Stimpunks.World forums</dc:creator>' +
        '<dcterms:created xsi:type="dcterms:W3CDTF">' + now + '</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">' + now + '</dcterms:modified></cp:coreProperties>';
      var top = HEAD + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>' +
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>';
      var files = [
        { name: '[Content_Types].xml', text: types },
        { name: '_rels/.rels', text: top },
        { name: 'docProps/core.xml', text: core },
        { name: 'word/document.xml', text: doc },
        { name: 'word/styles.xml', text: styles() },
        { name: 'word/numbering.xml', text: numbering(w.nums) },
        { name: 'word/_rels/document.xml.rels', text: rels },
      ].concat(w.media.map(function (m) { return { name: m.name, bytes: m.bytes }; }));
      return zip(files, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document');
    });
  }

  /* A zip of stored entries: every part of the Word document as it is, with
     its CRC-32, and the central directory after them. Word reads stored
     entries as readily as compressed ones. */
  var CRC = (function () {
    var tbl = new Uint32Array(256);
    for (var n = 0; n < 256; n++) { var c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; tbl[n] = c >>> 0; }
    return tbl;
  }());
  function crc32(bytes) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < bytes.length; i++) c = CRC[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }
  function zip(files, type) {
    var enc = new TextEncoder();
    var parts = [], central = [], at = 0;
    var d = new Date();
    var time = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1);
    var date = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
    files.forEach(function (f) {
      var data = f.bytes || enc.encode(f.text);
      var name = enc.encode(f.name);
      var crc = crc32(data);
      var local = new DataView(new ArrayBuffer(30));
      local.setUint32(0, 0x04034b50, true); local.setUint16(4, 20, true); local.setUint16(6, 0x0800, true); local.setUint16(8, 0, true);
      local.setUint16(10, time, true); local.setUint16(12, date, true); local.setUint32(14, crc, true);
      local.setUint32(18, data.length, true); local.setUint32(22, data.length, true); local.setUint16(26, name.length, true); local.setUint16(28, 0, true);
      parts.push(local.buffer, name, data);
      var cen = new DataView(new ArrayBuffer(46));
      cen.setUint32(0, 0x02014b50, true); cen.setUint16(4, 20, true); cen.setUint16(6, 20, true); cen.setUint16(8, 0x0800, true); cen.setUint16(10, 0, true);
      cen.setUint16(12, time, true); cen.setUint16(14, date, true); cen.setUint32(16, crc, true);
      cen.setUint32(20, data.length, true); cen.setUint32(24, data.length, true); cen.setUint16(28, name.length, true);
      cen.setUint32(42, at, true);
      central.push(cen.buffer, name);
      at += 30 + name.length + data.length;
    });
    var size = central.reduce(function (s, b) { return s + b.byteLength; }, 0);
    var end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true);
    end.setUint32(12, size, true); end.setUint32(16, at, true);
    return new Blob(parts.concat(central, [end.buffer]), { type: type });
  }

  /* ── print, and so PDF ───────────────────────────────────────────────── */

  var lastFrame = null;
  function print(t, o) {
    return picsOf(t, o, function (blob) { return Promise.resolve(URL.createObjectURL(blob)); }).then(function (urls) {
      if (lastFrame) lastFrame.remove();
      var frame = lastFrame = document.createElement('iframe');
      frame.title = 'A copy of the topic, for printing';
      frame.setAttribute('aria-hidden', 'true');
      frame.tabIndex = -1;
      frame.style.cssText = 'position:fixed;right:0;bottom:0;width:1px;height:1px;border:0;opacity:0;pointer-events:none';
      document.body.appendChild(frame);
      var doc = frame.contentDocument;
      doc.open(); doc.close();
      var mk = function (tag, cls, text) { var e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
      doc.documentElement.lang = document.documentElement.lang || 'en';
      doc.title = t.title;
      var meta = doc.createElement('meta'); meta.setAttribute('charset', 'utf-8'); doc.head.appendChild(meta);
      var css = doc.createElement('link'); css.rel = 'stylesheet'; css.href = '/forum-print.css?v=73213bcd24';
      var styled = new Promise(function (ok) { css.onload = ok; css.onerror = ok; setTimeout(ok, 3000); });
      doc.head.appendChild(css);
      var main = mk('main');
      var imgs = [];
      var picEl = function (key, alt, cls) {
        if (!urls[key]) return mk('span', 'fx-pic-missing', '[Picture: ' + (alt || 'no description') + ']');
        var img = mk('img', cls);
        img.src = urls[key];
        img.alt = alt || '';
        imgs.push(img);
        return img;
      };
      var words = function (nodes, into, post) {
        window.loveMarkdown.blocks(nodes || [], into, { top: 2, prefix: 'fx', pic: function (n) { return post ? picEl(post.id + '/' + n.id, n.alt, 'fx-pic fx-pic--in') : doc.createTextNode(n.alt || ''); } });
      };
      outline(t, o).forEach(function (p) {
        if (p.k === 'title') main.appendChild(mk('h1', null, p.text));
        else if (p.k === 'meta') {
          var mp = mk('p', 'fx-meta', p.text);
          if (p.href) { var ma = mk('a', null, p.href); ma.href = p.href; mp.appendChild(doc.createTextNode(' ')); mp.appendChild(ma); }
          main.appendChild(mp);
        }
        else if (p.k === 'post') main.appendChild(mk('h2', 'fx-post', p.text));
        else if (p.k === 'note') main.appendChild(mk('p', 'fx-note', p.text));
        else if (p.k === 'cb') {
          var q = mk('blockquote', 'fx-cb');
          q.appendChild(mk('p', 'fx-cb__head', p.head));
          if (p.hushed) q.appendChild(mk('p', 'fx-note', p.hushed)); else words(p.blocks, q, null);
          main.appendChild(q);
        } else if (p.k === 'body') {
          var box = mk('div', 'fx-body');
          (p.blocks || []).forEach(function (b) {
            if (b.t !== 'preview') { words([b], box, p.post); return; }
            var href = b.kind === 'video' ? 'https://www.youtube.com/watch?v=' + b.id : absolute(b.href);
            var para = mk('p', 'fx-link');
            var a = mk('a', null, b.kind === 'video' ? (b.title || 'A video') + (b.channel ? ', from ' + b.channel : '') : b.title || href);
            a.href = href;
            para.appendChild(a);
            para.appendChild(mk('span', 'fx-host', ' ' + href));
            box.appendChild(para);
          });
          main.appendChild(box);
        } else if (p.k === 'pic') {
          var fig = mk('figure', 'fx-figure');
          fig.appendChild(picEl(p.post.id + '/' + p.file.id, p.alt, 'fx-pic'));
          fig.appendChild(mk('figcaption', null, p.alt));
          main.appendChild(fig);
        } else if (p.k === 'files') {
          main.appendChild(mk('p', 'fx-note', 'Files attached to this post, saved from the forums separately:'));
          var ul = mk('ul', 'fx-files');
          p.list.forEach(function (l) { ul.appendChild(mk('li', null, l)); });
          main.appendChild(ul);
        } else if (p.k === 'poll') {
          var sec = mk('section', 'fx-poll');
          sec.appendChild(mk('h3', null, p.poll.q || t.title));
          var lines = pollLines(p.poll);
          sec.appendChild(mk('p', 'fx-note', lines[0]));
          var pl = mk('ul');
          lines.slice(1).forEach(function (l) { pl.appendChild(mk('li', null, l)); });
          sec.appendChild(pl);
          main.appendChild(sec);
        }
      });
      doc.body.appendChild(main);
      var loaded = Promise.all(imgs.map(function (img) { return img.decode ? img.decode().catch(function () {}) : null; }));
      return Promise.all([styled, loaded]).then(function () {
        var gone = function () {
          setTimeout(function () { frame.remove(); Object.keys(urls).forEach(function (k) { URL.revokeObjectURL(urls[k]); }); }, 1000);
        };
        frame.contentWindow.addEventListener('afterprint', gone);
        frame.contentWindow.focus();
        frame.contentWindow.print();
        // A browser that never says the dialog closed lets it go after a while.
        setTimeout(gone, 120000);
      });
    });
  }

  window.loveForumExport = { markdown: markdown, docx: docx, print: print, fileName: fileName };
}());
