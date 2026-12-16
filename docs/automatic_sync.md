# Optional GitHub synchronization for EA019 in VS Code

The thesis workspace can use the local **EA019: Sync with GitHub on Save** extension.
When enabled, the extension waits 15 seconds after the last save, commits
eligible changes, and pushes them to `origin/main`. Its Python process exits
when the push finishes. The extension listens for events in the open VS Code
window and does not run an external monitor or poll GitHub.

This setup applies to the thesis checkout only. The legacy Windows task
`EA019-GitHub-AutoSync` remains disabled. Do not use the old monitor installer
to configure this mode.

## Daily use

Open the configured thesis directory in VS Code. Saving an edit or creating,
renaming, or deleting a file in the VS Code Explorer schedules a sync.
**Every eligible pending change in the repository can enter the commit.**
The extension respects `.gitignore`. Review the working tree before saving.

Allow 15 seconds and wait for the push to finish before closing the editor or
shutting down the computer. Closing VS Code cancels a scheduled sync that
has yet to start. A running push may still finish. Changes made outside
VS Code enter the next sync after an editor save or a manual command.

To start a sync manually, open the command palette (`Ctrl+Shift+P`) and
select **EA019: Sync with GitHub Now**.

When the computer is offline, commits remain local. The next save or manual
sync retries the push. The extension does not retry periodically.

## Check the result

In VS Code, open **View > Output** (**Exibir > Saída**) and select
**EA019: Sync with GitHub on Save**. The synchronizer also records the outcome
in `.git/auto-sync/status.json` and `.git/auto-sync/sync.log`. Both files
stay out of commits.

The synchronizer pauses if another branch is active, changes have been
staged manually, or Git reports a conflict, merge, rebase, or lock.
Finish the pending operation and check that `main` is active. Save again or
use the manual sync command to resume.

If GitHub has commits missing from the local copy, the synchronizer stops.
Update the local copy and integrate the remote changes manually. The
extension does not pull, reset, or force-push. Files of 100 MiB or more
require manual handling.

## Workspace settings

In the thesis workspace, set the following keys in `.vscode/settings.json`.
Preserve all other settings. This example reproduces the Windows setup.

```json
{
  "ea019GitHubSync.enabled": true,
  "ea019GitHubSync.delaySeconds": 15,
  "ea019GitHubSync.pythonPath": ".tools/python/cpython-3.12.16-windows-x86_64-none/python.exe",
  "ea019GitHubSync.gitPath": "C:/Program Files/Git/cmd/git.exe"
}
```

To turn synchronization off, set `ea019GitHubSync.enabled` to `false`.
The extension defaults to disabled in other directories and requires a
trusted workspace.

The Python path is relative to the project root, so renaming the root
directory does not affect it. If you replace the interpreter, update its
path in the settings. The synchronizer uses only the Python standard
library and the Git credentials already configured on the machine.

## Reinstall the extension

The source is in `solar_forecasting/publishing/vscode_github_sync/`.
To build an installable package, run this command from the repository root.

```powershell
& .\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe .\solar_forecasting\publishing\package_vscode_extension.py
```

In VS Code, select **Extensions: Install from VSIX...** and choose the
package in `.git/auto-sync/vscode/`. If you set up another thesis checkout,
copy the settings separately. Git ignores the local `.vscode` directory.

The existing manual synchronization commands remain available. This
integration does not start the legacy `--watch` mode.
