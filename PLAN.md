# ouro-packs: plan

The pack library of the Ouro ports (rule 8 of `../CLAUDE.md`): fans submit
datasets, MetalSnake reviews each one and approves or rejects it, players
install approved datasets from inside the game. Free of charge; nothing is
sold.

Status: phase 1 under way: the crate `ouro-pack` (ouro-framework) checks packs; no port
reads them with it yet. Open decisions are marked **(decide)**.

## The way: a GitHub repository, no server of our own

Decided 2026-12-10. Submissions go to a public GitHub repository
`ouro-packs`; approval is the merge; GitHub Actions check packs and
publish the index; the existing `notify` workflow reminds of waiting
submissions. An own server
(upload page, accounts, mail) was planned first and is kept as a fallback
below, for when GitHub's limits get in the way.

Why:

- No server to run: no accounts, no mail, no backups, no upload endpoint
  to secure, no review page to build. GitHub shows submitted pictures in a
  pull request and compares two versions of a picture.
- Uploaded content, accounts and IP addresses are GitHub's: no own privacy
  policy, terms of use or report form for a server (see "Legal").
- The ports already depend on GitHub (releases, the Homebrew tap).

What it costs:

- Submitters need a GitHub account.
- An issue attachment is limited to 25 MB; larger packs come as a pull
  request from a fork **(check the current limits when building)**.
- An attached zip is public through its link at once, before the review.
  It is not in the index, so the game never offers it: "approved" means
  "in the index", not "visible".

## What the user asked for, and how

| Asked for | How |
|---|---|
| Users upload packs | an issue form with the zip attached; or a pull request |
| ntfy at once after an upload | none: the daily digest of `notify` is enough (decided 2026-12-10) |
| Approve or remove | merge the pull request / close it with a comment; remove later by a revert |
| Daily reminder after a day | the existing `notify` workflow, extended |
| Players install approved packs | the game reads the index and downloads from the releases |

## 1. The dataset format comes first

The checks and the game both read it, so it has to exist before either.
Today a dataset is a zip with a `pack.txt` (`name`, `game`); "the
dataset's own config file (licence, version, limits) is still to come"
(Quagmire NOTES.md).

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

- **Issue form** (`.github/ISSUE_TEMPLATE/pack.yml`): pack name, game,
  licence, a box "the content is mine or I may share it under this
  licence", the zip attached; it labels the issue `pack`. For people who
  have never made a pull request.
- An Action on the new issue downloads the zip, runs the checks and
  answers in the issue: the errors, or a pull request that adds the pack
  (`packs/<game>/<id>/<version>/` with its manifest and files), linked to
  the issue.
- **Pull request** directly, for large packs and for people who know git.
  The same checks run on it.
- Updates: a new version is a new submission; the approved one stays
  until the new one is merged.

## 4. Safety

Actions and every player's game unpack files from strangers.

- Limits: 50 MB per pack (decided 2026-12-10; above the 25 MB of an issue
  attachment only by pull request), a size per file, number of files,
  unpacked size (zip bombs).
- Paths: no `..`, no absolute paths, no links (zip slip), in the Action
  and again in the game.
- Allowlist of types: PNG, WAV, FLAC, OGG, text. No programs, no scripts.
  Pictures and sounds are decoded once to catch broken or disguised files.
- The Actions: a submitted pack is data, never run. Workflows on
  `pull_request_target` and `issues` run with the repository's secrets, so
  they never check out or execute the submitted branch, and the issue's
  text reaches shell commands only through environment variables, never
  pasted into the script (script injection).
- The index lists the SHA-256 of every pack; the game checks it after the
  download. A signed index (ed25519, public key built into the game) is a
  later step.

## 5. Review

- In the pull request: the manifest, the file list, the pictures (GitHub
  shows them; an update shows old and new side by side). Sounds: the
  Action can attach a short listing (length, format); playing them means
  downloading.
- Approve: merge. Reject: close with a comment giving the reason.
- Remove an approved pack (a complaint, a licence problem): a revert; it
  leaves the index and its zips (every version) are deleted from the
  releases (decided 2026-12-10; a link to them would still work
  otherwise). Players who installed it keep their copy; the game shows "no
  longer in the library".
- What to look for: the originals' files (copyright of the original
  games), content without the rights, offensive content.

## 6. Notifications (ntfy)

The existing `notify` repository sends one digest a day (06:17 UTC) of
the GitHub notifications since its last run, for the own repositories. A
new submission (an issue or pull request in `ouro-packs`) is in the next
digest, once. Decided 2026-12-10: that digest is enough, no message at once.

- **New submissions** are in the next digest. The account has to watch
  `ouro-packs` (whoever creates a repository watches it), or the issues of
  others make no notification.
- **Reminder while waiting**: the digest reports a submission once and
  then forgets it. `notify.py` gets a second part: every open submission
  in `ouro-packs` older than 24 hours (one API call for open issues and
  pull requests with the label `pack`), in every digest until handled.
  The reminder lives in one place, with the rest of the daily news.

## 7. Publishing

- On merge, an Action builds the pack's zip, uploads it as a release
  asset (tag `<game>-<id>-<version>`; packs are not served from git, which
  refuses files over 100 MB and grows with every binary), and rebuilds the
  index.
- The index: one JSON file on GitHub Pages of the repository: per pack
  id, kind, name, author, licence, game, game versions, version, size,
  SHA-256, the URLs of the zip and the preview picture.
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
   command-line tool; the ports read it (old packs with `pack.txt` still
   load). Tests with planted bad zips.
2. **Repository**: issue form, check Action, Action that turns an issue
   into a pull request, publish on merge, index on Pages; the reminder in
   `notify.py`. Tried with test packs.
3. **In the game**: the "Get packs online..." screen in `ouro-ui`,
   install and updates, mods first (they exist today), first in one port,
   then the others.
4. **Level packs**: each port's game library gets entries for them, with
   their own records and saves; needs a level format per port that fans
   can write (S.C.Out and Harry have editors in the original).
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
