"""Versioned local resource library for the 小帅 series."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
from tempfile import TemporaryDirectory
import unicodedata
from urllib.parse import quote


KINDS = {"sfx": "音效与背景音", "font": "字体", "sticker": "静态贴纸",
         "motion": "物件动效", "camera": "运镜", "edit": "剪辑手法",
         "follow": "镜头跟随", "transition": "镜头切换"}
SCOPES = ("project", "redistributable", "reference-only")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}")


def default_library():
    return Path(__file__).resolve().parents[1] / "assets" / "小帅系列库"


def project_root(library):
    for root in library.parents:
        if (root / "projects").is_dir() and (root / ".git").exists():
            return root
    return library.parent.parent if library.parent.name == "assets" else library.parent


def child(root, *names, mkdir=False):
    path = root
    for name in names:
        path = path / name
        if path.is_symlink():
            raise ValueError(f"条目路径中有符号链接：{path}")
        if mkdir:
            path.mkdir(exist_ok=True)
    return path


def nonblank(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} 需要填写文字")
    return value.strip()


def matched(value, pattern, label):
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"无效的 {label}：{value}")
    return value


def read_json(file):
    if file.is_symlink():
        raise ValueError(f"清单不能是符号链接：{file}")
    obj = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(obj, dict):
        raise ValueError(f"需要 JSON 对象：{file}")
    return obj


def normalize(raw):
    meta = {key: nonblank(raw.get(key), key) for key in ("title", "source", "usage")}
    meta["id"] = matched(raw.get("id"), ID, "id")
    meta["version"] = matched(raw.get("version"), VERSION, "version")
    meta["kind"] = raw.get("kind")
    if meta["kind"] not in KINDS:
        raise ValueError(f"kind 选择 {', '.join(KINDS)}")
    rights = raw.get("rights")
    if not isinstance(rights, dict) or rights.get("scope") not in SCOPES:
        raise ValueError(f"rights.scope 选择 {', '.join(SCOPES)}")
    meta["rights"] = {"scope": rights["scope"], "note": nonblank(rights.get("note"), "rights.note")}
    if "evidence" in raw:
        meta["evidence"] = nonblank(raw["evidence"], "evidence")
    tags = raw.get("tags", [])
    if not isinstance(tags, list):
        raise ValueError("tags 需要关键词列表")
    meta["tags"] = sorted({nonblank(tag, "tag") for tag in tags})
    return meta


def file_entries(raw):
    entries = raw.get("files")
    if not isinstance(entries, list):
        raise ValueError("files 需要文件列表")
    if raw["rights"]["scope"] == "reference-only" and entries:
        raise ValueError("仅供观摩的条目只登记来源和观察，files 应为空")
    if raw["rights"]["scope"] != "reference-only" and not entries:
        raise ValueError("可取用的条目至少要有一个文件")
    names, parents = set(), set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("files 的每个成员需要是对象")
        name = nonblank(entry.get("path"), "files.path")
        if "\\" in name or ":" in name or any(p in ("", ".", "..") for p in name.split("/")):
            raise ValueError(f"素材名需要是包内相对路径：{name}")
        folded = PurePosixPath(unicodedata.normalize("NFC", name).casefold())
        if folded in names or folded in parents or names.intersection(folded.parents):
            raise ValueError(f"文件名重复或目录名冲突：{name}")
        names.add(folded)
        parents.update(folded.parents)
        yield name, entry


def digest(file):
    hasher = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def pack(manifest, raw, bundle):
    meta = normalize(raw)
    payload = child(bundle, "files", mkdir=True)
    files = []
    for name, entry in file_entries(raw):
        origin = manifest.parent / nonblank(entry.get("src"), "files.src")
        if not origin.is_file():
            raise ValueError(f"找不到素材文件：{origin}")
        target = payload / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, target)
        files.append({"path": name, "sha256": digest(target)})
    meta["files"] = sorted(files, key=lambda file: file["path"])
    (bundle / "manifest.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return meta


def inspect_bundle(folder, expected=None, verify=False):
    raw = read_json(folder / "manifest.json")
    meta = normalize(raw)
    if folder.name != "v" + meta["version"] or folder.parent.name != meta["id"]:
        raise ValueError(f"目录和版本不一致：{folder}")
    files = []
    for name, entry in file_entries(raw):
        checksum = matched(entry.get("sha256"), re.compile(r"[0-9a-f]{64}"), "sha256")
        files.append({"path": name, "sha256": checksum})
    meta["files"] = sorted(files, key=lambda file: file["path"])
    if expected is not None and meta != expected:
        raise ValueError(f"已有版本内容不同，请登记新版本：{folder}")
    if verify:
        if {p.name for p in folder.iterdir()} != {"files", "manifest.json"}:
            raise ValueError(f"版本目录内出现额外内容：{folder}")
        payload = child(folder, "files")
        if not payload.is_dir():
            raise ValueError(f"缺少素材目录：{payload}")
        actual = set()
        for p in payload.rglob("*"):
            if p.is_symlink():
                raise ValueError(f"素材包中有符号链接：{p}")
            if not p.is_dir():
                actual.add(p.relative_to(payload).as_posix())
        if actual != {f["path"] for f in files}:
            raise ValueError(f"素材文件与清单不一致：{payload}")
        for file in files:
            p = payload / file["path"]
            if not p.is_file() or digest(p) != file["sha256"]:
                raise ValueError(f"素材校验失败：{p}")
    return meta


def publish(candidate, dest, meta):
    # An atomic rename cannot replace another completed (nonempty) bundle.
    if not dest.exists() and not dest.is_symlink():
        try:
            candidate.rename(dest)
            return
        except OSError:
            if not dest.is_dir():
                raise
    child(dest.parent, dest.name)
    inspect_bundle(dest, meta, verify=True)


def versions(library, item):
    folder = child(library, "条目", matched(item, ID, "id"))
    if not folder.exists():
        return []
    result = [inspect_bundle(child(folder, path.name)) for path in folder.iterdir()
              if path.name.startswith("v") and VERSION.fullmatch(path.name[1:])]
    return sorted(result, key=lambda m: tuple(map(int, m["version"].split("."))), reverse=True)


def select(library, spec):
    item, at, version = spec.partition("@")
    matched(item, ID, "id")
    if at:
        path = child(library, "条目", item, "v" + matched(version, VERSION, "version"))
        meta = inspect_bundle(path)
    else:
        known = versions(library, item)
        if not known:
            raise ValueError(f"素材库里没有 {item}")
        meta = known[0]
        path = child(library, "条目", item, "v" + meta["version"])
    return path, meta


def add(library, manifest):
    raw = read_json(manifest)
    meta = normalize(raw)
    library.mkdir(parents=True, exist_ok=True)
    parent = child(library, "条目", meta["id"], mkdir=True)
    dest = child(parent, "v" + meta["version"])
    with TemporaryDirectory(dir=parent) as tmp:
        candidate = child(Path(tmp), "bundle", mkdir=True)
        publish(candidate, dest, pack(manifest, raw, candidate))
    markdown_index(library, library / "目录.md")
    print(dest)


def find_matches(library, query="", kind=None, all_versions=False):
    root = child(library, "条目")
    words = query.casefold().split()
    for item in sorted(root.iterdir()) if root.is_dir() else ():
        if not ID.fullmatch(item.name):
            continue
        known = versions(library, item.name)
        for meta in known if all_versions else known[:1]:
            if kind and meta["kind"] != kind:
                continue
            fields = [meta[key] for key in ("id", "title", "usage", "source", "kind")]
            text = " ".join(fields + meta["tags"] + [meta["rights"]["scope"], meta.get("evidence", "")]).casefold()
            if all(word in text for word in words):
                yield meta


def search(library, args):
    matches = list(find_matches(library, args.query, args.kind, args.all_versions))
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    else:
        for meta in matches:
            print(f"{meta['id']}@{meta['version']}\t{meta['kind']}\t{meta['title']}\t{meta['rights']['scope']}")


def render_index(library, base):
    lines = ["# 小帅系列素材库", "",
             "每条链接打开该版本的清单，可查看文件、来源和许可。完整版本列表可用 search --all-versions 查询。"]
    entries = list(find_matches(library))
    for kind, category in KINDS.items():
        selected = [entry for entry in entries if entry["kind"] == kind]
        if not selected:
            continue
        lines += ["", f"## {category}"]
        for meta in selected:
            folder = library / "条目" / meta["id"] / ("v" + meta["version"])
            prefix = quote(os.path.relpath(folder, base), safe="/.")
            lines += ["", f"### {meta['title']}", "",
                      f"[{meta['id']}@{meta['version']}]({prefix}/manifest.json) · {meta['rights']['scope']}",
                      "", meta["usage"]]
            if meta.get("evidence"):
                lines += ["", meta["evidence"]]
            if meta["files"]:
                lines.append("")
            for file in meta["files"]:
                name = file["path"]
                label = name.replace("[", r"\[").replace("]", r"\]")
                lines.append(f"- [{label}]({prefix}/files/{quote(name)})")
    return "\n".join(lines) + "\n"


def markdown_index(library, output):
    if output is None:
        print(render_index(library, library), end="")
        return
    if output.resolve().is_relative_to(library / "条目"):
        raise ValueError("目录文件应保存在条目版本目录之外")
    output.parent.mkdir(parents=True, exist_ok=True)
    library.mkdir(parents=True, exist_ok=True)
    # Serialize the snapshot read and its replacement, including parallel registrations.
    lock_fd = os.open(library, os.O_RDONLY)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        with TemporaryDirectory(dir=output.parent) as tmp:
            staged = Path(tmp) / "index.md"
            staged.write_text(render_index(library, output.resolve().parent), encoding="utf-8")
            staged.replace(output)
    finally:
        os.close(lock_fd)


def use(library, spec, project):
    source, meta = select(library, spec)
    scope = meta["rights"]["scope"]
    if scope == "reference-only":
        raise ValueError("此条目仅供观摩，请用 show 阅读来源和使用观察")
    project = project.resolve(strict=True)
    workspace = project_root(library)
    folder = "assets" if (project / "project.json").is_file() else "素材"
    target_root = project / folder / "系列库"
    if not project.is_dir() or project == workspace or target_root.is_relative_to(library) or library.is_relative_to(target_root):
        raise ValueError("请指定已经创建的独立影片目录")
    if scope == "project" and not project.is_relative_to(workspace):
        raise ValueError(f"此素材的使用范围限于本项目：{workspace}")
    inspect_bundle(source, verify=True)
    parent = child(project, folder, "系列库", meta["id"], mkdir=True)
    dest = child(parent, "v" + meta["version"])
    with TemporaryDirectory(dir=parent) as tmp:
        candidate = Path(tmp) / "bundle"
        shutil.copytree(source, candidate)
        publish(candidate, dest, meta)
    print(dest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--library", type=Path, help="覆盖项目共用素材库位置")
    commands = cli.add_subparsers(dest="command", required=True)
    register = commands.add_parser("add", help="按清单登记不可变版本")
    register.add_argument("manifest", type=Path)
    find = commands.add_parser("search", help="按词及类别检索")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--kind", choices=KINDS)
    find.add_argument("--all-versions", action="store_true")
    find.add_argument("--json", action="store_true")
    index = commands.add_parser("index", help="生成可点按的 Markdown 目录")
    index.add_argument("--output", type=Path)
    detail = commands.add_parser("show", help="读取条目元数据")
    detail.add_argument("spec", metavar="ID[@VERSION]")
    fetch = commands.add_parser("use", help="复制指定版本到影片")
    fetch.add_argument("spec", metavar="ID[@VERSION]")
    fetch.add_argument("project", type=Path)
    args = cli.parse_args()
    try:
        library = args.library.resolve() if args.library else default_library()
        if args.command == "add":
            add(library, args.manifest)
        elif args.command == "search":
            search(library, args)
        elif args.command == "index":
            markdown_index(library, args.output)
        elif args.command == "show":
            print(json.dumps(select(library, args.spec)[1], ensure_ascii=False, indent=2))
        else:
            use(library, args.spec, args.project)
    except (OSError, ValueError) as exc:
        cli.exit(1, f"素材库：{exc}\n")


if __name__ == "__main__":
    main()
