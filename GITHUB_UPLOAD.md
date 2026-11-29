# Putting the project on GitHub

The repository is the `DSA3050 PROJECT` folder. `.gitignore` already keeps out the raw data (`Streaming/`, `*.csv`, `*.tsv`), which is about 6.3 GB. Everything else is small enough for GitHub (the .pbix is about 16 MB).

## Option A: GitHub website (no install)
1. Sign in at https://github.com with susannduta77@gmail.com, then choose **New repository**.
2. Name: `dsa3050a-streaming-attention`, visibility as your lecturer requires. Don't add a README (we already have one).
3. On the empty repository page, choose **uploading an existing file**.
4. Drag in the folders `docs`, `powerbi` and `screenshots`, plus `README.md` and `.gitignore`. **Do not drag in `Streaming`.**
5. Commit message: `Final submission: DSA 3050A Theme 12`, then **Commit changes**.

## Option B: GitHub Desktop
1. Install GitHub Desktop and sign in.
2. **File → Add local repository →** choose `DSA3050 PROJECT` → **create a repository** when asked.
3. Check that the Changes list has no `Streaming/` files (the .gitignore excludes them).
4. Commit, then **Publish repository**.

## Option C: command line
```
cd "C:\Users\admin\OneDrive - United States International University (USIU)\Desktop\USIU\DSA3050 PROJECT"
git init
git config user.name "Susan Wanjiru"
git config user.email "susannduta77@gmail.com"
git add .
git commit -m "Final submission: DSA 3050A Theme 12"
git branch -M main
git remote add origin https://github.com/<your-username>/dsa3050a-streaming-attention.git
git push -u origin main
```
Add Olive as a collaborator (Settings → Collaborators) so her commits count towards her contribution.
