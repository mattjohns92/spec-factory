import argparse
import json
import os
from pathlib import Path
import re
import sys

try:
    import yaml
except ImportError:
    yaml = None


PROFILE_FILES = (
    "factory-lead.agent.md",
    "architect.agent.md",
    "engineer.agent.md",
    "qa-engineer.agent.md",
    "code-reviewer.agent.md",
    "ux-designer.agent.md",
    "frontend-engineer.agent.md",
    "backend-engineer.agent.md",
)
REVIEWER_PROFILE = "code-reviewer.agent.md"
REVIEWER_TOOLS = {"read", "grep", "glob"}
CLAUDE_REVIEWER_TOOLS = {"Read", "Grep", "Glob"}
UX_PROFILE = "ux-designer.agent.md"
# The UX Designer may read, search, load skills, and use these Playwright MCP tools. Anything else
# is rejected, including a whole-server grant, so editing, shell, delegation, code execution, file
# upload, and unknown tools all fail closed.
UX_TOOLS = {"read", "grep", "glob", "skill"}
CLAUDE_UX_TOOLS = {"Read", "Grep", "Glob", "Skill"}
UX_BROWSER_TOOLS = {
    "browser_click", "browser_close", "browser_console_messages", "browser_fill_form",
    "browser_find", "browser_handle_dialog", "browser_hover", "browser_navigate",
    "browser_navigate_back", "browser_press_key", "browser_resize", "browser_select_option",
    "browser_snapshot", "browser_tabs", "browser_take_screenshot", "browser_type",
    "browser_wait_for",
}
# These would add servers, commands, permissions, or (for Claude Code memory) file editing tools
# that the tool list does not show.
UX_FORBIDDEN_FIELDS = ("mcpServers", "mcp-servers", "hooks", "permissionMode", "memory")
PROVIDERS = {
    "copilot": (
        ".github/agents",
        ".github/instructions/software-factory.instructions.md",
        ".github/skills",
    ),
    "claude": (
        ".claude/agents",
        ".claude/rules/software-factory.md",
        ".claude/skills",
    ),
}
# On-demand engineering skills, named for the technology they cover.
TECHNICAL_SKILLS = (
    "factory-api", "factory-background-jobs", "factory-browser-testing", "factory-caching", "factory-data",
    "factory-orm", "factory-postgres", "factory-python", "factory-react", "factory-typescript",
    "factory-web-ui",
)
SKILL_FILES = (
    "factory-handoff", "factory-retro", "factory-session-handoff", "factory-ux-audit",
    "factory-ux-design", "factory-ux-guidelines", "factory-ux-review", "requirements-discovery",
    *TECHNICAL_SKILLS,
)
# Shipped after v0.3.0: older installs may not have them. The install manifest check still
# reports one that was recorded and is missing.
OPTIONAL_PROFILES = (UX_PROFILE, "frontend-engineer.agent.md", "backend-engineer.agent.md")
OPTIONAL_SKILLS = (
    "factory-session-handoff", "factory-ux-audit", "factory-ux-design", "factory-ux-guidelines",
    "factory-ux-review", *TECHNICAL_SKILLS,
)

_KEY_LINE = re.compile(r"([A-Za-z][A-Za-z0-9_-]*):(?: +(.*))?")
_YAML_WORD = re.compile(r"(?:true|false|yes|no|on|off|null|y|n|~)", re.IGNORECASE)
_PRINTABLE = re.compile("[\x20-\x7e\xa0-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]*")
_PLAIN_INDICATOR = re.compile(r":[ \t]|[ \t]#|:$")
_SURROGATE_ESCAPE = re.compile(r"\\u[dD][89a-fA-F]")


class _Unsupported(Exception):
    pass


def _json_flow_ok(value):
    if isinstance(value, dict):
        return all(isinstance(key, str) and _json_flow_ok(item) for key, item in value.items())
    if isinstance(value, list):
        return all(_json_flow_ok(item) for item in value)
    return isinstance(value, str) or (isinstance(value, int) and not isinstance(value, bool))


def _fallback_scalar(text):
    # The fallback accepts only what PyYAML parses identically; everything else is unsupported.
    text = (text or "").strip(" ")
    if not text:
        raise _Unsupported
    if text[0] == "{":
        # A single-line JSON object (used for inline agent hooks) is also a YAML flow mapping.
        if _SURROGATE_ESCAPE.search(text):
            raise _Unsupported
        try:
            value = json.loads(text)
        except ValueError:
            raise _Unsupported from None
        if not isinstance(value, dict) or not _json_flow_ok(value):
            raise _Unsupported
        return value
    if text[0] == '"' or text[0] == "[":
        if _SURROGATE_ESCAPE.search(text):
            raise _Unsupported
        try:
            value = json.loads(text)
        except ValueError:
            raise _Unsupported from None
        if text[0] == '"':
            strings = [value]
        elif isinstance(value, list):
            strings = value
        else:
            raise _Unsupported
        if not all(isinstance(item, str) for item in strings):
            raise _Unsupported
        return value
    if text[0] == "'":
        if len(text) < 2 or text[-1] != "'" or "'" in text[1:-1]:
            raise _Unsupported
        return text[1:-1]
    if text in ("true", "false"):
        return text == "true"
    if not text[0].isascii() or not text[0].isalpha() or _PLAIN_INDICATOR.search(text):
        raise _Unsupported
    if _YAML_WORD.fullmatch(text):
        raise _Unsupported
    return text


def _fallback_metadata(lines):
    metadata = {}
    for line in lines:
        if not line.strip(" "):
            continue
        if not _PRINTABLE.fullmatch(line):
            raise _Unsupported
        match = _KEY_LINE.fullmatch(line.rstrip(" \t"))
        if match is None or _YAML_WORD.fullmatch(match.group(1)):
            raise _Unsupported
        metadata[match.group(1)] = _fallback_scalar(match.group(2))
    if not metadata:
        raise _Unsupported
    return metadata


def _report_duplicate_keys(keys, relative_path, findings):
    for key in sorted({key for key in keys if keys.count(key) > 1}):
        findings.append(f"{relative_path}: duplicate frontmatter key '{key}'")


def _frontmatter(content, relative_path, findings, unique_keys=False):
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        findings.append(f"{relative_path}: missing YAML frontmatter opening delimiter '---'")
        return None

    closing_index = next(
        (index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---"),
        None,
    )
    if closing_index is None:
        findings.append(f"{relative_path}: missing YAML frontmatter closing delimiter '---'")
        return None

    if yaml is None:
        try:
            metadata = _fallback_metadata(lines[1:closing_index])
        except _Unsupported:
            findings.append(
                f"{relative_path}: unsupported frontmatter syntax; install PyYAML to validate"
            )
            return None
        if unique_keys:
            keys = [line.partition(":")[0] for line in lines[1:closing_index] if line.strip(" ")]
            _report_duplicate_keys(keys, relative_path, findings)
        return metadata

    text = "\n".join(lines[1:closing_index])
    try:
        metadata = yaml.safe_load(text)
    except yaml.YAMLError as error:
        detail = getattr(error, "problem", None) or str(error).splitlines()[0]
        findings.append(f"{relative_path}: invalid YAML frontmatter: {detail}")
        return None

    if not isinstance(metadata, dict):
        findings.append(f"{relative_path}: YAML frontmatter must be a mapping")
        return None
    if unique_keys:
        # safe_load silently keeps the last duplicate, so inspect the keys before they are merged.
        keys = [key.value for key, _ in yaml.compose(text, Loader=yaml.SafeLoader).value]
        _report_duplicate_keys(keys, relative_path, findings)
    return metadata


def _validate_profile(profile_path, relative_path, findings, provider="copilot"):
    try:
        content = profile_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        findings.append(f"{relative_path}: unable to read profile: {error}")
        return

    profile_name = relative_path.rsplit("/", 1)[-1]
    is_ux_profile = profile_name in (UX_PROFILE, "ux-designer.md")
    metadata = _frontmatter(content, relative_path, findings, unique_keys=is_ux_profile)
    if metadata is None:
        return

    for field in ("name", "description"):
        value = metadata.get(field)
        if not isinstance(value, str) or not value.strip():
            findings.append(f"{relative_path}: '{field}' must be a non-empty string")

    if provider == "copilot":
        if metadata.get("include-custom-instructions") is not True:
            findings.append(f"{relative_path}: 'include-custom-instructions' must be true")
    else:
        tools = metadata.get("tools")
        if not isinstance(tools, str) or not tools.strip():
            findings.append(f"{relative_path}: 'tools' must be a non-empty Claude tool list")
        if "settingSources" in metadata:
            findings.append(f"{relative_path}: must inherit project instructions")

    if is_ux_profile:
        _validate_ux_tools(metadata, relative_path, findings, provider)
        return
    if profile_name not in (REVIEWER_PROFILE, "code-reviewer.md"):
        return
    if provider == "copilot":
        if metadata.get("strict-tools-list") is not True:
            findings.append(f"{relative_path}: 'strict-tools-list' must be true")
        tools = metadata.get("tools")
        if not isinstance(tools, list):
            findings.append(f"{relative_path}: 'tools' must be a list")
            return
        if any(not isinstance(tool, str) for tool in tools):
            findings.append(f"{relative_path}: every entry in 'tools' must be a string")
            return
        if len(tools) != len(set(tools)):
            findings.append(f"{relative_path}: 'tools' must not contain duplicate entries")
        if set(tools) != REVIEWER_TOOLS:
            findings.append(f"{relative_path}: 'tools' must contain exactly read, grep, and glob")
    else:
        tools = metadata.get("tools")
        if isinstance(tools, str) and set(part.strip() for part in tools.split(",")) != CLAUDE_REVIEWER_TOOLS:
            findings.append(f"{relative_path}: reviewer tools must contain exactly Read, Grep, and Glob")


def _validate_ux_tools(metadata, relative_path, findings, provider):
    for field in UX_FORBIDDEN_FIELDS:
        if field in metadata:
            findings.append(f"{relative_path}: must not set '{field}'")
    if provider == "copilot":
        if metadata.get("strict-tools-list") is not True:
            findings.append(f"{relative_path}: 'strict-tools-list' must be true")
        tools = metadata.get("tools")
        if not isinstance(tools, list) or any(not isinstance(tool, str) for tool in tools):
            findings.append(f"{relative_path}: 'tools' must be a list of strings")
            return
        rejected = set(tools) - UX_TOOLS - {f"playwright/{tool}" for tool in UX_BROWSER_TOOLS}
    else:
        tools = metadata.get("tools")
        if not isinstance(tools, str):
            return  # already reported as an invalid Claude tool list
        rejected = (
            {tool.strip() for tool in tools.split(",")} - CLAUDE_UX_TOOLS
            - {f"mcp__playwright__{tool}" for tool in UX_BROWSER_TOOLS}
        )
    if rejected:
        findings.append(
            f"{relative_path}: 'tools' must not grant {', '.join(sorted(rejected))}"
        )


def _validate_skills(root, skill_root, findings):
    for skill in SKILL_FILES:
        relative = f"{skill_root}/{skill}/SKILL.md"
        path = root / relative
        if skill in OPTIONAL_SKILLS and not os.path.lexists(path):
            continue
        if not path.is_file():
            findings.append(f"{relative}: missing")
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            findings.append(f"{relative}: unable to read skill: {error}")
            continue
        metadata = _frontmatter(content, relative, findings)
        if metadata is not None:
            for field in ("name", "description"):
                value = metadata.get(field)
                if not isinstance(value, str) or not value.strip():
                    findings.append(f"{relative}: '{field}' must be a non-empty string")


def validate_profiles(repository_root, providers=("copilot", "claude")):
    repository_root = Path(repository_root)
    findings = []
    for provider in providers:
        if provider not in PROVIDERS:
            findings.append(f"unsupported provider: {provider}")
            continue
        agent_root, instruction_path, skill_root = PROVIDERS[provider]
        for filename in PROFILE_FILES:
            if provider == "copilot":
                name = filename
            else:
                name = filename.removesuffix(".agent.md") + ".md"
            relative = f"{agent_root}/{name}"
            if filename in OPTIONAL_PROFILES and not os.path.lexists(repository_root / relative):
                continue
            _validate_profile(repository_root / relative, relative, findings, provider=provider)
        try:
            instruction = (repository_root / instruction_path).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            findings.append(f"{instruction_path}: unable to read shared instructions: {error}")
        else:
            if provider == "copilot" and 'applyTo: "**"' not in instruction:
                findings.append(f"{instruction_path}: must apply to all project files")
            if "Shared Software Factory Policy" not in instruction:
                findings.append(f"{instruction_path}: shared Factory policy is missing")
        _validate_skills(repository_root, skill_root, findings)
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate Copilot and Claude specialist profiles.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="repository root to validate (defaults to the repository containing this script)",
    )
    arguments = parser.parse_args(argv)
    repository_root = arguments.root.expanduser()
    if not repository_root.is_dir() or not (repository_root / ".github" / "agents").is_dir():
        parser.error(f"--root must contain a .github/agents directory: {repository_root}")

    providers = ("copilot", "claude")
    manifest_path = repository_root / ".github/software-factory/install-manifest.json"
    if manifest_path.is_file():
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            try:
                readiness = __import__("check_factory_readiness")
            finally:
                sys.path.pop(0)
            providers = readiness.installed_factory_providers(repository_root) or providers
        except Exception:
            pass
    findings = validate_profiles(repository_root, providers=providers)
    if findings:
        print("Specialist profile validation failed:", file=sys.stderr)
        for finding in findings:
            print(f"- {finding}", file=sys.stderr)
        return 1

    print(
        "Provider-native specialist profiles and shared assets are valid for "
        + " and ".join(provider.title() for provider in providers)
        + "."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
