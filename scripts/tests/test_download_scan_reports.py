"""Unit tests for scripts/web/download_scan_reports.py."""

import subprocess
from pathlib import Path

from web import download_scan_reports

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_get_latest_scan_run_queries_scan_apps_workflow(monkeypatch):
    calls = []

    def fake_run(cmd):
        calls.append(cmd)
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout='{"id": 42, "created_at": "2026-01-01T06:00:00Z"}\n',
            stderr="",
        )

    monkeypatch.setattr(download_scan_reports, "run", fake_run)

    result = download_scan_reports.get_latest_scan_run("k0rdent/catalog")

    assert result == {"id": 42, "created_at": "2026-01-01T06:00:00Z"}
    assert len(calls) == 1
    assert (
        "repos/k0rdent/catalog/actions/workflows/scan-apps.yml/runs?status=success&per_page=1"
        in calls[0]
    )
    assert (REPO_ROOT / ".github" / "workflows" / "scan-apps.yml").is_file()


def test_get_latest_scan_run_returns_none_on_error_or_empty(monkeypatch):
    monkeypatch.setattr(
        download_scan_reports,
        "run",
        lambda cmd: subprocess.CompletedProcess(
            args=cmd, returncode=1, stdout="", stderr="not found"
        ),
    )
    assert download_scan_reports.get_latest_scan_run("k0rdent/catalog") is None

    monkeypatch.setattr(
        download_scan_reports,
        "run",
        lambda cmd: subprocess.CompletedProcess(
            args=cmd, returncode=0, stdout="", stderr=""
        ),
    )
    assert download_scan_reports.get_latest_scan_run("k0rdent/catalog") is None


def test_list_scan_artifacts_uses_paginate(monkeypatch):
    calls = []

    def fake_run(cmd):
        calls.append(cmd)
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout=(
                '{"name": "scan-report-app1", "id": 1}\n'
                '{"name": "scan-report-app2", "id": 2}\n'
            ),
            stderr="",
        )

    monkeypatch.setattr(download_scan_reports, "run", fake_run)

    artifacts = download_scan_reports.list_scan_artifacts("k0rdent/catalog", "42")

    assert artifacts == [
        {"name": "scan-report-app1", "id": 1},
        {"name": "scan-report-app2", "id": 2},
    ]
    assert len(calls) == 1
    assert "--paginate" in calls[0]
    assert "repos/k0rdent/catalog/actions/runs/42/artifacts?per_page=100" in calls[0]


def test_list_scan_artifacts_returns_empty_on_error_or_empty(monkeypatch):
    monkeypatch.setattr(
        download_scan_reports,
        "run",
        lambda cmd: subprocess.CompletedProcess(
            args=cmd, returncode=1, stdout="", stderr="err"
        ),
    )
    assert download_scan_reports.list_scan_artifacts("k0rdent/catalog", "42") == []

    monkeypatch.setattr(
        download_scan_reports,
        "run",
        lambda cmd: subprocess.CompletedProcess(
            args=cmd, returncode=0, stdout="", stderr=""
        ),
    )
    assert download_scan_reports.list_scan_artifacts("k0rdent/catalog", "42") == []
