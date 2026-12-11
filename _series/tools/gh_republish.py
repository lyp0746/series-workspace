# -*- coding: utf-8 -*-
"""把本地改动推到 GitHub，并重建 release：**先建新包、校验齐、再删旧包**。

用法：
    python gh_republish.py mind-forks            # 只体检：看状态、将删什么
    python gh_republish.py mind-forks --go       # 真做：commit → tag → push → release → 传资产 → 校验 → 删旧
    python gh_republish.py --all --go            # 对 11 个有 remote 的仓依次做

纪律（AGENTS §7 / §8-11）：
  · commit message 用 -F 文件，避免 cmd.exe 切中文；
  · 资产名只用 ASCII（release/ 里本来就都是 ASCII）；
  · 先建新包并校验资产数，再删旧的 release 与 tag。
"""
import io, json, os, subprocess, sys, time, urllib.request, urllib.parse

ROOT = "D:/0_Article"
GIT = "D:/Git/cmd/git.exe"
DATE = "2026-12-11"
TAG = DATE
REPOS = ["knowledge-tradeoffs", "distinction-evolution", "capacity-cascade", "entropy-spiral",
         "impossibility-triangle", "interpretation-tradeoff", "emergence-critical",
         "mind-forks", "hotspot-bills", "resolution-grain", "graph-fracture"]
OWNER = "lyp0746"


def token():
    out = subprocess.run([GIT, "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise SystemExit("取不到 GitHub 凭据")


T = token()


def api(path, method="GET", data=None, raw=None, ctype="application/json"):
    url = "https://api.github.com" + path
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    req = urllib.request.Request(url, data=body, method=method,
                                 headers={"Authorization": "Bearer " + T, "User-Agent": "pi",
                                          "Accept": "application/vnd.github+json",
                                          "Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=900) as r:
        txt = r.read().decode("utf-8", "replace")
        return r.status, (json.loads(txt) if txt.strip().startswith(("{", "[")) else txt)


def sh(repo, *args, msg=None):
    p = subprocess.run([GIT] + list(args), cwd=os.path.join(ROOT, repo),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def title_of(repo):
    try:
        z = json.load(io.open(os.path.join(ROOT, repo, ".zenodo.json"), encoding="utf-8"))
        return z["title"].split(" / ")[0]
    except Exception:
        return repo


def assets_of(repo):
    d = os.path.join(ROOT, repo, "release")
    if not os.path.isdir(d):
        return []
    return [(f, os.path.join(d, f)) for f in sorted(os.listdir(d))
            if os.path.isfile(os.path.join(d, f)) and f.isascii()]


def do(repo, go=False):
    print("=" * 70)
    print(repo, "|", title_of(repo)[:40])
    st, rels = api(f"/repos/{OWNER}/{repo}/releases")
    st, tags = api(f"/repos/{OWNER}/{repo}/tags")
    st, br = api(f"/repos/{OWNER}/{repo}/branches/main")
    print(f"  现有 release {[r['tag_name'] for r in rels]} | tag {[t['name'] for t in tags]}")
    rc, out = sh(repo, "status", "--porcelain")
    changed = [l for l in out.splitlines() if l.strip()]
    print(f"  待提交 {len(changed)} 项")
    fs = assets_of(repo)
    print(f"  release/ 资产 {len(fs)} 个，合计 {sum(os.path.getsize(p) for _, p in fs)/1e6:.1f} MB")
    if not go:
        return

    # 0 身份（缺了就补，避免 commit 128）
    rc, who = sh(repo, "config", "user.name")
    if not who.strip():
        sh(repo, "config", "user.name", "李毅芃")
        print("  设 user.name")
    rc, mail = sh(repo, "config", "user.email")
    if not mail.strip():
        sh(repo, "config", "user.email", "1610369302@qq.com")
        print("  设 user.email")

    # 1 提交
    if changed:
        msg = os.path.join(os.environ.get("TEMP", "/tmp"), "ghmsg.txt")
        io.open(msg, "w", encoding="utf-8").write(
            f"{DATE}　重建与勘误\n\n"
            f"- 附录统一到 A–F；索引、交叉引用、章末顺序按规范校正。\n"
            f"- 产物重建：印刷版／阅读版／EPUB／Markdown／release。\n")
        sh(repo, "add", "-A")
        rc, out = sh(repo, "commit", "-F", msg)
        print("  commit:", rc, out.splitlines()[0][:70] if out else "")
    # 2 tag + push
    sh(repo, "tag", "-f", TAG)          # 始终把 tag 指到最新提交
    rc, out = sh(repo, "push", "origin", "main")
    print("  push main:", rc, out.splitlines()[-1][:70] if out else "")
    rc, out = sh(repo, "push", "-f", "origin", TAG)
    print("  push tag:", rc, out.splitlines()[-1][:70] if out else "")

    # 3 建 release
    exist = next((r for r in rels if r["tag_name"] == TAG), None)
    if exist:
        rid = exist["id"]
        print("  新 release 已存在：", rid)
    else:
        st, d = api(f"/repos/{OWNER}/{repo}/releases", "POST", {
            "tag_name": TAG, "name": f"{title_of(repo)[:60]}　{TAG}",
            "body": f"重排版与勘误版，{TAG}。正文、附录与索引按系列规范校正；产物全部重建。",
            "draft": False, "prerelease": False})
        rid = d["id"]
        print("  新 release:", rid)

    # 4 传资产
    st, cur = api(f"/repos/{OWNER}/{repo}/releases/{rid}")
    have = {a["name"] for a in cur.get("assets", [])}
    up = 0
    for name, path in fs:
        if name in have:
            continue
        data = open(path, "rb").read()
        u = f"https://uploads.github.com/repos/{OWNER}/{repo}/releases/{rid}/assets?name={urllib.parse.quote(name)}"
        req = urllib.request.Request(u, data=data, method="POST",
                                     headers={"Authorization": "Bearer " + T, "User-Agent": "pi",
                                              "Accept": "application/vnd.github+json",
                                              "Content-Type": "application/octet-stream"})
        with urllib.request.urlopen(req, timeout=1800) as r:
            r.read()
        up += 1
        print(f"    + {name:40s} {len(data)/1e6:6.1f} MB")
    st, cur = api(f"/repos/{OWNER}/{repo}/releases/{rid}")
    got = len(cur.get("assets", []))
    print(f"  校验：资产 {got} / 应有 {len(fs)}")
    if got < len(fs):
        raise SystemExit("资产不齐，不删旧包")

    # 5 删旧
    for r in rels:
        if r["tag_name"] != TAG:
            api(f"/repos/{OWNER}/{repo}/releases/{r['id']}", "DELETE")
            print("  删旧 release:", r["tag_name"])
    for t in tags:
        if t["name"] != TAG:
            api(f"/repos/{OWNER}/{repo}/git/refs/tags/{t['name']}", "DELETE")
            print("  删旧 tag:", t["name"])
    rc, out = sh(repo, "tag", "-l")
    for old in [x for x in out.split() if x and x != TAG]:
        sh(repo, "tag", "-d", old)
        print("  删本地 tag:", old)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    go = "--go" in sys.argv
    todo = REPOS if ("--all" in sys.argv) else args
    for r in todo:
        do(r, go)
