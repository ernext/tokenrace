# TokenRace Results Registry

Public, community-powered registry of local LLM inference benchmarks measured
with [TokenRace](https://github.com/ernext/tokenrace). This folder becomes the
repository **ernext/tokenrace-results**: every submission is a pull request with
one JSON file, CI validates it, and every merge regenerates `index.json`, which
the TokenRace app reads to draw community charts (section «Community»).

**Results are self-reported and unverified.** The registry makes them
*comparable* (same measuring code, hashed workloads, machine passport), not
*certified*. Every row links back to the commit it came from.

## Layout

```
runs/YYYY/MM/<github-user>-<YYYYMMDD>-<HHMMSS>.json   one file per submission
schema.json                                           the file contract (v1)
tools/validate.py                                     CI validator (stdlib only)
tools/build_index.py                                  regenerates index.json
index.json                                            flat rows, read by the app
```

## Submitting results

**With the app (recommended).** In TokenRace ≥ 1.1 run your tests, open
*Share these runs* and either press **Push to GitHub** (one-click: device-flow
login, the app opens the pull request for you) or copy the JSON file and follow
the on-screen steps.

**By hand.** Fork this repository, add the JSON file at the path the app shows
(`runs/YYYY/MM/<you>-<date>-<time>.json`), paste the content, propose the change.
CI comments what is wrong, if anything; edit the file in your pull request to fix it.

## Comparability rules

- Runs are comparable only with the same `prompt_hash_params` **and**
  `hash_version` (the app filters this for you).
- `estimated: true` rows counted tokens from chunks instead of `usage`;
  `hw_estimated: true` means some hardware field was guessed. Both flags stay
  visible, never silently dropped.
- The `url` field of the CSV (which may contain private hostnames) is excluded
  from submissions by design.

## License

Code in this repository: MIT (same as TokenRace). **Data** in `runs/` and
`index.json`: CC-BY-4.0 — attribution is by GitHub handle, which travels with
every row.

## Bootstrapping the repository (maintainer)

From a clone of the TokenRace repository:

```bash
mkdir tokenrace-results && cd tokenrace-results && git init
cp -r <tokenrace>/registry/. .
mkdir -p runs && touch runs/.gitkeep
git add -A && git commit -m "Registro risultati TokenRace"
gh repo create ernext/tokenrace-results --public --source . --push
```
