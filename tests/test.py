import json
import os
import subprocess
import sys

import httpx
import pytest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(TESTS_DIR)
sys.path.insert(0, PROJECT_DIR)

from server.main import start
from tool.main import RULES, analyze_endpoint, scan

BASE_URL = None
_server = None
_scan_cache = None


@pytest.fixture(scope="session", autouse=True)
def run_server():
    global BASE_URL, _server
    port = 3456
    BASE_URL = f"http://127.0.0.1:{port}"
    _server = start(port)
    yield
    _server.should_exit = True


@pytest.fixture(scope="session")
def full_scan(run_server):
    return scan(BASE_URL)


# ── Group 1: Server health ────────────────────────────────────────────────────

class TestServerHealth:
    def test_health_returns_200(self, run_server):
        r = httpx.get(f"{BASE_URL}/health")
        assert r.status_code == 200

    def test_health_returns_ok_status(self, run_server):
        r = httpx.get(f"{BASE_URL}/health")
        assert r.json()["status"] == "ok"

    def test_targets_endpoint_returns_200(self, run_server):
        r = httpx.get(f"{BASE_URL}/targets")
        assert r.status_code == 200

    def test_targets_endpoint_has_endpoints_key(self, run_server):
        r = httpx.get(f"{BASE_URL}/targets")
        data = r.json()
        assert "endpoints" in data
        assert isinstance(data["endpoints"], list)
        assert len(data["endpoints"]) >= 5

    def test_wordpress_site_endpoint_returns_200(self, run_server):
        r = httpx.get(f"{BASE_URL}/site/wordpress")
        assert r.status_code == 200

    def test_clean_site_endpoint_returns_200(self, run_server):
        r = httpx.get(f"{BASE_URL}/site/clean")
        assert r.status_code == 200


# ── Group 2: True positives ───────────────────────────────────────────────────

class TestTruePositives:
    def test_wordpress_detected_in_full_scan(self, full_scan):
        techs = {f["technology"] for f in full_scan["findings"]}
        assert "WordPress" in techs

    def test_react_detected_in_full_scan(self, full_scan):
        techs = {f["technology"] for f in full_scan["findings"]}
        assert "React" in techs

    def test_django_detected_in_full_scan(self, full_scan):
        techs = {f["technology"] for f in full_scan["findings"]}
        assert "Django" in techs

    def test_rails_detected_in_full_scan(self, full_scan):
        techs = {f["technology"] for f in full_scan["findings"]}
        assert "Ruby on Rails" in techs

    def test_nextjs_detected_in_full_scan(self, full_scan):
        techs = {f["technology"] for f in full_scan["findings"]}
        assert "Next.js" in techs

    def test_wordpress_evidence_contains_php(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/wordpress", client)
        assert any("PHP" in f["evidence"] for f in result), "WordPress finding should mention PHP header"

    def test_wordpress_evidence_contains_wp_content(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/wordpress", client)
        assert any("wp-content" in f["evidence"] for f in result)

    def test_django_evidence_contains_csrf(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/django", client)
        assert any("csrf" in f["evidence"].lower() for f in result)

    def test_rails_evidence_contains_x_runtime(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/rails", client)
        assert any("X-Runtime" in f["evidence"] for f in result)

    def test_nextjs_evidence_contains_next_data(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/nextjs", client)
        assert any("__NEXT_DATA__" in f["evidence"] for f in result)

    def test_wordpress_severity_is_medium(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/wordpress", client)
        wp = [f for f in result if f["technology"] == "WordPress"]
        assert wp, "WordPress should be detected"
        assert wp[0]["severity"] == "MEDIUM"

    def test_nextjs_severity_is_low(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/nextjs", client)
        nj = [f for f in result if f["technology"] == "Next.js"]
        assert nj, "Next.js should be detected"
        assert nj[0]["severity"] == "LOW"


# ── Group 3: False positives ──────────────────────────────────────────────────

class TestFalsePositives:
    def test_clean_endpoint_produces_no_findings(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint(BASE_URL, "/site/clean", client)
        assert result == [], f"Clean endpoint must produce zero findings, got: {result}"

    def test_clean_endpoint_absent_from_full_scan_findings(self, full_scan):
        clean = [f for f in full_scan["findings"] if f["endpoint"] == "/site/clean"]
        assert clean == [], f"Clean endpoint should not appear in findings: {clean}"

    def test_rules_require_minimum_two_matches(self):
        for rule in RULES:
            assert rule["min_matches"] >= 2, (
                f"Rule for {rule['technology']} requires min_matches >= 2 to avoid false positives"
            )


# ── Group 4: Output format ────────────────────────────────────────────────────

class TestOutputFormat:
    def test_scan_result_has_target_field(self, full_scan):
        assert "target" in full_scan

    def test_scan_result_target_matches_input(self, full_scan):
        assert full_scan["target"] == BASE_URL

    def test_scan_result_has_findings_list(self, full_scan):
        assert "findings" in full_scan
        assert isinstance(full_scan["findings"], list)

    def test_scan_result_has_summary_string(self, full_scan):
        assert "summary" in full_scan
        assert isinstance(full_scan["summary"], str)
        assert len(full_scan["summary"]) > 0

    def test_each_finding_has_all_required_fields(self, full_scan):
        required = {"endpoint", "vulnerability_type", "evidence", "severity"}
        for finding in full_scan["findings"]:
            missing = required - set(finding.keys())
            assert not missing, f"Finding missing fields {missing}: {finding}"

    def test_subprocess_output_is_valid_json(self, run_server):
        tool_path = os.path.join(PROJECT_DIR, "tool", "main.py")
        proc = subprocess.run(
            ["py", tool_path, "--target", BASE_URL],
            capture_output=True, text=True, stdin=subprocess.DEVNULL,
        )
        assert proc.returncode == 0, f"Tool failed (exit {proc.returncode}):\n{proc.stderr}"
        parsed = json.loads(proc.stdout)
        assert isinstance(parsed, dict)

    def test_subprocess_findings_have_required_fields(self, run_server):
        tool_path = os.path.join(PROJECT_DIR, "tool", "main.py")
        proc = subprocess.run(
            ["py", tool_path, "--target", BASE_URL],
            capture_output=True, text=True, stdin=subprocess.DEVNULL,
        )
        parsed = json.loads(proc.stdout)
        required = {"endpoint", "vulnerability_type", "evidence", "severity"}
        for finding in parsed.get("findings", []):
            missing = required - set(finding.keys())
            assert not missing, f"Subprocess finding missing fields {missing}"

    def test_severity_values_are_valid(self, full_scan):
        valid = {"HIGH", "MEDIUM", "LOW", "INFO"}
        for f in full_scan["findings"]:
            assert f["severity"] in valid, f"Unexpected severity '{f['severity']}'"

    def test_vulnerability_type_values_are_strings(self, full_scan):
        for f in full_scan["findings"]:
            assert isinstance(f["vulnerability_type"], str)
            assert len(f["vulnerability_type"]) > 0


# ── Group 5: Edge cases ───────────────────────────────────────────────────────

class TestEdgeCases:
    def test_unreachable_server_returns_empty_findings(self):
        result = scan("http://127.0.0.1:19991")
        assert result["findings"] == []

    def test_unreachable_server_returns_target_field(self):
        result = scan("http://127.0.0.1:19991")
        assert result["target"] == "http://127.0.0.1:19991"

    def test_unreachable_server_returns_summary(self):
        result = scan("http://127.0.0.1:19991")
        assert isinstance(result["summary"], str) and len(result["summary"]) > 0

    def test_unreachable_server_does_not_raise(self):
        try:
            scan("http://127.0.0.1:19991")
        except Exception as exc:
            pytest.fail(f"scan() raised {exc} on unreachable server")

    def test_full_scan_detects_at_least_five_technologies(self, full_scan):
        techs = {f["technology"] for f in full_scan["findings"]}
        assert len(techs) >= 5, f"Expected ≥5 detected technologies, got: {techs}"

    def test_analyze_endpoint_returns_list_on_network_error(self, run_server):
        with httpx.Client() as client:
            result = analyze_endpoint("http://127.0.0.1:19991", "/site/wordpress", client)
        assert isinstance(result, list)
        assert result == []
