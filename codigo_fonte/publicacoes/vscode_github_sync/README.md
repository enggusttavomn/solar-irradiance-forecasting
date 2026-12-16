# EA019 GitHub sync on save

This local VS Code extension runs the project's synchronization script after
a save. It listens to editor events and invokes Python and Git only during
a sync. It uses no external file watcher, Windows task, directory scan, or
periodic timer. Activating the extension does not trigger a push.

## Configuration

The extension is disabled by default and requires a trusted workspace.
To enable automatic pushes, add the following settings to
`.vscode/settings.json` in the intended project folder only.

```json
{
  "ea019GitHubSync.enabled": true,
  "ea019GitHubSync.delaySeconds": 15,
  "ea019GitHubSync.runner": "codigo_fonte/publicacoes/sincronizar_automaticamente.py",
  "ea019GitHubSync.pythonPath": ".venv/Scripts/python.exe",
  "ea019GitHubSync.gitPath": "git"
}
```

The Python path can be absolute or relative to the project root. The runner
must reside inside the project folder. It runs a single cycle without `--watch`.

## When changes are pushed

The extension groups text and notebook saves with files created, renamed,
or deleted in VS Code. With the configuration above, it starts a sync
15 seconds after the last change. Edits during a sync trigger another cycle
after the next pause. Changes to caches, environments, temporary files, and
local logs do not reset the delay.

Changes made by external programs can join the next sync triggered by a
VS Code save, but they cannot start one. Closing the editor stops event
monitoring. A sync already in progress may finish. Wait for the configured
delay and the sync to complete before closing VS Code.

## Troubleshooting

The runner never pulls, force-pushes, or changes staged files. If a network
error, authentication failure, or repository check blocks a push, inspect
the EA019 GitHub sync channel in the **Output** panel. Save again to retry,
or run the manual sync command (`ea019GitHubSync.syncNow`).

## Local installation and testing

Install the local package from its directory.

```bash
code --install-extension ea019-github-sync-1.0.0.vsix
```

Run the extension tests from the source directory.

```bash
node --test test/extension.test.js
```
