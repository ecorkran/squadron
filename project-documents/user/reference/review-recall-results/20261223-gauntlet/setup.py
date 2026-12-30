"""Build one history-free two-commit sandbox per held-out pull request of Code Gauntlet's bug set.

Usage: setup.py GAUNTLET_REPO WORK_DIR   (writes WORK_DIR/cases.json; safe to rerun)
Commit 1 is the merge base and commit 2 the reviewed head, both from GitHub tarballs, so no history reaches a sandbox.
"""
import concurrent.futures, json, pathlib, shutil, subprocess, sys, threading
REPO, WORK = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
LOCK = threading.Lock()
EXPORT_IGNORE = {"laravel", "symfony"}  # their .gitattributes leave folders, some with changed files, out of archives
def run(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True, timeout=1800).stdout.strip()
def commit(box, meta, sha, message):
    for child in box.iterdir():
        if child.name != ".git":
            shutil.rmtree(child) if child.is_dir() and not child.is_symlink() else child.unlink()
    tar = box.with_name(box.name + ".tar.gz")
    try:
        if meta["owner"] in EXPORT_IGNORE:
            raise subprocess.CalledProcessError(1, "archive")
        run("curl", "-sfL", "--retry", "3", "--retry-all-errors", "-o", str(tar), f"https://codeload.github.com/{meta['owner']}/{meta['repo']}/tar.gz/{sha}")
        run("tar", "-xzf", str(tar), "--strip-components=1", "-C", str(box))
    except subprocess.CalledProcessError:  # GitHub also cuts off the archives of the largest repositories
        clone = box.with_name(box.name + ".clone"); shutil.rmtree(clone, ignore_errors=True)
        run("git", "init", "-q", str(clone))
        run("git", "fetch", "-q", "--depth", "1", f"https://github.com/{meta['owner']}/{meta['repo']}.git", sha, cwd=clone)
        run("git", "checkout", "-q", "FETCH_HEAD", cwd=clone); shutil.rmtree(clone / ".git")
        for child in clone.iterdir():
            shutil.move(str(child), str(box / child.name))
        clone.rmdir()
    tar.unlink(missing_ok=True)
    run("git", "add", "-A", "-f", cwd=box)
    run("git", "-c", "user.name=bench", "-c", "user.email=bench@example.invalid", "commit", "-q", "--allow-empty", "-m", message, cwd=box)
    return run("git", "rev-parse", "HEAD", cwd=box)
def build(url):
    meta = shas[url]; name = f"{meta['owner']}-{meta['repo']}-{meta['pr_number']}"; box = WORK / "sandbox" / name
    if url in cases and (box / ".git").is_dir():
        return f"had {name}"
    try:
        merge_base = run("gh", "api", f"repos/{meta['owner']}/{meta['repo']}/compare/{meta['base_sha']}...{meta['head_sha']}?per_page=1", "--jq", ".merge_base_commit.sha")
        shutil.rmtree(box, ignore_errors=True); box.mkdir(parents=True)
        run("git", "init", "-q", "-b", "main", cwd=box)
        base = commit(box, meta, merge_base, "base"); commit(box, meta, meta["head_sha"], "change under review")
        stat = run("git", "diff", "--shortstat", base, "HEAD", cwd=box)
        with LOCK:
            cases[url] = {"name": name, "sandbox": str(box), "base_local": base, "merge_base": merge_base, "head_sha": meta["head_sha"], "diffstat": stat}
            (WORK / "cases.json").write_text(json.dumps(cases, indent=1))
        return f"ok {name} {stat}"
    except (subprocess.SubprocessError, OSError) as exc:
        return f"FAIL {name}: {getattr(exc, 'stderr', '') or exc}"
shas = json.loads((REPO / "bench/sets/aacr/shas.json").read_text())
urls = json.loads((REPO / "bench/sets/aacr/subsets.json").read_text())["held-out"]
WORK.mkdir(parents=True, exist_ok=True)
cases = json.loads((WORK / "cases.json").read_text()) if (WORK / "cases.json").exists() else {}
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    for line in pool.map(build, urls):
        print(line, flush=True)
print("built", len(cases), "of", len(urls))
