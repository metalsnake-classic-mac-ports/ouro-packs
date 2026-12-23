# ouro-packs: plan

The pack library of the Ouro ports (rule 8 of `../CLAUDE.md`): fans submit
packs, MetalSnake reviews each one and approves or rejects it, players
install approved packs from inside the game. Free of charge; nothing is
sold.

This file holds what is still to do and why the library is built this way.
How it is used and maintained is in [README.md](README.md); the pack format,
its checks and what each port can load are in [FORMAT.md](FORMAT.md).

## Status (2026-12-23)

| Phase | State |
|---|---|
| 1. Format: manifest, checks, command-line tool (`ouro-pack`) | done |
| 2. Repository: issue form, check, review and remove workflows, index, reminder | done; tried end to end with a test pack on 2026-12-10 (issues #1, #2) |
| 3. "Get packs online..." in the games | Quagmire and Sammy: released (0.2.0); Harry: on `main`, not released; S.C.Out: open |
| 4. Level packs | Harry: world packs play, on `main`, not released; Quagmire and S.C.Out: open |
| 5. Later | open |

The index is still empty: no fan pack has been approved yet.

## Next

- [ ] Harry's catalogue in `catalogue/` with its next release
      (`tools/catalogues.sh` writes it), then a first Harry pack from the
      submission to the installed pack
- [ ] S.C.Out loads packs and offers "Get packs online..." (phase 3)
- [ ] Level packs for Quagmire and S.C.Out (phase 4): a level format per
      port that fans can write, entries of their own in the game library,
      records and saves of their own
- [ ] A signed index (phase 5): ed25519, the public key built into the game
- [ ] A server of our own (phase 5), only if GitHub's limits get in the way
      (see "Fallback")

## Why a GitHub repository

Decided 2026-12-10. Submissions are issues, approval is a comment of the
maintainer, GitHub Actions check the packs, make the releases and keep the
index.

- No server to run: no accounts, mail, backups, upload endpoint or review
  page.
- Uploaded content, accounts and IP addresses are GitHub's: no privacy
  policy, terms of use or report form of our own (see "Legal").
- The ports already depend on GitHub (releases, the Homebrew tap).

What it costs:

- Submitters need a GitHub account.
- An issue attachment is limited to 25 MB; larger packs (up to 50 MB) come
  as the link to a release of the submitter's own repository.
- An attached zip is public through its link at once, before the review. It
  is not in the index, so no game offers it: "approved" means "in the
  index", not "visible".

The Atari ST ports have a library of their own, built the same way
(`metalsnake-classic-atarist-ports/ouro-packs`). `ouro-pack` knows which
library a game asks.

## Decisions

### Submitting and review

- **No pull requests; a pack never goes into git.** Git keeps every file for
  ever, and a pack removed after a complaint must be gone. Packs are release
  files, which can be deleted; the repository holds only the index and the
  catalogues.
- **Approval names the zip** by the first 12 hex digits of its SHA-256: if
  the submitter changed the zip after the review, the approval is refused.
- **An update is a new submission.** The approved version stays until the new
  one is approved, and older versions stay in the index, so a player with an
  older port gets the newest version that fits it.
- **Removing deletes every version's release.** Players who installed the
  pack keep their copy; the game lists it as withdrawn.
- **What the review looks for:** files of the original games, content without
  the rights, offensive content. A mod is looked at, a level pack has to be
  played.
- **Notifications:** the daily digest of the `notify` repository is enough,
  no message at once. It names a new submission once, and repeats those
  waiting longer than 24 hours until they are approved or rejected.

### Mods and level packs

- **A mod** replaces graphics, sounds or music; the game stays the same.
  Several can be on; where two replace the same file, the later in the list
  wins.
- **A level pack** brings its own levels, and may bring graphics and sounds
  with them: a new game on the original's engine, with its own level
  selection, records, deaths, Continue and timeline.
- **Order of the files:** the game's pack, then the mods switched on, then
  the level pack's own files. Mods apply to level packs too, but do not know
  a level pack's own pictures, so these win.

### Safety

Actions and every player's game unpack files from strangers.

- The game runs the same checks as the library (sizes, paths, file types,
  every picture and sound decoded once; FORMAT.md, "Checks") and compares the
  download with the index's SHA-256.
- A submitted pack is data, never run. Workflows on issues and comments have
  a token that can write, so the text of an issue or comment reaches the
  steps only through environment variables, never pasted into a script.
  `tools/submission.py` takes from it nothing but a link or a command of a
  fixed pattern.
- Text from a pack (its name, its problems) is shown in comments without
  Markdown, HTML or mentions.

### In the game

- The game goes online for packs only on the screen "Get packs online...",
  which shows the library's address on GitHub. No tracking; GitHub counts
  the downloads of a release.
- Without a connection nothing else in the game is affected.

## Legal

Not legal advice. GitHub hosts the submissions and the accounts and handles
reports of illegal content on its site. What stays:

- MetalSnake chooses what goes into the library and the games offer it: a
  curated library may count as content made one's own, so the review for
  copyright and licences stays.
- The question of an Impressum is the same as for the ports' repositories.
- The submission form asks for the rights to the content; README.md says how
  to report a pack.

## Fallback: a server of our own

If the GitHub account or the size limits keep fans away: an upload page on
our own domain (Rust with axum, SQLite, Caddy for HTTPS), login by a mailed
link, a review page, ntfy messages from the program. The index keeps its
format, so the games need only its new address. The legal duties of a host
come with it: Impressum, privacy policy, terms of use, a report form and
reasons for removals (EU Digital Services Act).
