# ouro-packs: plan

The pack library of the Ouro ports (rule 8 of `../CLAUDE.md`): fans submit
datasets, MetalSnake reviews each one and approves or rejects it, players
install approved datasets from inside the game. Free of charge; nothing is
sold.

Status (2026-12-10): phase 1 done (the format, the crate `ouro-pack`,
Quagmire loads packs with it, its catalogues are here); phase 2 live on
GitHub and tried once end to end with a test pack (issues #1, #2: check,
reject, approve with a wrong and the right hash, remove); the reminder in
`notify` is pushed. Phase 3 done in Quagmire and released with it
(Quagmire 0.2.0, framework v0.4.0, 2026-12-10): the screen "Get packs
online..." (ouro-ui `online`), fetching with ouro-pack's feature
`online`, install and update; tried live against a local library
(`OURO_PACKS_INDEX`) and the real, empty index; packs installed from
the library that it no longer has are listed as withdrawn (on this screen
only: the game goes online nowhere else, but for online leaderboards,
allowed since 2026-12-22, none yet). Since then (on `main`, not
released): Quagmire takes high-res mods (scale 2 and 4); Harry reads
packs with `ouro-pack` - world packs (kind `levels`, the first level
packs a port plays, each with its own records and saves) and graphics
mods, both converted from the original's fan files on its WORLDS page.
Since 2026-12-20 (on `main`): "Get packs online..." in Harry, on its
WORLDS page, offering world packs and graphics mods; the screen's
threads are shared now (ouro-ui `get_packs`, Quagmire uses them too).
Next: Harry's catalogue here with its next release (`tools/catalogues.sh`
writes it), then S.C.Out (phase 3); level packs for Quagmire and S.C.Out
(phase 4).
Open decisions are marked **(decide)**.

## The way: a GitHub repository, no server of our own

Decided 2026-12-10. Submissions are issues in a public GitHub repository
`ouro-packs`; approval is a comment of the maintainer; GitHub Actions
check packs, make the releases and keep the index; the existing `notify`
workflow reminds of waiting submissions. An own server
(upload page, accounts, mail) was planned first and is kept as a fallback
below, for when GitHub's limits get in the way.

Why:

- No server to run: no accounts, no mail, no backups, no upload endpoint
  to secure, no review page to build.
- Uploaded content, accounts and IP addresses are GitHub's: no own privacy
  policy, terms of use or report form for a server (see "Legal").
- The ports already depend on GitHub (releases, the Homebrew tap).

What it costs:

- Submitters need a GitHub account.
- An issue attachment is limited to 25 MB; larger packs (up to 50 MB)
  come as the link to a release of the submitter's own repository
  **(check the current limits when it goes live)**.
- An attached zip is public through its link at once, before the review.
  It is not in the index, so the game never offers it: "approved" means
  "in the index", not "visible".

## What the user asked for, and how

| Asked for | How |
|---|---|
| Users upload packs | an issue form with the zip attached (or linked from their own release) |
| ntfy at once after an upload | none: the daily digest of `notify` is enough (decided 2026-12-10) |
| Approve or remove | a comment `/approve <hash>` or `/reject <reason>`; remove later by the workflow `remove` |
| Daily reminder after a day | the existing `notify` workflow, extended |
| Players install approved packs | the game reads the index and downloads from the releases |

## 1. The dataset format comes first

The checks and the game both read it, so it has to exist before either.
Before 2026-12-10 a dataset was a zip with a `pack.txt` (`name`,
`game`), without licence, version or limits; the manifest below
replaced it (done: FORMAT.md).

- A manifest per dataset, the same for all ports: id, name, author,
  licence (SPDX id), version (SemVer), its kind (below), game and game
  version range, what it replaces, its own limits, a description, a preview
  picture.
- Written once in Rust, in `ouro-framework` (a crate, e.g. `ouro-pack`):
  parsing, the checks (allowed file types, sizes, paths), the index format.
  The Actions run it as a small command-line tool; the game links it. Both
  then agree on what a valid pack is.

## 2. Two kinds of packs

- **Mod**: replaces the game's graphics, sounds or music; the game stays
  the same. In the game library it sits under its game and is switched on
  or off (as today's datasets). Several can be on; where two replace the
  same file, the later in the list wins, and the library shows the order.
- **Level pack**: brings its own levels, and may bring its own graphics
  and sounds with them: a new game on the original's engine. In the game
  library it is an entry of its own under its game, with its own level
  selection, records, deaths, Continue and timeline (rules 3 to 5), kept
  apart from the original's. Harry's custom worlds (`Hwld`) are level
  packs. A level pack that goes past the original's limits (rule 8) needs
  a port version that can do it: its game version range says which.
- Mods of a game apply to its level packs too. Order of the files
  (decided 2026-12-10): the game's pack, then the mods switched on, then
  the level pack's own files (a mod does not know the level pack's
  pictures, so these win).
- Review differs: a mod is looked at, a level pack has to be played.

## 3. Submitting

No pull requests (proposed 2026-12-10): a pack's content never goes into
git. Git keeps every file for ever; a pack removed (a copyright complaint)
must be gone, and only its release can be deleted. The repository holds
only `index.json` (its history is the record of what was approved and
removed) and the catalogues.

- **Issue form** (`.github/ISSUE_TEMPLATE/pack.yml`): the zip attached (or
  the link to it in a release of the submitter's own GitHub repository),
  notes for the review, two boxes: the rights to the content, none of the
  originals' files. It labels the issue `pack`. Name, version, game and
  licence are in the pack's `pack.toml`.
- **check.yml**, on a new or edited submission: downloads the zip (only a
  link of these two patterns, at most 50 MB), runs `ouro-pack check`
  against the newest catalogue of its game in its port range, and answers
  in the issue: the manifest, the problems, the files it replaces, and for
  a pack that passed the command to approve it. Labels `checked` or
  `problems`.
- Updates: a new version is a new submission; the approved one stays in
  the library until the new one is approved.

## 4. Safety

Actions and every player's game unpack files from strangers.

- Limits: 50 MB per pack (decided 2026-12-10; above the 25 MB of an issue
  attachment by a link to the submitter's release), a size per file,
  number of files, unpacked size (zip bombs).
- Paths: no `..`, no absolute paths, no links (zip slip), in the Action
  and again in the game.
- Allowlist of types: PNG, WAV, FLAC, OGG, text. No programs, no scripts.
  Pictures and sounds are decoded once to catch broken or disguised files.
- The Actions: a submitted pack is data, never run. Workflows on issues
  and comments run with a token that can write, so the issue's and the
  comment's text reach the steps only through environment variables, never
  pasted into the script (script injection), and `tools/submission.py`
  takes from them nothing but a link or a command of a fixed pattern. Text
  from a pack (its name, its problems) is shown in comments without
  Markdown, HTML or mentions.
- The index lists the SHA-256 of every pack; the game checks it after the
  download. A signed index (ed25519, public key built into the game) is a
  later step.

## 5. Review

- Look at the pack: the answer of the checks in the issue, and the pack
  itself in the game (game library, "Add from a file...": the game runs the
  same checks; the mod switched on shows what it changes).
- Approve: comment `/approve` and the first 12 hex digits of the zip's
  SHA-256, as the checks' answer gives them (**review.yml**). The hash
  names the zip reviewed: if the submitter changed it since, the approval
  is refused. It downloads and checks the zip again, makes the release
  `<game>-<id>-<version>` with the zip and its preview, adds it to
  `index.json` (a commit), closes the issue (label `approved`).
- Reject: comment `/reject` and the reason; the issue is closed with it
  (label `rejected`).
- Only the repository's owner or members can do either.
- Remove an approved pack (a complaint, a licence problem): Actions →
  remove → Run workflow with its id and the reason (**remove.yml**). It
  leaves the index and its releases (every version) are deleted with their
  files and tags (decided 2026-12-10). Players who installed it keep their
  copy; the game shows "no longer in the library".
- What to look for: the originals' files (copyright of the original
  games), content without the rights, offensive content.

## 6. Notifications (ntfy)

The existing `notify` repository sends one digest a day (06:17 UTC) of
the GitHub notifications since its last run, for the own repositories. A
new submission (an issue in `ouro-packs`) is in the next
digest, once. Decided 2026-12-10: that digest is enough, no message at once.

- **New submissions** are in the next digest. The account has to watch
  `ouro-packs` (whoever creates a repository watches it), or the issues of
  others make no notification.
- **Reminder while waiting**: the digest reports a submission once and
  then forgets it. So `notify.py` also lists every open issue labelled
  `pack` in `ouro-packs` older than 24 hours, in every digest until it is
  approved or rejected (written 2026-12-10; a digest goes out for these
  alone too).

## 7. Publishing

- On approval, the release `<game>-<id>-<version>` with the zip
  (`<id>-<version>.zip`) and its preview (`<id>-<version>-preview.png`).
  Release files: up to 2 GB each, not in git.
- The index: `index.json` in the repository, read by the games from
  `https://raw.githubusercontent.com/metalsnake-classic-mac-ports/ouro-packs/main/index.json`
  (no GitHub Pages needed). Per pack id, kind, name, authors, licence,
  game, and per version the port range, size, SHA-256, the URLs of the zip
  and the preview, the day it was approved.
- An update keeps the older versions in the index and the releases: a
  player with an older port gets the newest version that fits it.

## 8. In the game

The framework already has the row "Get packs online..." in the game
library (`ouro-ui/library.rs`, `Action::Online`); its screen is open in
`ouro-framework/TODO.md`.

- Fetch the index, keep the packs for this game and version, show mods
  and level packs apart, with name, author, licence, size, preview,
  description.
- Install: download, check the SHA-256, unpack with the same checks, put
  it into the packs folder, add it to the library. A level pack is a new
  entry there; a mod is switched on at once or not by an option in the
  settings (default: on, the player installed it to use it).
- Updates: show when a newer approved version exists.
- Offline: the row is dim (`Library::online`), nothing breaks.
- The game says that "Get packs online..." connects to GitHub. No
  tracking; GitHub counts the release downloads.

## Legal

Not legal advice. GitHub hosts the submissions and the accounts and
handles reports of illegal content on its site. What stays:

- MetalSnake chooses what goes into the library and the game ships it: a
  curated library may count as content made one's own, so the review for
  copyright (above all the originals' files) and licences stays.
- The question of an Impressum is the same as for the ports' repositories
  today.
- The repository's README says how to report a pack (an issue), and the
  submission form asks for the rights to the content.

## Phases

1. **Format**: the manifest and its checks in `ouro-framework`, with a
   command-line tool; the ports read it. Tests with planted bad zips.
   Done for Quagmire and Sammy.
2. **Repository**: issue form, check, review and remove workflows, the
   index; the reminder in `notify.py`. Done; tried with a test pack
   (synthetic pictures, no game content) on 2026-12-10.
3. **In the game**: the "Get packs online..." screen in `ouro-ui`,
   install and updates, mods first (they exist today), first in one port,
   then the others. Done in Quagmire (0.2.0) and Harry (on `main`,
   2026-12-20); S.C.Out open.
4. **Level packs**: each port's game library gets entries for them, with
   their own records and saves; needs a level format per port that fans
   can write (S.C.Out and Harry have editors in the original). Begun in
   Harry: its world packs (converted custom worlds) play with their own
   records and saves on its WORLDS page.
5. **Later**: a signed index; an own server (below) if GitHub's limits
   bite.

## Fallback: an own server

If the GitHub account or the size limits keep fans away: an upload page
on the own domain (Rust with axum, SQLite, Caddy for HTTPS), login by a
mailed link, a review page, the same ntfy messages from the program. The
index keeps its format, so the game does not notice the change. Then the
legal duties of a host come back: Impressum, privacy policy, terms of
use, a report form and reasons for removals (EU Digital Services Act).

## Open decisions

None at the moment.
