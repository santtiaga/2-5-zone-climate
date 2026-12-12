# ID7 installation

The previous manual desktop/SSH installation instructions are superseded by the MGU Store source-build workflow.

Use [ID7-STORE.md](ID7-STORE.md). The MGU Store reads `mgu-repo.json`, obtains the BMW SDK donor from the target head unit, builds the OAP package on the MGU, and installs it through the Store.

No manual SDK extraction, desktop build, SCP, SSH deployment or package copying is required.

The old manual build branch remains available at `backup/id7-installable` as a separate fallback.