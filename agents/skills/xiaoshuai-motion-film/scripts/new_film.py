"""Initialize the Xiaoshuai template in a new film or a Mercury manuscript project."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import web_references

SKILL = Path(__file__).resolve().parents[1]
LAYOUT = SKILL.parents[2] / "src/project-layout.json"


def install(staged, project):
    """Preserve existing drafts and customized files when installing or retrying."""
    for source in staged.rglob("*"):
        target = project / source.relative_to(staged)
        if source.is_dir():
            if target.is_symlink():
                raise ValueError(f"模板目录不能是软链接：{target}")
            target.mkdir(exist_ok=True)
        elif not target.exists():
            try:
                os.link(source, target)
            except FileExistsError:
                if not target.is_file():
                    raise


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    cli.add_argument("manuscript", nargs="?", help="原稿文件或 -，已建档时可以省略")
    cli.add_argument("--use", action="append", default=[], metavar="ID[@VERSION]")
    cli.add_argument("--library", type=Path)
    cli.add_argument("--offline", action="store_true", help="使用现有本地参考，跳过网站查新")
    args = cli.parse_args()
    project = args.project.resolve()
    existing = project.is_dir()
    if existing and not (project / "project.json").is_file():
        cli.error("现有目录缺少 project.json，请指定已建档的影片")
    if existing and args.manuscript:
        cli.error("已建档项目请省略原稿参数，直接使用本片稿件")
    if not existing and not args.manuscript:
        cli.error("首次建片需要原稿")
    layout = json.loads(LAYOUT.read_text())
    project.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=project.parent) as tmp:
        stage = Path(tmp) / "film"
        for directory in layout["directories"]:
            folder = stage / directory
            folder.mkdir(parents=True)
            (folder / ".gitkeep").touch()
        state = deepcopy(layout["state"])
        state["title"] = project.name
        if args.manuscript:
            original = sys.stdin.buffer.read() if args.manuscript == "-" else Path(args.manuscript).read_bytes()
            if not original.decode("utf-8").strip():
                cli.error("原稿为空")
            state["files"]["original"] = "manuscript/original.md"
            (stage / state["files"]["original"]).write_bytes(original)
        (stage / "project.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n")
        for source, dest in [("工程", "src"), ("素材", "assets")]:
            shutil.copytree(SKILL / "assets/series" / source, stage / dest, dirs_exist_ok=True)
        command = [sys.executable, str(SKILL / "scripts/library.py")]
        if args.library:
            command.extend(["--library", str(args.library.resolve())])
        for selection in args.use:
            subprocess.run([*command, "use", selection, str(stage)], check=True)
        if not args.offline and not (project / "reference/开片网站参考.md").exists():
            cache = stage / "reference/网站动态参考"
            shutil.copytree(SKILL / "assets/网站动态参考", cache)
            try:
                discovery = web_references.refresh(cache=cache)
                note = web_references.report(discovery, brief=True)
            except (OSError, ValueError) as error:
                print(f"网站查新失败：{error}", file=sys.stderr)
                note = "# 开片网站参考\n\n查新失败，本片可使用随附的本地参考。\n"
            (stage / "reference/开片网站参考.md").write_text(note)
        if existing:
            install(stage, project)
        else:
            stage.rename(project)
    print(project)


if __name__ == "__main__":
    main()
