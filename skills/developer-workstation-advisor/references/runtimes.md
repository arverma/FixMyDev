# Runtimes, PATH, shims and developer tools

## Diagnose first

Check `command -v TOOL`, `type -a TOOL`, version output and the resolved executable. A shell function, shim, symlink and package binary are different layers. Inspect aliases/configuration only for the relevant setting, without dumping the full environment or shell history. Do not source an unfamiliar shell startup file just to collect diagnostics; it may run commands. Test in the existing session first and, with approval, in a fresh shell or GUI app when necessary.

## Java and jenv

When jenv is installed, compare `jenv versions`, `jenv global`, `jenv doctor`, `java -version`, `javac -version`, the actual JDK executable and `JAVA_HOME` (only its path). Inspect `~/.jenv/versions` symlink targets. Check local `.java-version` files in agreed projects; do not scan all source trees. A jenv shim referencing a removed Cellar version is a configuration failure, not proof that the JDK is broken.

- Check `jenv help rehash` or upstream [jenv docs](https://github.com/jenv/jenv) before regenerating shims. Do not run `jenv rehash --help`: jenv subcommands do not all parse `--help`, and on a tested install it silently performed the rehash instead of printing usage. Prefer `jenv help SUBCOMMAND` for any jenv command. Approve and use the supported rehash command (some versions support `--force`). Verify the current Java before changing registrations.
- Use stable paths for versioned Homebrew formulae where appropriate (`$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home` is an example, not a hard-coded recommendation). Inspect aliases that point to missing targets or whose labels disagree with actual Java versions. Replace only a confirmed broken alias after verifying it is a symlink; never remove the actual JDK directory as alias cleanup. Keep aliases required by existing projects or migrate them with approval.
- An unversioned `openjdk` formula can change major versions: do not label it permanently as a specific major without a future check. Preserve the user's intended default rather than forcing the newest JDK. Review major releases and supported LTS alternatives before removing a version that projects may need.
- Test Java, javac, Maven, SBT and relevant project builds in a safe context. A Maven or SBT launcher version is not a successful build. Preserve project configs and local artifacts.

## Dynamic libraries

If Homebrew upgrades a shared library and a runtime refers to an old ABI, inspect the actual missing library and compare with installed versions. Check compatible runtime releases first. For R/Tcl/Tk, test `Rscript -e 'library(tcltk); print(tclVersion())'` only when R and that feature are relevant; it loads a local library and may initialize Tk. Never manufacture cross-ABI symlinks. See homebrew.md.

## Cloud CLI / Kubernetes GUI

For a missing exec-credential plugin, first check the executable independently of the GUI. Do not alter credentials, cloud project, proxy or kubeconfig merely because authentication fails. Example for GKE:

```sh
command -v gke-gcloud-auth-plugin
gke-gcloud-auth-plugin --version
gcloud info --format='value(installation.sdk_root)'
gcloud components list --filter='id:gke-gcloud-auth-plugin'
```

Run the version only if the executable is found; component listing may use network metadata. If the component is absent and the installation supports the component manager, the vendor's documented `gcloud components install gke-gcloud-auth-plugin` is an option **after approval**. Other SDK installation methods use their package manager. Read [GKE cluster access docs](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/cluster-access-for-kubectl). Do not bypass the installed SDK's ownership model.

If it works in the shell but not the GUI, compare GUI PATH and vendor documentation before suggesting a change. A GUI may not inherit interactive shell startup. Avoid displaying raw kubeconfig or auth plugin output that could contain tokens. Test only an explicitly approved, read-only non-production cluster context; otherwise ask the user to verify connectivity themselves. Do not change cluster contexts or issue mutating API commands automatically.

## Other runtimes

For Node, Go, Rust, Ruby and shell tooling, identify the owning version manager, project version declarations and installed tool paths. Resolve the smallest mismatch, prefer pinned/compatible releases and confirm package-manager and build behavior. Do not automatically replace the user's version manager or upgrade all global packages.
