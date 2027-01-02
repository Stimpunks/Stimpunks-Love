#!/usr/bin/env python3
"""Hold the CB's direct messages to what privacy.html#messages promises.

Ryan's calls, 2026-10-18, as our community moves off Discord: messages between
two people, claimed usernames only, off until switched on, the first message
waiting for its person to answer it, blocking, two weeks, not end-to-end
encrypted, a report the only way a message reaches the moderators, and no
counts or receipts. The server is the Direct messages part of
netlify/cb/lib.mjs, /cb/dm and /cb/dm/reports; the radio's half is the
Messages part of cb.js; the moderators' half is desk.js.

WHAT IT REFUSES, and why each one is here:

  · AN UNCLAIMED HANDLE AT EITHER END. Every way in asks forumReader first, and
    a handle nobody claimed answers 'closed', because an unclaimed handle is
    anybody's who signs on with it.
  · A BLOCK THAT SAYS SO. Somebody blocked is told 'closed', the same words as a
    switch that is off, and nobody but its owner is sent a block list.
  · A SENDER'S KEY IN AN ANSWER. shapeDm sends whether a message is yours,
    never whose key it is, and never spreads a message into an answer.
  · A MODERATOR READING A CONVERSATION. Only readReports, closeReport and
    reportImage ask for the base, and only reportDm puts anything on the desk;
    no other function in the part treats the base differently, except to mark
    a message BASE.
  · A PICTURE BEFORE A CONVERSATION IS ACCEPTED (Ryan's call, 2026-10-19,
    when conversations took pictures). A request is words only, so nobody's
    first contact with you is a picture: putDmImage and sendDm both refuse one
    until the conversation is open, and the radio offers Picture only then.
  · A STICKER OR A REACTION BEFORE A CONVERSATION IS ACCEPTED (Ryan's ask,
    2026-10-20, messages doing what the channel does), for the picture's
    reason: sendDm and reactDm refuse both until it is open, and the radio
    offers Sticker and React only then.
  · A PICTURE ANYBODY ELSE CAN FETCH, or that outlives its message.
    getDmImage serves one only to the two people in its conversation, and only
    while a message there holds it; every write to a conversation deletes the
    pictures it let go of, Forget me deletes them, and the sweep deletes the
    rest. They live under dm-img/, which the channel's own sweep never lists. A
    reported picture's copy goes when its report does, and the desk shows it
    only when a moderator presses for it.
  · A MESSAGE KEPT PAST ITS TIME, and the sweep not deleting what is left.
  · ANYTHING OF A CONVERSATION WRITTEN IN THE CLEAR (Ryan's call, 2026-10-25):
    a conversation, the switches and blocks and the reports are written only
    through updateDm with sealed true, a picture and a reported picture only
    through sealDmBytes, under CB_DM_KEY, which only dmCipherKey reads, never
    the office's key; every DM function shuts without it (dmReady); and the
    privacy page says sealed at rest and not end-to-end, both. The friendly
    edit is falling back to the clear when the key is missing "so messages
    keep working", which writes the most private words on the CB in the open
    the one time nobody is looking.
  · FORGET ME OR DELETING THE USERNAME LEAVING A CONVERSATION BEHIND.
  · A COUNT, A RECEIPT OR A TIMER in the radio's Messages code: no unread
    number (a conversation is MARKED when something new is in it, Ryan's call,
    2026-10-20, and never counted; the marks live outside this part), no
    "seen" told to the other person, no "typing", and nothing that asks the server on a timer
    of its own (listen() is the only thing that asks). The friendly edits are
    all of those. "seen" is the word and not part of a name: its first run
    refused the radio's own cb-seen-now class, and the pattern was narrowed
    rather than the class excepted.
  · DISAPPEARING MESSAGES THAT REACH BACK, ARRIVE IN A REQUEST, KEEP WHO SET
    THEM, OR GO ONCE READ (a request from our community and Ryan's go,
    2026-10-29). setDmTimer refuses before the conversation is accepted,
    writes the conversation's `timer` and nothing else (never its messages,
    never who or when), and refuses a timer no shorter than the desk's time;
    only updateConv's stamp for NEW messages reads it (timedRule), so a timer
    changes nothing already sent. Nothing about it may read what somebody has
    read: the first ask was gone once read, which would tell the sender it was
    read, and leave no time to report. The radio draws it only in an accepted
    conversation, and the privacy page says it stops no screenshot and no
    report.
  · A GROUP THAT PUTS SOMEBODY IN, OR SHOWS THEM WHAT WAS SAID BEFORE THEM
    (2026-12-26, check_groups): people are added with `at` 0 and joinGroup is
    the only thing that sets it for somebody asked; every answer, picture,
    reaction, reply and report goes through saidTo; every write checks inside
    itself that whoever is writing is still in the group; a shape carries no
    key, no time somebody joined and no number; and a group is sealed and
    swept, and left by Forget me.
  · MARKUP FROM A STRING, on the radio or on the desk.
  · A function that logs anything, an answer search engines may keep, and a
    privacy page or CB guide with no section on messages.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "netlify" / "cb" / "lib.mjs"
CB = ROOT / "cb.js"
DESK = ROOT / "desk.js"
SW = ROOT / "cb-sw.js"
FUNCS = [ROOT / "netlify" / "functions" / n for n in ("cb-dm.mjs", "cb-dm-reports.mjs", "cb-dm-image.mjs")]

problems = []


def refuse(msg):
    problems.append(msg)


def uncomment(s):
    return re.sub(r"(?m)^\s*//.*$", "", re.sub(r"/\*.*?\*/", "", s, flags=re.S))


def fn(src, name):
    head = r"(?:export )?(?:async )?function " + re.escape(name) + r"\("
    m = re.search(head + r"[^\n]*\}\n", src) or re.search(head + r".*?\n\}", src, re.S)
    if not m:
        refuse(f"lib.mjs has no {name}, which direct messages need.")
        return ""
    return m.group(0)


def check_groups(part, radio, priv):
    saw = "saidTo(c, p.me)"
    if "m.t >= c.members[me].at" not in part or "inGroup(c, me) ?" not in part:
        refuse("saidTo no longer keeps what was said before somebody joined a group from them.")
    for name, want in (("sendDm", saw), ("reactDm", saw), ("readDmWith", saw), ("reportDm", "saidTo(await readConv("), ("listDms", "saidTo(c, me)"),
                       ("newFor", "saidTo(c, me)"), ("getDmImage", "saidTo(g, dmKey(")):
        if want not in fn(part, name):
            refuse(f"{name} reads a group without saidTo, so somebody could be shown what was said before they joined.")
    if "p.group && !inGroup(c, p.me) ? { error: 'which' }" not in fn(part, "changeConv"):
        refuse("changeConv no longer checks, inside the write, that somebody is still in the group.")
    for name in ("sendDm", "takeDm", "takeMineDm", "editDm", "reactDm", "setDmTimer", "addToGroup", "leaveGroup", "removeFromGroup",
                 "passGroup", "nameGroup", "muteGroup"):
        if "changeConv(p," not in fn(part, name):
            refuse(f"{name} writes to a group without changeConv, so somebody taken out could still write to it.")
    if "{ handle, at: 0, by:" not in part:
        refuse("askedIn puts somebody straight into a group. An invitation waits for its person's yes.")
    for name in ("makeGroup", "addToGroup"):
        if "askable(" not in fn(part, name) or "askedIn(" not in fn(part, name):
            refuse(f"{name} asks people without askable and askedIn.")
    may = fn(part, "mayAsk")
    if "shutBetween(who, p, s)" not in may or ".open && !" not in may:
        refuse("mayAsk lets somebody be asked who has blocked the asker, or who takes no messages and has accepted no conversation.")
    shape = fn(part, "shapeGroup")
    if re.search(r"\bat\s*:|byKey\s*:|\bkey\s*:|\.length|\.\.\.m\b|\bt\s*:", shape):
        refuse("shapeGroup sends a key, a time or a number. A group is shown as names.")
    for name in ("sweepDms", "forgetDms"):
        if "GROUP_MARK" not in fn(part, name) or "GROUP" not in fn(part, name):
            refuse(f"{name} leaves groups behind.")
    if "without(c, me, true)" not in fn(part, "forgetDms"):
        refuse("Forget me leaves what somebody wrote in a group.")
    if "now - t >= LIFE" not in fn(part, "groupDoc"):
        refuse("a quiet group is kept for ever, and who was in it with it.")
    if re.search(r"role\s*===?\s*'base'|\.roles\b", part[part.index("/* ── Groups ── */"):part.index("/* ── New to you")]):
        refuse("the groups' code treats a moderator differently. No moderator reaches into a group.")
    if "names(p, g.people);" not in radio:
        refuse("the radio no longer says who is in a group above its messages.")
    if 'id="groups"' not in priv:
        refuse("the privacy page has no section on groups (id=\"groups\").")


def main():
    lib = LIB.read_text()
    if "/* ── Direct messages" not in lib:
        raise SystemExit("REFUSING: lib.mjs has no Direct messages part (/* ── Direct messages). Put it back rather than letting this tool go quiet.")
    part = lib[lib.index("/* ── Direct messages"):lib.index("/* ── Pictures on the channel")]
    code = uncomment(part)

    for name in ("sendDm", "pairOf", "listDms", "setDmOpen", "unblockDm"):
        if "if (!forumReader(who)) return { error: 'claim' };" not in fn(part, name):
            refuse(f"{name} no longer refuses a username that is not claimed, first.")
    pair = fn(part, "pairOf")
    if "if (!acct) return { error: 'closed'" not in pair:
        refuse("pairOf no longer answers 'closed' for a handle nobody has claimed.")
    send = fn(part, "sendDm")
    if "if (blocks(theirs, who.handle)) return { error: 'closed' };" not in send:
        refuse("sendDm tells somebody blocked something other than 'closed', which says they were blocked.")
    if "if (!theirs.open) return { error: 'closed' };" not in send:
        refuse("sendDm starts a conversation with somebody who has not switched messages on.")
    if "if (c.from === p.me) return { error: 'waiting' };" not in send:
        refuse("sendDm lets whoever asked write more before their first message is answered.")
    if "blocks(theirs, who.handle)" not in fn(part, "readDmWith"):
        refuse("readDmWith no longer hides a block behind 'closed'.")
    shape = fn(part, "shapeDm")
    if re.search(r"\bby\s*:|\.\.\.\s*m\b", shape):
        refuse("shapeDm sends a sender's key, or spreads the whole message into an answer.")
    for name in ("readReports", "closeReport", "reportImage"):
        if "who.role !== 'base'" not in fn(part, name):
            refuse(f"{name} no longer refuses everybody but the base.")
    for name in ("readDmWith", "listDms", "takeDm", "editDm", "acceptDm", "rejectDm", "blockDm", "reportDm",
                 "putDmImage", "getDmImage"):
        if re.search(r"role\s*===?\s*'base'|\.roles\b", fn(part, name)):
            refuse(f"{name} treats a moderator differently. No moderator reaches into a conversation; a report is the one way.")
    if re.search(r"\.set(JSON)?\(\s*REPORTS", re.sub(r"export async function (reportDm|closeReport|sweepDms)\(.*?\n\}", "", code, flags=re.S)) \
            or re.search(r"updateDm\(REPORTS", re.sub(r"export async function (reportDm|closeReport|sweepDms)\(.*?\n\}", "", code, flags=re.S)):
        refuse("something other than reportDm, closeReport and the sweep writes to the moderators' desk.")
    # Pictures: accepted conversations only, the two people only, gone with their message.
    if "if (img && !c.open) return { error: 'accepted' };" not in send or "if (!was.open) return { error: 'accepted' };" not in send:
        refuse("sendDm lets a picture into a conversation nobody has accepted. A request is words only.")
    if "if (stick && !c.open) return { error: 'accepted' };" not in send or "if (stick && !was.open) return { error: 'accepted' };" not in send:
        refuse("sendDm lets a sticker into a conversation nobody has accepted. A request is words only.")
    if "if (!c.open) return { error: 'accepted' };" not in fn(part, "reactDm"):
        refuse("reactDm lets somebody react to a request instead of answering it.")
    if ".open) return { error: 'accepted' };" not in fn(part, "putDmImage"):
        refuse("putDmImage takes a picture for a conversation nobody has accepted.")
    get = fn(part, "getDmImage")
    # heldFiles: a message's picture, and a GIF's MP4 with its still (2026-11-08).
    if ".includes(dmKey(who.handle, who.since))" not in get or "c.messages.some((m) => heldFiles(m).includes(id))" not in get:
        refuse("getDmImage serves a picture to somebody outside its conversation, or after its message has gone.")
    if not re.search(r"const DM_IMG = 'dm-img/';", part):
        refuse("a conversation's pictures are not under dm-img/, where the channel's sweep never deletes them early.")
    if "dropDmImages(droppedImages(before.messages, after.messages), s)" not in fn(part, "updateConv"):
        refuse("updateConv no longer deletes the pictures a write let go of: one would outlive its message.")
    if "dropDmImages(" not in fn(part, "forgetDms"):
        refuse("forgetDms leaves a conversation's pictures behind.")
    sweep_fn = fn(part, "sweepDms")
    if "prefix: DM_IMG" not in sweep_fn or "prefix: REPORT_IMG" not in sweep_fn:
        refuse("sweepDms no longer sweeps a conversation's pictures, or a closed report's.")
    if "s.delete(REPORT_IMG + id)" not in fn(part, "closeReport"):
        refuse("closeReport leaves a reported picture behind.")
    if "pictureCheck(bytes)" not in fn(part, "putDmImage"):
        refuse("putDmImage no longer checks a picture the channel's way, so one could carry its camera data.")
    if "onAir(m, now, rule.life)" not in fn(part, "convDoc"):
        refuse("a conversation no longer drops every message past its two weeks on every read.")
    if "slice(-rule.keep)" not in fn(part, "convDoc") or "slice(-rule.keep)" not in fn(part, "updateConv"):
        refuse("a conversation keeps more messages than its rule (the desk's setting for direct messages).")

    # Disappearing messages (2026-10-29).
    timer = fn(part, "setDmTimer")
    if "if (!c.open) return { error: 'accepted' };" not in timer:
        refuse("setDmTimer sets a timer on a conversation nobody has accepted.")
    if "return { error: 'longer' };" not in timer:
        refuse("setDmTimer takes a timer no shorter than the desk's time for direct messages.")
    if re.search(r"next\.(?!timer\b)\w+\s*=|\bmessages\s*:|\bby\s*:|:\s*now\b", timer.split("return updateConv", 1)[-1]):
        refuse("setDmTimer writes something besides the timer: the messages already sent, or who set it or when.")
    if "timedRule(rule, next.timer)" not in fn(part, "updateConv"):
        refuse("updateConv no longer stamps new messages with the conversation's timer.")
    conv = fn(part, "convDoc")
    if "out.timer = d.timer" not in conv or re.search(r"out\.timer\w|timerBy|timerAt|timerT", part):
        refuse("a conversation keeps more about its timer than the days it is set to.")
    for name in ("setDmTimer", "timedRule", "convDoc", "updateConv"):
        if re.search(r"markRead|newFor|READS\b|'reads/", fn(part, name)):
            refuse(f"{name} reads what somebody has read. Disappearing messages run on a timer from when a message was sent, never on its being read.")

    da = re.search(r"export async function deleteAccount\(.*?\n\}", lib, re.S)
    if not da or "await forgetDms(acct.handle, acct.since, s);" not in da.group(0):
        refuse("deleteAccount in lib.mjs no longer deletes a username's messages.")
    if "forgetDms(who.handle, who.since)" not in (ROOT / "netlify/functions/cb-pets.mjs").read_text():
        refuse("Forget me (cb-pets.mjs) no longer deletes messages.")
    if "await sweepDms();" not in (ROOT / "netlify/functions/cb-midnight.mjs").read_text():
        refuse("the hourly sweep (cb-midnight.mjs) no longer sweeps messages.")
    for f in FUNCS:
        if not f.exists():
            refuse(f"{f.name} is missing.")
            continue
        src = f.read_text()
        if re.search(r"\bconsole\.", src):
            refuse(f"{f.name} logs something, and nothing a person sends is ever logged.")
        if "noindex" not in src:
            refuse(f"{f.name} no longer asks search engines not to index its answers.")

    cb = CB.read_text()
    begin, end = "/* ── Messages ─", "/* ── Your props ─"
    if begin not in cb or end not in cb:
        refuse("cb.js has lost its Messages part (/* ── Messages ─ ... /* ── Your props ─).")
        radio = ""
    else:
        radio = uncomment(cb[cb.index(begin):cb.index(end)])
    m = re.search(r"\.length\s*\+|\+\s*[\w.]+\.length\b|\bcount\b|\btotal\b|\bhow many\b|\bnumber of\b|\bunread\b|"
                  r"\bread receipt|(?<![\w-])seen(?![\w-])|\btyping\b", radio, re.I)
    if m:
        refuse(f"cb.js's Messages code has {m.group(0)!r}. Nothing counts messages and nothing says who read what "
               "or who is typing.")
    if re.search(r"setInterval|setTimeout|requestAnimationFrame", radio):
        refuse("cb.js's Messages code keeps a timer of its own. listen() is the only thing that asks the server.")
    if re.search(r"localStorage|sessionStorage|indexedDB", radio):
        refuse("cb.js's Messages code stores something in the browser. Nothing about a conversation is kept there.")
    if re.search(r"innerHTML|outerHTML|insertAdjacentHTML", radio):
        refuse("cb.js writes a message as markup from a string. A message's words are drawn into elements by md().")
    listen = re.search(r"Radio\.prototype\.listen = function \(\) \{.*?\n  \};", cb, re.S)
    if not listen or "this.dmTick()" not in listen.group(0):
        refuse("listen() no longer asks for messages while the Messages part is open.")
    if re.search(r"innerHTML|outerHTML|insertAdjacentHTML", uncomment(DESK.read_text())):
        refuse("desk.js writes something as markup from a string. A report's words are plain text.")
    if not re.search(r"show\.addEventListener\('click', function \(\) \{\s*show\.disabled = true;\s*fetch\('/cb/dm/reports'", DESK.read_text()):
        refuse("desk.js fetches a reported picture without a moderator pressing Show the picture.")
    if "this.dmPicBtn.hidden = !pics;" not in radio or "b.state === 'open'" not in radio:
        refuse("the radio offers Picture in a conversation nobody has accepted.")
    if "this.dmGoDraw(b, pics);" not in radio or "this.dmGoRow.hidden = !open;" not in radio:
        refuse("the radio offers disappearing messages in a conversation nobody has accepted.")
    if "this.dmStickBtn.hidden = !pics;" not in radio or "if (this.dmLive) acts.appendChild(this.reactBtn(" not in radio:
        refuse("the radio offers Sticker or React in a conversation nobody has accepted.")
    # Its call is beside its name (2027-01-02), only once accepted, and a group's join never rings by itself.
    shown = re.search(r"prototype\.dmCallShown = function.*?\n  \};", cb, re.S)
    if not shown or "this.calls && this.dmCallOk" not in shown.group(0) or "this.dmCallOk = pics;" not in cb:
        refuse("the radio has no Join the call beside a conversation's name, or offers it before the conversation is accepted.")
    if "me.dmCallJoin(me.dmWith, false, callB)" not in cb or ":not(.cb-chan-top, .cb-dm-name)" not in (ROOT / "cb.css").read_text():
        refuse("Join the call in a group rings everybody, or the chat page hides the row it is in.")
    sw = SW.read_text()
    if "d.kind === 'dm'" not in sw or "'/chat.html#cb=messages'" not in sw:
        refuse("cb-sw.js no longer shows a message's notification, or opens Messages from it.")

    # Sealed at rest (2026-10-25).
    for name, why in [("updateConv", "a conversation"), ("reportDm", "the reports"), ("closeReport", "the reports")]:
        if ", s, true)" not in fn(part, name):
            refuse(f"{name} writes {why} without sealing it.")
    if "updateDm(DM_SET + me, dmSetDoc, change, s, true)" not in part:
        refuse("somebody's switch and blocks are written without sealing them.")
    if "sealDmBytes(DM_IMG + id, bytes)" not in fn(part, "putDmImage"):
        refuse("putDmImage writes a picture without sealing it.")
    if "sealDmBytes(REPORT_IMG + rec.id" not in fn(part, "reportDm"):
        refuse("reportDm copies a picture onto the desk without sealing it.")
    if re.search(r"s\.setJSON\((?:p\.key|key|pairBlob|REPORTS|DM_SET)[^,]*, next", part):
        refuse("a conversation, a switch or the reports are written with setJSON and no seal.")
    if (len(re.findall(r"process\.env\.CB_DM_KEY(?!_OLD)\b", lib)) != 1 or lib.count("process.env.CB_DM_KEY_OLD") != 1
            or "keyRing(process.env.CB_DM_KEY, process.env.CB_DM_KEY_OLD)" not in fn(lib, "dmCipherKey")):
        refuse("CB_DM_KEY is read somewhere other than dmCipherKey.")
    if "CB_OFFICE_KEY" in fn(lib, "dmCipherKey"):
        refuse("direct messages are sealed with the office's key, not a key of their own.")
    for f in ("cb-dm", "cb-dm-image", "cb-dm-reports"):
        if "if (!dmReady()) return json(503" not in (ROOT / "netlify" / "functions" / f"{f}.mjs").read_text():
            refuse(f"netlify/functions/{f}.mjs does not shut without the key.")

    priv = (ROOT / "privacy.html").read_text()
    if 'id="messages"' not in priv:
        refuse("the privacy page (privacy.html) has no section on direct messages (id=\"messages\").")
    elif "not end-to-end encrypted" not in priv:
        refuse("the privacy page no longer says direct messages are not end-to-end encrypted.")
    elif "sealed at rest" not in priv:
        refuse("the privacy page does not say direct messages are sealed at rest.")
    check_groups(part, radio, priv)
    if 'id="disappearing"' not in priv or "screenshot" not in priv[priv.find('id="disappearing"'):][:3000]:
        refuse("the privacy page has no section on disappearing messages (id=\"disappearing\") saying they stop no screenshot.")
    if 'id="messages"' not in (ROOT / "cb-guide.html").read_text():
        refuse("the CB guide (cb-guide.html) has no section on messages (id=\"messages\").")

    if problems:
        print("REFUSING:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print("messages: claimed at both ends, a block that says nothing, sealed at rest, moderators only through a report, never counted")


if __name__ == "__main__":
    main()
