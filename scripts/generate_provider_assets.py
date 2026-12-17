"""Generate provider-native shared Factory instructions and skill copies."""

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "factory-source" / "shared"
SKILLS = (
    "factory-handoff", "factory-retro", "factory-session-handoff", "factory-ux-audit",
    "factory-ux-design", "factory-ux-guidelines", "factory-ux-review", "requirements-discovery",
)
COPILOT_INSTRUCTION = ".github/instructions/software-factory.instructions.md"
CLAUDE_RULE = ".claude/rules/software-factory.md"


def rendered_files(source_root):
    source_root = Path(source_root)
    policy_path = source_root / "factory-policy.md"
    policy = policy_path.read_text(encoding="utf-8").rstrip() + "\n"
    files = {
        COPILOT_INSTRUCTION: f'---\napplyTo: "**"\n---\n\n{policy}'.encode("utf-8"),
        CLAUDE_RULE: policy.encode("utf-8"),
    }
    for skill in SKILLS:
        content = (source_root / "skills" / skill / "SKILL.md").read_bytes()
        files[f".github/skills/{skill}/SKILL.md"] = content
        files[f".claude/skills/{skill}/SKILL.md"] = content
    return files


def generate(source_root, output_root):
    output_root = Path(output_root)
    files = rendered_files(source_root)
    for relative, content in files.items():
        path = output_root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return tuple(sorted(files))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, default=SOURCE,
        help="canonical shared Factory source directory",
    )
    arguments = parser.parse_args(argv)
    try:
        generate(arguments.source, ROOT / "src" / "specfactory" / "assets")
    except (OSError, UnicodeError) as error:
        print(f"provider asset generation failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
