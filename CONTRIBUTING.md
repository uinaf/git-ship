# Contributing

You need Clang 19 or newer and [mise](https://mise.jdx.dev), which installs
[Blood](https://github.com/anomalyco/blood).

```sh
mise trust && mise install
tests/lock.sh                           # fetch Blood's own packages
blood check && blood test
tests/build.sh                          # dist/git-ship, and dist/lab with the scenarios
dist/lab run dist/git-ship              # fake gh and glab
dist/lab run dist/git-ship --clients    # real ones, Linux, binds port 443
dist/lab mutants                        # the scenarios must catch each bug
```

Pull requests run the fake clients. To test real clients and known bugs
before merging, [rehearse a release](docs/releasing.md) on your branch.

Tests need no account or external network. For an isolated run, use **only a
throwaway Debian 12 x86_64 machine**. As root, run `tests/guest.sh fetch`
online, then `tests/guest.sh prove`. The [script](tests/guest.sh) replaces
`/srv/git-ship`. Its offline build and tests refuse a network route or
credential. Destroy the machine afterwards.

Renovate updates Blood in `mise.toml` and `mise.lock`. Nothing else pins it.

## Measure watch locally

Build the lab and each revision separately with `BLOOD_CPU=generic mise exec -- blood build -o <output>`.
Build the lab from `tests/lab`. Use the same pinned compiler for all builds.
For each build, save the commit, source hashes before compilation, flags,
tool versions and exit status. Record host load and the measurement exit
status with the JSON lines. On an idle Mac or Linux host with `/usr/bin/time`,
run from the repository root:

```sh
dist/lab measure dist/baseline dist/candidate dist/restored > watch.jsonl
```

Use separate paths. Rebuild the baseline from clean source for `restored`.
Identical binary hashes are fine. To check the detector, apply
[the duplicate page mutation](tests/lab/mutants.blood) only to the candidate
and pass `--extra-page`. Each follow-up page must then appear twice per poll.
The [script](tests/lab/pages.blood) makes only the final required check fail.
Use `--checks=501` to exercise five follow-up pages instead of one.

By default, 101 checks run with no injected delay. For a separate synthetic
control, `--delay=25` or `--delay=60` adds that many milliseconds per API
request to every build. The difference includes the extra configured waits.
It does not measure network latency. The initial watch has no poll wait.
Each resume uses its own cursor and waits one configured 30 ms interval
before the review appears. The log gives configured waits, not actual sleep times.
The [runner](tests/lab/measure.blood) checks each result before comparing
30 alternating pairs. Wall time includes client startup and waits. The log
separates first calls, client startup, configured waits and request traces.
Summary arrays give the lower quartile, median and upper quartile.
Withhold claims if either baseline repeat or restoration shifts by 10 ms
or more. A slowdown needs a lower 95% bootstrap bound above both 10 ms and
the observed baseline noise. Exit 1 means a mismatch, an incomplete or noisy
comparison, a slowdown, or a missed `--extra-page` control. Exit 0 requires
no detected slowdown in ordinary mode, or a detected slowdown in both
workloads with `--extra-page`. An inconclusive result cannot establish parity.

Timing uses fake clients only. The Release workflow checks ordinary scenarios with real
clients on loopback. Only the fake client can signal that it has hung for
the interruption test. Neither mode establishes [live behavior](https://github.com/uinaf/git-ship/issues/35).
