"""Locate and load the bundled, versioned interactive assets."""

import importlib.util
from importlib import resources
from pathlib import Path
import sys

# Mirrors the engine's layout: the engine treats the parent of its own scripts/ directory as the source.
BUNDLED_ASSETS = (
    "BUNDLE_VERSION",
    ".github/agents/factory-lead.agent.md",
    ".github/agents/architect.agent.md",
    ".github/agents/engineer.agent.md",
    ".github/agents/qa-engineer.agent.md",
    ".github/agents/code-reviewer.agent.md",
    ".github/agents/ux-designer.agent.md",
    ".github/agents/frontend-engineer.agent.md",
    ".github/agents/backend-engineer.agent.md",
    ".github/instructions/software-factory.instructions.md",
    ".github/skills/factory-handoff/SKILL.md",
    ".github/skills/requirements-discovery/SKILL.md",
    ".github/skills/factory-retro/SKILL.md",
    ".github/skills/factory-session-handoff/SKILL.md",
    ".github/skills/factory-ux-audit/SKILL.md",
    ".github/skills/factory-ux-design/SKILL.md",
    ".github/skills/factory-ux-guidelines/SKILL.md",
    ".github/skills/factory-ux-review/SKILL.md",
    ".github/skills/factory-api/SKILL.md",
    ".github/skills/factory-background-jobs/SKILL.md",
    ".github/skills/factory-browser-testing/SKILL.md",
    ".github/skills/factory-caching/SKILL.md",
    ".github/skills/factory-data/SKILL.md",
    ".github/skills/factory-orm/SKILL.md",
    ".github/skills/factory-postgres/SKILL.md",
    ".github/skills/factory-python/SKILL.md",
    ".github/skills/factory-react/SKILL.md",
    ".github/skills/factory-typescript/SKILL.md",
    ".github/skills/factory-web-ui/SKILL.md",
    ".github/hooks/factory-analytics.json",
    ".claude/agents/factory-lead.md",
    ".claude/agents/architect.md",
    ".claude/agents/engineer.md",
    ".claude/agents/qa-engineer.md",
    ".claude/agents/code-reviewer.md",
    ".claude/agents/ux-designer.md",
    ".claude/agents/frontend-engineer.md",
    ".claude/agents/backend-engineer.md",
    ".claude/rules/software-factory.md",
    ".claude/skills/factory-handoff/SKILL.md",
    ".claude/skills/requirements-discovery/SKILL.md",
    ".claude/skills/factory-retro/SKILL.md",
    ".claude/skills/factory-session-handoff/SKILL.md",
    ".claude/skills/factory-ux-audit/SKILL.md",
    ".claude/skills/factory-ux-design/SKILL.md",
    ".claude/skills/factory-ux-guidelines/SKILL.md",
    ".claude/skills/factory-ux-review/SKILL.md",
    ".claude/skills/factory-api/SKILL.md",
    ".claude/skills/factory-background-jobs/SKILL.md",
    ".claude/skills/factory-browser-testing/SKILL.md",
    ".claude/skills/factory-caching/SKILL.md",
    ".claude/skills/factory-data/SKILL.md",
    ".claude/skills/factory-orm/SKILL.md",
    ".claude/skills/factory-postgres/SKILL.md",
    ".claude/skills/factory-python/SKILL.md",
    ".claude/skills/factory-react/SKILL.md",
    ".claude/skills/factory-typescript/SKILL.md",
    ".claude/skills/factory-web-ui/SKILL.md",
    "scripts/install_factory.py",
    "scripts/upgrade_factory.py",
    "scripts/check_factory_readiness.py",
    "scripts/validate_specialist_profiles.py",
    "scripts/specialist_models.py",
    "scripts/factory_events.py",
)

_modules = {}


def asset_root():
    return Path(str(resources.files("specfactory").joinpath("assets")))


def missing_assets(root=None):
    root = asset_root() if root is None else Path(root)
    return [name for name in BUNDLED_ASSETS if not (root / name).is_file()]


def load_script(name):
    """Import a bundled script under a private module name, without writing bytecode."""
    if name in _modules:
        return _modules[name]
    path = asset_root() / "scripts" / f"{name}.py"
    module_name = f"specfactory_bundled_{name}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(module_name, None)
        raise
    finally:
        sys.dont_write_bytecode = previous
    _modules[name] = module
    return module
