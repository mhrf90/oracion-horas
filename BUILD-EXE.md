# Build OracionHora.exe on GitHub (Windows)

This project is configured to build the Windows executable with GitHub Actions.
A Windows runner is required; PyInstaller does not produce Windows executables when run on Linux.

1. Create a new empty repository on GitHub.
2. Upload the *contents* of this folder to the repository root (including the hidden `.github` folder).
3. Open the repository's **Actions** tab and enable workflows if prompted.
4. Select **Build Windows exe** and click **Run workflow** (or push a commit to `main`).
5. When the run finishes successfully, open the run and download the **OracionHora-windows** artifact.
6. Extract it; it contains `OracionHora.exe`.

The executable is unsigned, so Windows SmartScreen may show a warning on first launch.
