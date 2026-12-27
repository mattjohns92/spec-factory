"""Generate provider-native shared Factory instructions, skill copies, and specialist Engineers."""

import argparse
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "factory-source" / "shared"
ENGINEERS = ROOT / "src" / "specfactory" / "assets"
SKILLS = (
    "factory-api", "factory-background-jobs", "factory-browser-testing", "factory-caching", "factory-data",
    "factory-orm", "factory-postgres", "factory-python", "factory-react", "factory-typescript",
    "factory-web-ui",
    "factory-handoff", "factory-retro", "factory-session-handoff", "factory-ux-audit",
    "factory-ux-design", "factory-ux-guidelines", "factory-ux-review", "requirements-discovery",
)
COPILOT_INSTRUCTION = ".github/instructions/software-factory.instructions.md"
CLAUDE_RULE = ".claude/rules/software-factory.md"
PROFILE_PATHS = (".github/agents/{}.agent.md", ".claude/agents/{}.md")
SPECIALISTS = {
    "frontend-engineer": (
        "Frontend Engineer",
        "Implements approved user-facing work such as components, layouts, forms and client state.",
    ),
    "backend-engineer": (
        "Backend Engineer",
        "Implements approved server-side work such as APIs, business rules, data and authentication.",
    ),
}


def specialist_profile(engineer, role, focus):
    """Return the Engineer profile with the specialist's name, description, role, and focus section."""
    name, description = SPECIALISTS[role]
    for pattern, replacement in (
        (r"(?m)^name: Engineer$", f"name: {name}"),
        (r"(?m)^description: .*$", f"description: {description}"),
        (r"--role engineer --", f"--role {role} --"),
    ):
        engineer, count = re.subn(pattern, replacement, engineer)
        if count != 1:
            raise ValueError(f"Engineer profile must contain {pattern!r} exactly once, found {count}")
    return engineer.rstrip() + "\n\n" + focus.rstrip() + "\n"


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
    for role in SPECIALISTS:
        focus = (source_root / "roles" / f"{role}.md").read_text(encoding="utf-8")
        for pattern in PROFILE_PATHS:
            profile = (ENGINEERS / pattern.format("engineer")).read_text(encoding="utf-8")
            files[pattern.format(role)] = specialist_profile(profile, role, focus).encode("utf-8")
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
    except (OSError, ValueError) as error:
        print(f"provider asset generation failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
