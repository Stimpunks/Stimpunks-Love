#!/usr/bin/env python3
"""Hold what a screen reader hears of the CB's messages to one sentence each.

Until 2026-12-29 the channel's list was a live region, so whatever was drawn in
it was announced: a hundred old messages on every page, each new message with
its buttons after it, and every emoji there is when React opened. The page
looked perfect throughout. Now the lists say nothing by themselves, and hear()
in cb.js says each new message once, in a region of its own. Refused here:

  · A LIST OF MESSAGES THAT IS A LIVE REGION, the channel's or a conversation's,
    or one that is no longer a list.
  · THE TWO REGIONS GONE, or not polite, or filled by anything but hear(), or
    old messages counted as news.
  · THE WAYS PAST THE MESSAGES GONE: Go to the message box, first on the radio;
    Skip past the messages, before each list; and the arrow keys in it.
  · A SKIP BUTTON TAKEN OUT OF THE TAB ORDER, or never drawn.
  · A FOLD'S TRIANGLE WITH NO EMPTY ALTERNATIVE, which is read out as part of
    the button's name.
  · THE FORUMS LOSING whose post it is, as its heading and on its buttons.
  · THE CHAT PAGE'S TITLE naming who a conversation is with, what was searched
    for or which staff channel is open: a title goes into the browser's history.

It reads the files and starts no browser, so it cannot say how any of this
sounds. Somebody who uses a screen reader can.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def bare(name):
    s = (ROOT / name).read_text()
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return s if name.endswith('.css') else re.sub(r'(?m)(^|\s)//[^\n]*', r'\1', s)


def main():
    js, css, fo = bare('cb.js'), bare('cb.css'), bare('forum.js')
    bad = []

    def need(ok, why):
        if not ok:
            bad.append(why)

    for var, make in (('log', "this.log = el('ol', 'cb-log')"), ('dmLog', "this.dmLog = el('ol', 'cb-log cb-dm-log')")):
        at = js.find(make)
        need(at >= 0, f'cb.js no longer makes this.{var} as an <ol>.')
        near = js[at:at + 400]
        need("log.setAttribute('role', 'list')" in near, f'this.{var} does not say it is a list, and Safari does not count one with no bullets.')
        need('msgKeys(log)' in near, f'the arrow keys no longer go from message to message in this.{var}.')
        need("skipLog(" in js[max(0, at - 300):at], f'nothing goes past the messages in this.{var}.')
        need('heardBox()' in js[at:at + 700], f'this.{var} has no region beside it to say what is new.')
        need(not re.search(r"\b(this|me)\." + var + r"\.setAttribute\('(aria-live|role)'", js), f'this.{var} is made a live region again.')
        need("aria-live" not in near, f'this.{var} is made a live region again.')
    need("setAttribute('role', 'log')" not in js, "a role of log in cb.js is a live region, and announces everything drawn in it.")

    m = re.search(r'function heardBox\(\) \{(.*?)\n  \}', js, re.S)
    need(m and "'aria-live', 'polite'" in m.group(1) and "'sr " in m.group(1), 'heardBox() is not a polite region out of sight.')
    need(re.search(r'var news = this\.heard && !this\.backfill', js), 'show() no longer tells what was already on the channel from what is new.')
    need(re.search(r'if \(news && [^\n]*arrived\.push\(li\)', js), 'what show() has read out is not only what is new.')
    need('if (this.aloud()) hearNew(this.heardBox, arrived)' in js, "New messages to a screen reader no longer decides whether the channel's are said.")
    need(not re.search(r'\b(heardBox|dmHeard)\.(appendChild|append|innerHTML)', js), 'something but hear() puts words in the region.')

    need("skipBtn('Go to the message box'" in js and js.index("skipBtn('Go to the message box'") < js.index("this.bar = el('div', 'cb-bar')"),
         'Go to the message box is not the first thing on the radio.')
    skip = re.search(r'\.cb-btn\.cb-skip:not\(:focus\) \{([^}]*)\}', css)
    need(skip and not re.search(r'display|visibility', skip.group(1)), 'a skip button is out of the tab order, or drawn all the time.')

    for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
        if re.search(r"content: '\\25B[8E]", body) and not re.search(r"content: '\\25B[8E][^']*' / ''", body):
            bad.append(f'the triangle on {sel.strip()} is read out: give its content an empty alternative.')

    need("el('h3', 'fm-post__by')" in fo, 'a forum post has no heading, so nobody can go from post to post.')
    need('top: 4 - least' in fo, "a forum post's own headings can skip a level again.")
    for word in ('Reply to', 'Quote', 'Edit', 'Take down'):
        need(f"'{word}' + whose" in fo, f"the forums' {word} button does not say whose post.")
    need("'React to ' + p.handle" in fo, "the forums' React button does not say whose post.")
    need("ul.setAttribute('aria-labelledby', name.id)" in fo, "the forums' category lists have no names.")

    t = re.search(r'document\.title = (\(this\.chatView === .*?CHAT_TITLE);', js, re.S)
    need(t and "dmView ? 'Messages'" in t.group(1) and "'Search'" in t.group(1) and 'room.locked' in t.group(1) and "'Staff'" in t.group(1),
         "the chat page's title may name a conversation, a search or a staff channel.")
    need(js.count('document.title =') == 1, 'cb.js sets the title somewhere else as well.')

    if bad:
        print('REFUSING what a screen reader hears of the CB:')
        for b in bad:
            print('  · ' + b)
        return 1
    print("check-heard: a new message is one sentence, old ones and buttons are not read out, and there is a way past them.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
