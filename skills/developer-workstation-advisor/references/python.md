# Python environment health and isolation

## Identify ownership and scope

Find interpreters and their owners (Homebrew, Apple, pyenv, uv, Conda, project venv, application-managed). Inspect only chosen interpreters, using their exact paths. Avoid ambiguous `pip` or aliases. Example commands for a selected interpreter; replace `PYTHON` with its verified executable path:

```sh
PYTHON=/path/to/verified/python
"$PYTHON" --version
"$PYTHON" -m pip --version
"$PYTHON" -m pip check
"$PYTHON" -m pip list --format=json
"$PYTHON" -c 'import sys, sysconfig; print(sys.executable); print(sys.prefix); print(sysconfig.get_path("purelib")); print(sysconfig.get_path("platlib"))'
```

Do not execute an untrusted interpreter or import untrusted project modules. User site packages, editables, multiple site-packages paths and virtual environments can change what is actually imported. Inspect their scope separately. If pip is absent or externally managed, report that rather than installing pip globally.

On Linux the system Python belongs to the OS and is externally managed (PEP 668). See [linux.md](linux.md) before changing any package there.

## Audit

Use a trusted preinstalled `pip-audit` from an isolated environment. Obtain consent for outbound queries containing package names/versions. Some private distributions cannot be audited using public services; don't send private package identifiers without authorization. `pip-audit --path /verified/site-packages` targets a specific directory; include every relevant path and distinguish what is excluded. Running `pip-audit` by itself from an isolated tool environment can audit the wrong interpreter. Capture stdout, stderr and status separately. A dependency conflict and a vulnerability are distinct findings. See security.md.

Do not run `pip-audit --fix` on a shared or externally managed environment. Audit lockfiles/project dependencies in an approved project separately; do not resolve untrusted requirements or execute their build hooks. Use the appropriate lockfile scanner where possible. See [pip-audit](https://github.com/pypa/pip-audit) for security caveats and [OSV-Scanner](https://google.github.io/osv-scanner/) for optional cross-ecosystem coverage.

## Reduce global package accumulation

1. Classify libraries, CLI tools, project dependencies, package-manager essentials and managed/vendor components. A large package count alone is not a defect. Inspect entry-point ownership and external installed files before uninstalling. Avoid bulk uninstall lists based only on reverse dependencies or guessed usage. Some packages own shared binaries or headers.
2. Preserve package/version inventory and relevant configuration privately. For risky migrations verify a recoverable backup and restore plan. A requirements freeze is not a complete backup of installed files, private wheels or editable projects.
3. Move standalone CLIs to per-tool isolated environments where practical (e.g., uv or pipx). Pin compatible versions and include required plugins. Verify the actual old and new executable paths, tool behavior and environment health before deleting any global duplicate. Check for filename collisions and shell PATH ordering; do not overwrite executables blindly.
4. Keep project libraries in per-project environments with lockfiles; do not remove a package merely because it is not a CLI. Do not patch application-bundled Python environments manually; follow the vendor's update mechanism. Do not bypass externally-managed protection using `--break-system-packages`.
5. Confirm required interpreters before removal, including indirect Homebrew dependencies and project pin files. Retain supported versions with clear purpose. Use the runtime owner's package manager for updates and removals.

## uv tools

`uv tool list` and `uv tool dir` help inventory existing isolated environments. Check [uv tools documentation](https://docs.astral.sh/uv/concepts/tools/) for installed command behavior. An approved migration might use `uv tool install --python VERSION PACKAGE==VERSION` and `--with PLUGIN` if required. Verify actual executable paths and commands. Inspect each tool's venv interpreter, then use `uv pip check --python /verified/venv/bin/python` and an appropriately scoped audit. Do not automatically upgrade all tools, especially pinned formatters or build managers, without reviewing compatibility. `uv tool upgrade TOOL` is a targeted action, subject to approval.

## Verify

Repeat dependency checks and vulnerability scan for the same paths, test the intended CLI/project functions, compare audit coverage and disclose vendor-managed/project environments not audited. Do not report zero vulnerabilities for an entire Python installation based on one site-packages directory.

Shell aliases (for example `python3` or `pip` aliased to a specific interpreter) can differ from what a script, GUI or fresh shell resolves. Compare `type -a python3 pip` with the executable PATH order and report both; name each interpreter by its absolute path, and do not treat the alias as the primary one without asking which interpreter the user's projects use.

Upgrading `pip` in a base interpreter does not change the pip that `python -m venv` seeds into new environments (it uses the interpreter's bundled `ensurepip` wheel; observed: a new venv still got pip 23.2.1 after the base was upgraded to 26.x). Existing venvs keep their own packages and are unaffected by base-interpreter package upgrades. When fixing a vulnerable pip in venvs, upgrade it inside each venv with approval, or create new venvs with `uv venv`, and rescan to confirm.

A python.org framework interpreter whose `ssl.get_default_verify_paths().openssl_cafile` does not exist cannot verify TLS (observed: `CERTIFICATE_VERIFY_FAILED` when a package build downloaded a wheel). Diagnose with that check and a plain `urllib` request, never disable verification or set `--trusted-host`. Prefer building the new isolated environment on a Homebrew or uv-managed interpreter, or ask approval to run the interpreter's documented `Install Certificates.command`. When replacing a global tool environment, check whether any package is an editable install of a local checkout (`pip freeze` shows `-e` lines): a PyPI reinstall would silently replace the user's fork.
