# Linux workstation checks

**Status: not yet verified on a real Linux host.** These commands come from upstream docs and are untested here. Before running any of them, confirm the flag exists in the installed `--help` or `man` page. Treat the output as evidence, not as proof.

## Identify the host first

```sh
. /etc/os-release && printf '%s %s\n' "$ID" "$VERSION_ID"
uname -m
command -v apt dnf yum pacman zypper apk nix brew snap flatpak
```

- Pick the package manager that actually owns the package. Ask `dpkg -S PATH`, `rpm -qf PATH` or `pacman -Qo PATH`.
- Inside WSL, a container or a VM, the host is not the target. Say which one you inspected.
- Homebrew on Linux lives under `/home/linuxbrew/.linuxbrew` by default. Read [homebrew.md](homebrew.md), but discover the prefix with `brew --prefix`.

## Read-only inventory

Use the preview or simulate mode of the owning manager. Do not refresh metadata unless the user agrees, because refreshing uses the network and may need root.

| Manager | Installed / manual | Updates (cached) | Preview a removal |
| --- | --- | --- | --- |
| apt (Debian, Ubuntu) | `apt list --installed`, `apt-mark showmanual` | `apt list --upgradable` | `apt-get -s autoremove` |
| dnf (Fedora, RHEL) | `dnf list --installed`, `dnf repoquery --userinstalled` | `dnf check-update` (refreshes metadata) | `dnf autoremove --assumeno` |
| pacman (Arch) | `pacman -Q`, `pacman -Qe` | `checkupdates` (pacman-contrib) | `pacman -Qdt` lists orphans |
| zypper (openSUSE) | `zypper se -si` | `zypper lu` | `zypper rm --dry-run PKG` |
| apk (Alpine) | `apk info` | `apk version -l '<'` | `apk del --simulate PKG` |

For reverse dependencies, ask for that exact package: `apt-cache rdepends --installed PKG`, `dnf repoquery --installed --whatrequires PKG`, `pacman -Qi PKG` (see "Required By"). The rule in SKILL.md still applies: one claim, one command for that package.

## Security advisories

- Ubuntu: `pro security-status`. Debian: `debsecan` if installed. Fedora and RHEL: `dnf updateinfo list security`.
- Say what the tool covers. Distribution advisories cover distro packages only, not pip, npm or containers.
- Do not pipe a package list to an online scanner without the user's consent.

## System Python is owned by the OS

Modern distributions mark system Python as externally managed (PEP 668). Never run `pip install` into it. Never use `--break-system-packages`. Use `python3 -m venv`, `uv` or `pipx`, and follow [python.md](python.md). Removing a distro Python package can remove desktop tools that depend on it. Preview first.

## Services, logs and disk

```sh
systemctl --failed
systemctl --user --failed
journalctl -p err -b --no-pager | tail -n 50
df -h
journalctl --disk-usage
du -xh --max-depth=1 "$HOME/.cache" 2>/dev/null | sort -h | tail -n 15
docker system df
snap list --all
flatpak list
```

- `journalctl` may need the `systemd-journal` group. Do not escalate to get it. Ask the user to run it.
- Disabled snap revisions and unused flatpak runtimes are reclaimable. Preview with `flatpak uninstall --unused` and answer no. Remove them with the manager only.
- Treat `~/.cache`, `/var/lib/docker` and `/var/lib/containers` like the cache rules in [storage.md](storage.md). A cache folder can hold state.
- Mole is macOS-only as far as documented. Use the native tools above.

## Libraries and runtimes

- To list the libraries a binary needs, use `readelf -d BINARY | grep NEEDED` or `objdump -p BINARY | grep NEEDED`. Do not run `ldd` on an untrusted binary, because some versions can execute it.
- Fix a missing library with the package manager, not by copying `.so` files or editing `LD_LIBRARY_PATH` globally.
- Check Java, Node and cloud CLIs with the commands in [runtimes.md](runtimes.md). Replace Homebrew paths with what `command -v` shows.

## Hard rules on Linux

- No `sudo` by default. If a step needs root, show the exact command and let the user run it.
- Never touch the running kernel, `/boot`, `/etc` or `/var/lib/dpkg` by hand. Old kernels go through the package manager only.
- Never `rm -rf` under `/var`, `/usr`, `/etc` or `/opt`. Never run `apt-get dist-upgrade`, `dnf system-upgrade` or a distro upgrade as a "fix".
- Do not enable or disable services, or edit repo and sources files, without a specific approval.
