# US-001 Acceptance Guide: The right Engineer with the right expertise

1. Read "Choosing the Engineer" in `factory-source/shared/skills/factory-handoff/SKILL.md`. Each kind of work leads to one clear assignment, one Engineer edits at a time, and you are never asked to choose.
2. Read `.claude/agents/frontend-engineer.md` and `backend-engineer.md`. Each contains all the Engineer rules followed by a short focus section.
3. Skim the seven skills named in the Engineer profile, for example `.claude/skills/factory-react/SKILL.md`. Each says when to use it and when not to.
4. Run `python scripts/validate_specialist_profiles.py`. It exits 0 and reports valid profiles.
5. Run `python scripts/specialist_models.py status`. `frontend-engineer` and `backend-engineer` show the same model as `engineer`, marked `override:engineer`.
6. Optional, after release: run `specfactory refresh` in an application and confirm that the two profiles and seven skills are offered as new files for each installed provider.

Live agent behaviour is not exercised before release, by owner decision.
