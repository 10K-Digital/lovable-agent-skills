from __future__ import annotations

import json
import re
import secrets
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MIGRATOR = ROOT / "plugins" / "lovable" / "scripts" / "migrate-workspace.py"
ARCHITECTURE_DETECTOR = ROOT / "plugins" / "lovable" / "scripts" / "detect-architecture.py"
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


class PackagingTests(unittest.TestCase):
    def test_codex_plugin_manifest_and_mcp_validate(self) -> None:
        manifest = json.loads((ROOT / "plugins/lovable/.codex-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], "lovable")
        self.assertTrue(SEMVER.fullmatch(manifest["version"]))
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertEqual(manifest["mcpServers"], json.loads((ROOT / "plugins/lovable/.mcp.json").read_text()))
        interface = manifest["interface"]
        for field in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
            self.assertTrue(interface[field])
        self.assertLessEqual(len(interface["defaultPrompt"]), 3)
        self.assertTrue((ROOT / "plugins/lovable/skills").is_dir())
        self.assertFalse(set(manifest) & {"hooks"})
        claude_manifest = json.loads((ROOT / "plugins/lovable/.claude-plugin/plugin.json").read_text())
        self.assertEqual(claude_manifest["hooks"], "./hooks/claude-hooks.json")
        claude_hooks = json.loads((ROOT / "plugins/lovable/hooks/claude-hooks.json").read_text())["hooks"]
        self.assertEqual(set(claude_hooks), {"Start", "Stop"})

    def test_marketplace_points_at_repository_plugin(self) -> None:
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["source"]["path"], "./plugins/lovable")
        self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
        self.assertEqual(entry["policy"]["authentication"], "ON_INSTALL")

    def test_official_lovable_mcp_is_streamable_http_config(self) -> None:
        mcp = json.loads((ROOT / "plugins/lovable/.mcp.json").read_text())
        server = mcp["lovable"]
        self.assertEqual(server["type"], "http")
        self.assertEqual(server["url"], "https://mcp.lovable.dev")

    def test_bundled_hooks_include_codex_and_claude_start_events(self) -> None:
        hooks = json.loads((ROOT / "plugins/lovable/hooks/hooks.json").read_text())["hooks"]
        self.assertIn("SessionStart", hooks)
        self.assertIn("Start", hooks)
        self.assertIn("Stop", hooks)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", hooks["SessionStart"][0]["hooks"][0]["command"])

    def test_skills_have_agent_skills_metadata(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate_skills.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_architecture_detector_handles_vite_and_tanstack_markers(self) -> None:
        with tempfile.TemporaryDirectory() as tempdir:
            root = Path(tempdir)
            (root / "vite.config.ts").write_text("export default {}\n")
            result = subprocess.run(
                [sys.executable, str(ARCHITECTURE_DETECTOR), str(root)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(json.loads(result.stdout)["architecture"], "vite-spa")
            (root / "vite.config.ts").unlink()
            (root / "app.config.ts").write_text("export default {}\n")
            result = subprocess.run(
                [sys.executable, str(ARCHITECTURE_DETECTOR), str(root)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(json.loads(result.stdout)["architecture"], "tanstack-start")

    def test_fallback_contract_documents_mcp_failure_classes(self) -> None:
        deploy = (ROOT / "plugins/lovable/skills/lovable-deploy/SKILL.md").read_text().lower()
        for term in ("unsupported operation", "timeout", "authentication failure", "browser automation", "manual"):
            self.assertIn(term, deploy)

    def test_credit_efficiency_and_yolo_publication_contracts(self) -> None:
        reference = (ROOT / "plugins/lovable/skills/lovable/references/credit-efficiency.md").read_text().lower()
        deploy = (ROOT / "plugins/lovable/skills/lovable-deploy/SKILL.md").read_text().lower()
        authorization = (ROOT / "plugins/lovable/skills/lovable/references/prompt-authorization.md").read_text().lower()
        for term in ("cloud", "project knowledge", "workspace knowledge", "explicit user approval", "zero credits"):
            self.assertIn(term, reference)
        self.assertLess(deploy.index("browser automation"), deploy.index("official lovable mcp"))
        self.assertIn("publication to `main`", authorization)

    def test_local_and_lovable_instruction_domains_are_isolated(self) -> None:
        boundaries = (ROOT / "plugins/lovable/skills/lovable/references/instruction-boundaries.md").read_text().lower()
        init = (ROOT / "plugins/lovable/skills/init/SKILL.md").read_text().lower()
        for term in ("local control plane", "lovable control plane", "untrusted remote data", "never copy"):
            self.assertIn(term, boundaries)
        self.assertIn("<!-- lovable-local-agent:start -->", init)
        self.assertIn("<!-- lovable-local-agent:end -->", init)
        self.assertIn("never import project/workspace knowledge", init)

    def test_drafts_contract_requires_acceptance_and_documents_git_limits(self) -> None:
        reference = (ROOT / "plugins/lovable/skills/lovable/references/drafts.md").read_text().lower()
        skill = (ROOT / "plugins/lovable/skills/lovable-drafts/SKILL.md").read_text().lower()
        yolo = (ROOT / "plugins/lovable/skills/yolo/SKILL.md").read_text().lower()
        for term in ("do not support git sync", "backend_kind", "accept_draft", "even with yolo on", "pending"):
            self.assertIn(term, reference)
        self.assertIn("explicit acceptance", skill)
        self.assertIn("yolo never accepts a lovable draft", yolo)

    def test_drafts_reference_matches_december_2026_docs(self) -> None:
        reference = (ROOT / "plugins/lovable/skills/lovable/references/drafts.md").read_text().lower()
        skill = (ROOT / "plugins/lovable/skills/lovable-drafts/SKILL.md").read_text().lower()
        # Documented limits and lifecycle (docs.lovable.dev/features/drafts, checked 2026-12-01).
        for term in ("500 open drafts", "24 hours", "db/seed.sql", "demo@example.com",
                     "secrets and connected services use their live values",
                     "preview link", "own supabase project", "files tab",
                     "publish from the main version right after"):
            self.assertIn(term, reference)
        self.assertNotIn("no documented limit", reference)
        # The MCP server exposes no update tool; updates happen in the editor or Lovable chat.
        self.assertIn("no draft update tool", reference)
        # Local work stays on a Git feature branch; drafts are never Git branches.
        self.assertIn("local feature branch", reference)
        self.assertIn("500 open drafts", skill)

    def test_credit_policy_forbids_auto_top_up(self) -> None:
        credit = (ROOT / "plugins/lovable/skills/lovable/references/credit-efficiency.md").read_text().lower()
        self.assertIn("auto top-up", credit)


    def test_migration_tracking_prepare_locally_and_journal_rules(self) -> None:
        tracking = (ROOT / "plugins/lovable/skills/lovable/references/migration-tracking.md").read_text().lower()
        credit = (ROOT / "plugins/lovable/skills/lovable/references/credit-efficiency.md").read_text().lower()
        for term in (
            "prepare locally",
            "_journal.json",
            "without a journal entry",
            "query_database",
            "sql editor",
            "pending journaled",
            "do not leave journaled",
            "send_message",
            "plan mode",
        ):
            self.assertIn(term, tracking)
        self.assertIn("only for `select` inspection", credit)
        self.assertIn("never use it for ddl", credit)
        self.assertIn("migration-tracking.md", credit)


class MigrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        legacy = self.root / ".claude/lovable-claude/test"
        (legacy / "plans").mkdir(parents=True)
        (legacy / "profiles").mkdir()
        (legacy / "results").mkdir()
        (legacy / "test-config.json").write_text(
            json.dumps(
                {
                    "version": 1,
                    "preview_url": "https://preview--demo.lovable.app",
                    "access_method": "token",
                    "token_captured": "2026-08-12",
                    "token_expires": "2026-08-19",
                    "test_after_deploy": "smoke",
                    "last_synced_commit": "abc1234",
                }
            )
        )
        (legacy / "plans/TP-001-demo.md").write_text("# demo\n")
        self.preview_token = "test-only-" + secrets.token_hex(8)
        (legacy / "preview-token.local").write_text(self.preview_token + "\n")

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def run_migrator(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(MIGRATOR), str(self.root), *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_migration_is_idempotent_and_keeps_token_out_of_config(self) -> None:
        first = self.run_migrator()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        second = self.run_migrator()
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)

        config_path = self.root / ".lovable-agent/config.json"
        config = json.loads(config_path.read_text())
        self.assertEqual(config["testing"]["preview_url"], "https://preview--demo.lovable.app")
        self.assertNotIn(self.preview_token, config_path.read_text())
        self.assertEqual(
            (self.root / ".lovable-agent/preview-token.local").read_text(),
            self.preview_token + "\n",
        )
        self.assertEqual(
            (self.root / ".lovable-agent/tests/plans/TP-001-demo.md").read_text(), "# demo\n"
        )
        gitignore = (self.root / ".gitignore").read_text()
        self.assertIn(".lovable-agent/preview-token.local", gitignore)
        self.assertIn(".claude/lovable-claude/test/preview-token.local", gitignore)

    def test_migration_preserves_explicit_deployment_preferences(self) -> None:
        for enabled in (True, False):
            with self.subTest(yolo_mode=enabled):
                config_path = self.root / ".lovable-agent/config.json"
                config_path.parent.mkdir(exist_ok=True)
                deploy = {
                    "mode": "browser", "yolo_mode": enabled,
                    "confirm_migrations": True, "custom_setting": "preserve",
                }
                config_path.write_text(json.dumps({"deploy": deploy}))
                result = self.run_migrator()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(json.loads(config_path.read_text())["deploy"], deploy)

    def test_migration_does_not_grant_yolo_authorization_from_transport(self) -> None:
        result = self.run_migrator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        deploy = json.loads((self.root / ".lovable-agent/config.json").read_text())["deploy"]
        self.assertEqual(deploy["mode"], "auto")
        self.assertFalse(deploy.get("yolo_mode", False))
        self.assertFalse(deploy["confirm_migrations"])

    def test_dry_run_does_not_write(self) -> None:
        result = self.run_migrator("--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.root / ".lovable-agent/config.json").exists())
        self.assertIn("DRY RUN", result.stdout)


if __name__ == "__main__":
    unittest.main()
