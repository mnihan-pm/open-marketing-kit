# Start here: from ZIP to a public app

The project is already written. You will upload it to your GitHub account and choose where to host it. A **commit** is a saved set of file changes. A **repository** is the project folder on GitHub. A **pull request (PR)** proposes changes for review.

## 1. Extract the ZIP

Download and extract `open-marketing-kit-v0.2.0.zip`. Open the resulting `open-marketing-kit` folder. You should see `app.py`, `README.md`, `requirements.txt`, `omk`, `data`, `tests`, `docs`, `.streamlit` and `.github`.

Do not upload the ZIP itself as the application. GitHub and Streamlit need the extracted source files.

For dashboard usage and the daily CSV format, see [docs/DASHBOARD.md](docs/DASHBOARD.md).

## 2. Upload to your existing GitHub repository

1. Sign into GitHub and open your existing `open-marketing-kit` repository.
2. On the **Code** tab, choose **Add file → Upload files**. For a completely empty repository, use the **uploading an existing file** link on its setup screen.
3. Drag the **contents inside** the extracted folder into the upload area. `app.py` must be at the top of the repository, not inside an extra `open-marketing-kit` directory.
4. Include `.gitignore`, `.streamlit` and `.github`. On a Mac, press **Command+Shift+.** in Finder to show hidden files; on Windows enable **View → Show → Hidden items**. Drag the hidden folders explicitly if necessary. Confirm their nested paths in GitHub's upload preview.
5. Enter the commit message `Add OpenMarketingKit v0.2.0`. Choose the default branch (normally `main`) for this initial import and press **Commit changes**. If branch rules require a PR, choose the new-branch option and open a PR instead.
6. If you already have a starter README or license, review the replacement preview to ensure you are replacing only those starter files. Do not overwrite unrelated existing work.
7. On the Code tab, confirm you can open `app.py`, `omk/metrics.py`, `data/sample_campaigns.csv`, `.streamlit/config.toml` and `.github/workflows/tests.yml`.

If a hidden file was missed, use **Add file → Create new file**, enter its full path (for example `.streamlit/config.toml`), paste the exact text from the extracted local file, and commit it. Repeat only for missing files. GitHub creates folders from the path.

Alternative: install [GitHub Desktop](https://desktop.github.com/), choose **File → Clone repository**, select your existing repository, then **Repository → Show in Finder/Explorer**. Copy the extracted project contents (including hidden files) into that local clone. Review the changes, enter the same commit message, click **Commit to main**, and **Push origin**. This also works if the repository already contains a README. Do not create a second repository.

Official reference: [Adding files to a repository](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository).

## 3. Check visibility and the README

- Look for a **Public** badge beside the repository name. If private and you intend to publish it, open **Settings → General → Danger Zone → Change repository visibility**, choose **Public** and follow GitHub's confirmation steps. Review contents for private material first.
- Open the repository in a signed-out/private browser window to confirm it is publicly readable.
- GitHub automatically displays root-level `README.md` below the files. No separate README configuration is needed.
- In the repository's **About** settings, add the description: `Open-source KPI calculator, UTM builder and campaign CSV analyzer for performance marketers.` Add relevant topics such as `streamlit`, `marketing-analytics`, `python` and `utm-builder`.
- Open **Actions** and check that **Tests** succeeds. A workflow file is included; no successful remote run is claimed before you upload it. If GitHub requests enabling workflows, enable them for your repository.

## 4. Deploy on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign up or sign in.
2. Connect your GitHub account when prompted. Authorize access to your project. You need admin permissions for the repository.
3. Click **Create app** and select your GitHub owner, repository `open-marketing-kit`, and the branch containing the uploaded files (usually `main`).
4. Set **Main file path** to `app.py`.
5. In **Advanced settings**, choose **Python 3.11** (or 3.12, matching the included CI configuration). No secrets are needed.
6. Choose an available app subdomain if offered, then click **Deploy**.
7. Watch the build logs. Once the app opens, try the default Campaign Dashboard and KPI calculator, generate a UTM link, and analyze the fictional CSV sample.
8. Copy the actual `https://...streamlit.app` address from the browser. Put that URL in the repository's About website field and add `Live app: [OpenMarketingKit](YOUR_ACTUAL_URL)` near the top of README.md, replacing the placeholder with the real URL before committing.

Official references: [Connect GitHub](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account) and [Deploy your app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## 5. Troubleshoot common problems

| Problem | What to check |
| --- | --- |
| `ModuleNotFoundError` | Confirm `requirements.txt` and the complete `omk` folder were uploaded beside `app.py`; inspect build logs for installation failures. |
| App file not found | Confirm `app.py` is at the repository root and the deployed branch is correct. |
| Sample file missing | Confirm `data/sample_campaigns.csv` exists, preserving capitalization. |
| Dependency installation fails | Choose Python 3.11 or 3.12; read the first install error. If changing an existing deployment's Python version requires recreation, record its repository, branch and entry point before redeploying. |
| CSV rejected | Use comma-separated UTF-8; check unique headers, numeric formatting, blank cells and the 10 MB/100,000-row limits. |
| Metrics show N/A | Map the required fields or check for a zero denominator. N/A is deliberate. |
| No results after changing pages or currency | Confirm your selections and press Analyze campaigns or Generate tracking URL again. |
| App is asleep | Open the public URL and follow Streamlit's wake-up prompt, if shown. |
| Theme missing | Confirm `.streamlit/config.toml` was uploaded. |

Fix source files in GitHub, commit the change, and let Community Cloud rebuild. Open **Manage app** to view logs or reboot. Do not paste client data or secrets into public issues.

## 6. Publish v0.2.0

After the uploaded repository's tests and deployed demo work:

1. On GitHub open **Releases → Draft a new release** (or **Create a new release**).
2. Create the tag `v0.2.0`, targeting the branch with the tested code.
3. Use title `OpenMarketingKit v0.2.0`. Copy the relevant feature and limitation notes from `CHANGELOG.md`.
4. Preview and publish the release. GitHub automatically provides source archives; you may attach the project ZIP as an additional asset if it matches the tagged source.
5. For later releases, update the version in `omk/__init__.py`, add a changelog section, rerun tests, then tag the tested commit.

## 7. Handle issues and contributions

Enable **Issues** under repository settings if needed. The templates appear when someone opens a new issue. Create labels `good first issue`, `help wanted`, `bug`, `enhancement` and `documentation`. Use `docs/STARTER_ISSUES.md` as prepared issue proposals; these are not already posted.

Ask contributors to describe the problem, agree on scope and link their PR to the issue. Review changed files and test results, ask for corrections respectfully, and merge only useful, verified work. Do not run untrusted PR code locally without reviewing it. Never request or expose credentials. The included CI workflow has read-only permissions.

A PR is a contribution proposal; merging accepts it into the project. Keep contributions meaningful and release notes accurate. See `CONTRIBUTING.md` and `docs/OPEN_SOURCE_PLAN.md`.
