# Homebrew diagnostics and maintenance

Use installed command help and the [Homebrew manual](https://docs.brew.sh/Manpage) as the authority. Formulae and casks have different lifecycle, dependency and removal semantics. Avoid changes to Homebrew-owned files outside Homebrew.

## Inventory and diagnose

Run only when Homebrew is available. Examples assume a POSIX-compatible shell. These are inspection commands; Homebrew may refresh local cache/metadata for some operations. Disclose any network access; use the existing metadata for offline work and flag staleness.

```sh
brew --version
brew --prefix
brew list --versions
brew tap
brew doctor
brew outdated --greedy
brew autoremove --dry-run
brew cleanup --dry-run
```

For a single formula, inspect `brew info FORMULA`, `brew uses --installed --recursive FORMULA`, `brew deps FORMULA`, and executable paths (`command -v TOOL`, `type -a TOOL`). Substitute confirmed names. Check `brew services list` for server software and inspect its data directory without reading records. For a cask use `brew info --cask CASK`, confirm actual app location and whether the user needs its GUI. Do not assume shell history represents GUI usage.

If a cask is deprecated, research successors (migration.md). An apparently stale cask record needs confirmation that no app is still installed or in use. Try ordinary uninstall first only after approval; force flags are exceptional and require understanding exact effects. No `--zap` by default.

## Linkage and multiple versions

Inspect actual symlink ownership and library versions under the discovered prefix. `brew link --dry-run FORMULA` previews links; examine conflicts, not just the count. Do not force or overwrite an existing library to silence a warning. Keg-only formulae and multiple major versions can be valid. Reverse dependency output does not include all manually built tools.

`brew linkage --test FORMULA` checks missing libraries; `--strict` additionally treats undeclared dependencies as failures. This developer command can turn on Homebrew developer mode. Check `brew developer state` before it; disclose and obtain approval for this state change, restore the original setting afterward if it changed. If that setting was already on, leave it on. A successful linkage test does not exercise all functionality.

If a runtime links against an older library ABI, find a compatible supported package update or rebuild. Do not create fake compatibility dylib symlinks. Test the actual affected module (e.g., R Tcl/Tk) afterward.

## Update or remove, after approval only

Review package metadata, upgrade candidates, release notes, pins and the impact of major upgrades. Consider whether installed-on-request packages are still needed. Resolve user-facing names to formula names first (for example the `kubectl` command comes from the `kubernetes-cli` formula; check `brew info`). To protect a tool from `brew autoremove`, do not assume `brew install NAME` records intent: on a tested install it only printed an already-installed warning. Compare `brew list --installed-on-request` before and after any approved change, or keep the tool in a Brewfile, and leave autoremove as preview-only. Preview the exact upgrade when the installed version supports it. Prefer one selected formula or cask; never blindly run `brew upgrade --greedy` or accept an unexpected upgrade plan. Cask auto-updates and external data need separate consideration.

For approved targeted changes, Homebrew documents `HOMEBREW_NO_AUTOREMOVE=1` to suppress automatic removal of unused dependencies during cleanup and uninstall. It can also be scoped to an upgrade as a precaution against its cleanup. It does not guarantee that upgrades cannot change dependencies or remove old versions. If the installed version does not recognize it, stop and check the manual.

```sh
# Examples ONLY after user approves the exact target and preview.
HOMEBREW_NO_AUTOREMOVE=1 brew upgrade FORMULA
HOMEBREW_NO_AUTOREMOVE=1 brew uninstall FORMULA
HOMEBREW_NO_AUTOREMOVE=1 brew uninstall --cask CASK
```

No auto-removal. Review `brew autoremove --dry-run`, protect needed CLIs and verify their package registration; no-reverse-dependencies does not mean unneeded. Do not automatically untap an untrusted source; confirm provenance, dependencies and the user's intent first.

## Read-only audit hygiene

For audit-only runs set `HOMEBREW_NO_AUTO_UPDATE=1` and `HOMEBREW_NO_ANALYTICS=1` on every `brew` command so inspection does not refresh metadata, and report the metadata date as a coverage limit. Previews such as `brew link --dry-run FORMULA` can print thousands of lines: redirect the full output to a local file with its exit status, then search it for conflict, overwrite and error lines and report counts, rather than piping through `tail`.

## Storage and recurring use

`brew cleanup --dry-run` or `brew cleanup --prune=all --dry-run` can preview old files and cached downloads. The latter also discards recent downloads, increasing future download time and losing potentially useful recovery archives. Review all proposed categories and apply the corresponding cleanup only after approval. Do not pipe a preview through `tail` without also retaining its errors and full plan for review.

For a recurring routine, prefer `brew update` (approved metadata refresh), `brew outdated --greedy`, `brew autoremove --dry-run`, `brew cleanup --dry-run`, `brew doctor`, and an approved `brew vulns --list-skipped` scan. Do not make unattended removals or upgrades the default. Preserve the user's shell shortcuts and back up/validate any approved shell config edit.

## Verify

Check `brew list --versions`, `brew doctor`, and the relevant executable/module/workflow. Re-scan for advisories using the same coverage. Document warnings that remain intentionally and explain why. See [Homebrew vulnerability management](https://docs.brew.sh/Homebrew-Vulnerability-Management) and security.md.
