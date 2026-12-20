# Storage, Mole and developer caches

## Measure first

Discover actual free space and the largest relevant directories, without exposing personal filenames unnecessarily. On macOS, `df -h /System/Volumes/Data` measures the Data volume if present; otherwise inspect the target volume. Use targeted `du -sh` or `du -h -d 1` on agreed directories. Disk use can differ from reclaimable space due to APFS clones, snapshots, compression, open files, nested categories and decimal/binary units. Do not sum parent and child directories. Treat ample free space as a reason to stop low-value cleanup.

Classify every target as regenerable cache, installed runtime, persistent data, locally built artifact, backup or unknown. Protect unknown content. Confirm a cache's owner, current use, path, size, regeneration cost, and whether it holds offline assets. Quit the owning application when vendor guidance requires it. Never empty Trash or remove downloads as a side effect without explicit approval.

## Mole integration

Use the free CLI if installed. Read [Mole's README](https://github.com/tw93/Mole) and installed help. `mo status` and `mo analyze` are interactive; analyze can offer deletion actions, so use it only to inspect unless a specific deletion has been approved. `mo clean --dry-run` previews cleanup and can write a local preview file; inspect its full relevant contents and skip reasons. Do not infer unlisted apps were checked. Do not invoke interactive deletion or Mole as root. Current Mole's full cleanup includes Trash by default and can delete permanently; use its documented whitelist flow to protect data, re-preview after changes and require explicit approval. Prefer targeted native cleanup for a single app over a broad run. Do not automatically invoke `mo optimize`, `mo purge`, or `mo slim`.

## Application state and editor databases

- Distinguish generated cache directories from `User/globalStorage`, `workspaceStorage`, history, extension state, agent runtimes and app databases. These can contain conversations, unsaved history and valuable artifacts. Do not read record contents or delete based on size alone. For Cursor, VS Code, JetBrains, Claude and browser apps, verify vendor guidance for the installed version and protect persistent state.
- A SQLite database may be large because records occupy its pages, not because of fragmentation. With the user's consent and a suitable read-only connection, measure the allocation and freelist via `PRAGMA page_count`, `PRAGMA page_size`, and `PRAGMA freelist_count`. A tiny freelist implies little benefit from reclaiming free pages, although a rebuild can sometimes repack partially filled pages. Do not query private record contents. See [SQLite VACUUM](https://www.sqlite.org/lang_vacuum.html) and [WAL](https://www.sqlite.org/wal.html).
- Prefer an officially documented app-native garbage collection mechanism only after a verified backup and approval. Do not delete chat history to improve a storage metric. Do not assume a command exists across app versions or guarantees preservation. If no meaningful savings result, stop.
- For a read-only SQLite open failure after an app quits, inspect file existence, permissions and WAL/SHM/journal state. No journal files plus no open handles is useful evidence, not by itself proof of a safe cold copy. Confirm the app and its helpers are fully quiescent. See recovery.md. Never delete SQLite sidecars to fix an error.
- For known regenerable editor caches, confirm exact non-symlink paths and owner, preview sizes, quit the app, and prefer the vendor's cleanup UI/command. If no targeted supported method exists, propose the exact directories separately; consider moving to a private quarantine when appropriate. No recursive deletion of the parent application support directory. Test prior chats, workspace restoration, extensions and agent functionality afterward.

## Developer cache decisions

| Area | Default treatment |
| --- | --- |
| Homebrew downloads | Preview cleanup; recent archives may be useful for recovery/offline use |
| pip, uv, npm, pnpm | Use supported cache/store commands; avoid active processes and offline dependency loss |
| Maven and Ivy repositories | Retain by default; local/private artifacts may not be recoverable |
| Go module/build caches | Distinguish build artifacts from modules and offline/private dependencies |
| PyTorch and model caches | Check project-specific environments, local assets and re-download availability |
| IDE caches and old versions | Identify currently installed versions; preserve local history, plugins and settings |
| Android/Xcode SDKs and simulators | Inspect installed tools and project needs; use SDK manager or supported UI |
| AI agent runtimes | Keep active executable runtimes, sessions, logs needed for debugging and local data |
| Docker Desktop | Inspect first; avoid deleting virtual disk, volumes or unknown images |

Docker examples: `docker system df`, `docker ps -a`, `docker image ls`, `docker volume ls`. These may reveal internal names; keep local and redact output. Confirm the Docker context is local before use. Do not start Docker automatically or run `docker system prune`, `--volumes`, `docker volume prune` or delete the VM disk by default. Distinguish stopped containers that preserve state, named/anonymous volumes, untagged but needed images and build cache. If a scoped cleanup is justified, document exactly which artifacts are reconstructable and get approval for that operation. Use [Docker's prune documentation](https://docs.docker.com/engine/manage-resources/pruning/).

After cleanup, re-measure the target, compare free space using the same volume and units, reopen the app and test its real workflow. Report any regeneration cost and retained backup overhead. Do not describe cache deletion as a security fix unless evidence supports it.
