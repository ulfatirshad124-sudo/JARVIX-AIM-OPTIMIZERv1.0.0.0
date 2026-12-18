# JARVIX AIM OPTIMIZER

A Windows desktop settings assistant with a black/red gaming UI.

## Build the EXE using GitHub only

1. Create a GitHub account and a new **public or private repository** named `JARVIX-AIM-OPTIMIZER`.
2. Upload all project files and folders from this project. Make sure `.github/workflows/build.yml` is included.
3. Open the repository's **Actions** tab.
4. Select **Build AimOptimizer.exe** and click **Run workflow** (or push to `main` to trigger a build).
5. Wait for the workflow to finish successfully.
6. Open the completed workflow run. Under **Artifacts**, download `AimOptimizer-Windows`.
7. Extract the downloaded ZIP. It contains `AimOptimizer.exe`.

You do not need to install Python on your own PC to build when using GitHub Actions.

## Included features

- 820 x 820 square desktop window.
- Loading screen and automatic channel opening.
- Basic password gate (`9233`).
- One-click application of a limited set of reversible Windows settings.
- Automatic backup before changes.
- Restore latest backup.

## Safety notes

This project does **not** blindly import the six supplied third-party REG files. It only applies the small, explicitly listed HKCU settings in `app.py`; it skips undocumented BlueStacks internals and AimBot/headshot-labelled values. Those entries are not verified as legitimate performance tweaks. The app does not promise improved aim or headshots.

The password is a basic UI gate, not secure authentication; it is visible in source code. Review `app.py` before running. Registry changes are made under the current Windows user (HKCU), without requiring administrator rights. A Windows restart or sign-out may be needed for some changes.
