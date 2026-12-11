#!/usr/bin/env python3
import sys, os, re, html, subprocess, shutil
import urllib.request

BOOKS = [
    ("BLFS 12.4", "https://linuxfromscratch.org" + "/blfs/view/12.4/"),
 #  ("GLFS 12.4", "https://linuxfromscratch.org" + "/glfs/view/12.4/"), # uncomment if you installed LFS using the MLFS book.
    ("SLFS 12.4", "https://linuxfromscratch.org" + "/slfs/view/12.4/"),
]
CACHE_DIR = "/var/tmp/lfspkg-cache"
DB_DIR = "/var/lib/lfspkg"
SOURCE_DIRS = ["/sources", "/sources/BLFS"]
TRACK_DIRS = ["/usr", "/etc", "/opt"]

def require_root():
    if os.geteuid() != 0:
        if shutil.which("doas"):
            os.execvp("doas", ["doas", sys.executable] + sys.argv)
        print("gotta run this as root (doas not found)")
        sys.exit(1)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", errors="ignore")

def snapshot_fs():
    files = {}
    for base in TRACK_DIRS:
        if not os.path.exists(base):
            continue
        for root, _, filenames in os.walk(base):
            for fn in filenames:
                p = os.path.join(root, fn)
                try:
                    files[p] = os.stat(p).st_mtime
                except OSError:
                    pass
    return files

def post_install_hooks():
    subprocess.run(["ldconfig"], stderr=subprocess.DEVNULL)
    if shutil.which("update-desktop-database"):
        subprocess.run(["update-desktop-database", "-q"], stderr=subprocess.DEVNULL)

def save_manifest(pkg_id, before):
    after = snapshot_fs()
    installed_files = [p for p, mtime in after.items() if p not in before or before[p] != mtime]
    os.makedirs(DB_DIR, exist_ok=True)
    manifest_path = os.path.join(DB_DIR, f"{pkg_id}.list")
    with open(manifest_path, "w") as f:
        for p in sorted(installed_files):
            f.write(p + "\n")
    post_install_hooks()
    print(f"\ndone! tracked {len(installed_files)} files in {manifest_path}")

def manual_fallback(page, page_url, reason, pkg_id, before):
    print(f"\n[!] auto-install bailed: {reason}")
    print(f"[!] book page: {page_url}\n")

    links = re.findall(r'href="([a-z]+://[^"]+)"', page)
    ext_links = [l for l in dict.fromkeys(links) if "linuxfromscratch.org" not in l]
    if ext_links:
        print("--- external links / patches on page ---")
        for l in ext_links:
            print(f"  {l}")

    raw_cmds = re.findall(r'<kbd[^>]*>(.*?)</kbd>', page, re.S)
    print("\n--- copy-paste commands ---")
    if os.getcwd().startswith("/var/tmp/lfspkg-build"):
        print(f"cd {os.getcwd()}")
    for c in raw_cmds:
        print(html.unescape(re.sub(r'<[^>]+>', '', c)).strip())
    print("-" * 40)

    try:
        input("\nrun those in another terminal, then press Enter here to track installed files (or Ctrl+C to skip): ")
        save_manifest(pkg_id, before)
    except KeyboardInterrupt:
        print("\nskipped file tracking.")

def cleanup_empty_dirs(paths):
    protected = {"/usr", "/usr/bin", "/usr/lib", "/usr/lib64", "/usr/include", "/usr/share", "/usr/local", "/etc", "/opt"}
    dirs = set()
    for p in paths:
        d = os.path.dirname(p)
        while d and d not in protected and d != "/":
            dirs.add(d)
            d = os.path.dirname(d)
    for d in sorted(dirs, key=len, reverse=True):
        try:
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
                print(f"  pruned empty dir {d}")
        except OSError:
            pass

def remove_pkg(pkg):
    require_root()
    if not os.path.isdir(DB_DIR):
        print("nothing tracked yet")
        sys.exit(1)

    query = pkg.lower()
    exact = os.path.join(DB_DIR, f"{query}.list")
    if os.path.exists(exact):
        manifest = exact
        target_name = query
    else:
        matches = [f for f in os.listdir(DB_DIR) if query in f.lower() and f.endswith(".list")]
        if len(matches) == 1:
            manifest = os.path.join(DB_DIR, matches[0])
            target_name = matches[0][:-5]
        elif len(matches) > 1:
            print("multiple matches found, be more specific:", [m[:-5] for m in matches])
            sys.exit(1)
        else:
            print(f"no manifest found for '{pkg}'")
            sys.exit(1)

    with open(manifest) as f:
        paths = [line.strip() for line in f if line.strip()]

    print(f"removing {target_name} ({len(paths)} files)...")
    for p in sorted(paths, reverse=True):
        if os.path.lexists(p):
            try:
                os.remove(p)
                print(f"  deleted {p}")
            except OSError as e:
                print(f"  couldnt delete {p}: {e}")

    cleanup_empty_dirs(paths)
    os.remove(manifest)
    post_install_hooks()
    print(f"uninstalled {target_name}")

def clean_leftovers(refresh_cache=False):
    require_root()
    removed = 0
    if os.path.isdir("/var/tmp"):
        for item in os.listdir("/var/tmp"):
            if item.startswith("lfspkg-build"):
                target = os.path.join("/var/tmp", item)
                shutil.rmtree(target, ignore_errors=True)
                print(f"wiped {target}")
                removed += 1
    if refresh_cache and os.path.isdir(CACHE_DIR):
        shutil.rmtree(CACHE_DIR, ignore_errors=True)
        print(f"wiped index cache {CACHE_DIR}")
    if removed == 0 and not refresh_cache:
        print("no leftover build dirs in /var/tmp")

def list_pkgs():
    if not os.path.isdir(DB_DIR):
        print("nothing tracked yet")
        return
    pkgs = sorted(f[:-5] for f in os.listdir(DB_DIR) if f.endswith(".list"))
    if not pkgs:
        print("nothing tracked yet")
    else:
        print(f"installed via lfspkg ({len(pkgs)} packages):")
        for pkg in pkgs:
            with open(os.path.join(DB_DIR, pkg + ".list")) as f:
                count = sum(1 for _ in f)
            print(f"  - {pkg} ({count} files)")

def search_books(query):
    os.makedirs(CACHE_DIR, exist_ok=True)
    matches = []
    for book_name, base_url in BOOKS:
        cache_file = os.path.join(CACHE_DIR, book_name.replace(" ", "_") + "_all.html")
        if not os.path.exists(cache_file):
            combined = ""
            for idx in ["longindex.html", "index.html"]:
                try:
                    combined += fetch(base_url + idx) + "\n"
                except Exception:
                    pass
            if not combined:
                continue
            with open(cache_file, "w") as f:
                f.write(combined)
        with open(cache_file) as f:
            index_html = f.read()

        for href, title in re.findall(r'<a[^>]+href="([^"]+\.html)"[^>]*>(.*?)</a>', index_html, re.S):
            title_clean = " ".join(html.unescape(re.sub(r'<[^>]+>', '', title)).split())
            if query in title_clean.lower() and not href.startswith("http"):
                entry = (f"[{book_name}] {title_clean}", base_url + href, title_clean)
                if entry not in matches:
                    matches.append(entry)
    return matches

def clean_pkg_name(name):
    return re.sub(r'-[0-9].*$', '', name.lower().strip())

def has_pkg(name):
    clean = clean_pkg_name(name)
    if os.path.isdir(DB_DIR) and any(f.lower().startswith(clean) for f in os.listdir(DB_DIR)):
        return True
    if shutil.which(clean):
        return True
    if subprocess.run(["pkg-config", "--exists", clean], stderr=subprocess.DEVNULL).returncode == 0:
        return True
    ld = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True)
    if clean in ld.stdout.lower():
        return True
    return False

def parse_deps(page, role):
    m = re.search(rf'(?:class="{role}"|>{role.capitalize()}</h4>)\s*(?:<p[^>]*>)?(.*?)</p>', page, re.S | re.I)
    if not m:
        return []
    return [" ".join(html.unescape(re.sub(r'<[^>]+>', '', d)).split()) for d in re.findall(r'<a [^>]+>(.*?)</a>', m.group(1), re.S)]

def get_file(url, dest_dir):
    fname = os.path.basename(url)
    dest = os.path.join(dest_dir, fname)
    for sdir in SOURCE_DIRS:
        local = os.path.join(sdir, fname)
        if os.path.isfile(local):
            print(f"found {fname} locally in {sdir}, copying...")
            shutil.copy2(local, dest)
            return True
    print(f"downloading {fname}...")
    return subprocess.run(["wget", "-q", "--show-progress", "-O", dest, url]).returncode == 0

def install_flow(query, info_only=False, visited=None):
    if not info_only:
        require_root()
    if visited is None:
        visited = set()
    q_clean = clean_pkg_name(query)
    if q_clean in visited:
        return
    visited.add(q_clean)

    print(f"\nsearching 12.4 books for '{query}'...")
    matches = search_books(query.lower())

    if not matches:
        print(f"nothing found for ({query}), rip")
        if len(visited) == 1:
            sys.exit(1)
        return

    print(f"\nFound ({len(matches)}) entries for: ({query})")
    for i, (label, href, _) in enumerate(matches, 1):
        print(f"  [{i}] {label}\n      -> {href}")

    if len(matches) == 1 and len(visited) > 1:
        choice = "1"
    else:
        choice = input("\nselect number (or q to quit): ").strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(matches)):
            return

    label, page_url, raw_title = matches[int(choice) - 1]
    pkg_id = re.sub(r'[^a-zA-Z0-9._+-]+', '-', raw_title.lower()).strip('-')

    if not info_only and has_pkg(raw_title):
        ans_re = input(f"\n[!] '{raw_title}' is already installed on your system. reinstall/rebuild anyway? [y/N]: ").strip().lower()
        if ans_re != "y":
            return

    print(f"\ngrabbing {page_url}...")
    page = fetch(page_url)

    missing_req = []
    missing_rec = []
    for role, rlabel, bucket in [
        ("required", "required deps", missing_req),
        ("recommended", "recommended deps (not needed)", missing_rec)
    ]:
        deps = parse_deps(page, role)
        if deps:
            print(f"\n--- {rlabel} ---")
            for d in deps:
                ok = has_pkg(d)
                status = "[ok]" if ok else "[missing]"
                print(f"  {status} {d}")
                if not ok:
                    bucket.append(d)

    dl_match = re.search(r'([a-z]+://[^\s"<>]+\.(?:tar\.[a-z0-9]+|tgz|zip))', page)
    tar_url = dl_match.group(1) if dl_match else None
    patches = list(dict.fromkeys(re.findall(r'([a-z]+://[^\s"<>]+\.(?:patch|diff))', page)))

    if tar_url:
        print(f"\ntarball: {tar_url}")
    if patches:
        print("patches:")
        for p_url in patches:
            print(f"  - {p_url}")

    raw_cmds = re.findall(r'<kbd[^>]*>(.*?)</kbd>', page, re.S)
    cmds = []
    for c in raw_cmds:
        clean_c = html.unescape(re.sub(r'<[^>]+>', '', c)).strip()
        if any(skip in clean_c for skip in ["lib32", "--trace-ascii", "runtests.pl", "make test", "make check", "ninja test"]):
            continue
        cmds.append(clean_c)

    if info_only:
        print("\n--- build commands (dry run) ---")
        for c in cmds:
            print(c)
            print("-" * 40)
        return

    if missing_req or missing_rec:
        print()
        if missing_req:
            ans_req = input(f"install {len(missing_req)} missing REQUIRED dep(s) first ({', '.join(missing_req)})? [y/N]: ").strip().lower()
            if ans_req == "y":
                for dep in missing_req:
                    install_flow(clean_pkg_name(dep), info_only=False, visited=visited)
        if missing_rec:
            ans_rec = input(f"install {len(missing_rec)} missing RECOMMENDED (not needed) dep(s) too ({', '.join(missing_rec)})? [y/N]: ").strip().lower()
            if ans_rec == "y":
                for dep in missing_rec:
                    install_flow(clean_pkg_name(dep), info_only=False, visited=visited)

    before = snapshot_fs()

    if not tar_url or not cmds:
        manual_fallback(page, page_url, "couldnt extract tarball + build commands", pkg_id, before)
        return

    jobs = os.cpu_count() or 1
    print(f"\n--- build commands for {raw_title} (MAKEFLAGS=-j{jobs}) ---")
    for c in cmds:
        print(c)
        print("-" * 40)

    ans = input(f"\ndownload and build {raw_title}? [y/N]: ").strip().lower()
    if ans != "y":
        return

    workdir = f"/var/tmp/lfspkg-build-{pkg_id}"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir, exist_ok=True)
    os.chdir(workdir)

    if not get_file(tar_url, workdir):
        manual_fallback(page, page_url, f"failed to fetch {os.path.basename(tar_url)}", pkg_id, before)
        return

    for p_url in patches:
        if not get_file(p_url, workdir):
            manual_fallback(page, page_url, f"failed to fetch patch {os.path.basename(p_url)}", pkg_id, before)
            return

    tarball = os.path.basename(tar_url)
    extract_cmd = ["unzip", "-q", tarball] if tarball.endswith(".zip") else ["tar", "-xf", tarball]
    if subprocess.run(extract_cmd).returncode != 0:
        manual_fallback(page, page_url, f"failed to extract {tarball}", pkg_id, before)
        return

    dirs = sorted([d for d in os.listdir(".") if os.path.isdir(d)], key=os.path.getmtime, reverse=True)
    if dirs:
        os.chdir(dirs[0])

    build_env = os.environ.copy()
    build_env.setdefault("MAKEFLAGS", f"-j{jobs}")
    build_env.setdefault("NINJAJOBS", str(jobs))

    for c in cmds:
        print(f"\nrunning:\n{c}\n")
        res = subprocess.run(["/bin/bash", "-ec", c], env=build_env)
        if res.returncode != 0:
            manual_fallback(page, page_url, f"command failed (exit {res.returncode})", pkg_id, before)
            return

    save_manifest(pkg_id, before)
    os.chdir("/tmp")
    shutil.rmtree(workdir, ignore_errors=True)

def usage():
    print("usage:\n  lfspkg <pkg>          search & install\n  lfspkg info <pkg>     dry-run search (no root needed)\n  lfspkg remove <pkg>   uninstall tracked pkg\n  lfspkg list           show tracked pkgs\n  lfspkg clean [--all]  wipe leftover build dirs (and index cache with --all)")
    sys.exit(1)

def main():
    if len(sys.argv) < 2:
        usage()

    cmd = sys.argv[1]
    if cmd == "remove":
        if len(sys.argv) < 3:
            usage()
        remove_pkg(sys.argv[2])
    elif cmd == "list":
        list_pkgs()
    elif cmd == "clean":
        clean_leftovers(refresh_cache="--all" in sys.argv)
    elif cmd == "info":
        if len(sys.argv) < 3:
            usage()
        install_flow(" ".join(sys.argv[2:]), info_only=True)
    else:
        install_flow(" ".join(sys.argv[1:]), info_only=False)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\ncancelled.")
        sys.exit(130)
