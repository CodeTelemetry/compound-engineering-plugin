"""Run the shipped session discovery the way ce-retro does, with one recorded session, and show what it finds."""
import json, os, pathlib, subprocess, sys, tempfile, datetime

repo = pathlib.Path(sys.argv[1]).resolve()
base = pathlib.Path(tempfile.mkdtemp(prefix="session-paths-")).resolve()
home, work, out = base / "home", base / "work" / "demo", base / "out"
for d in (home, work, out):
    d.mkdir(parents=True)
subprocess.run(["git", "init", "-q", str(work)], check=True)
project = home / ".claude" / "projects" / "C--demo"
project.mkdir(parents=True)
now = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
sid = "11111111-2222-3333-4444-555555555555"
row = {"type": "user", "sessionId": sid, "cwd": str(work), "gitBranch": "main", "timestamp": now,
       "message": {"role": "user", "content": "hello"}}
(project / f"{sid}.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
env.pop("CLAUDE_CONFIG_DIR", None)

print("platform:", sys.platform, sys.version.split()[0])
history = repo / "skills" / "ce-retro" / "scripts" / "session-history"
sys.path.insert(0, str(repo / "skills" / "ce-retro" / "scripts"))
bash = "bash"
if sys.platform == "win32":
    import importlib.util
    spec = importlib.util.spec_from_file_location("retro_state", repo / "skills/ce-retro/scripts/retro-state.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    bash = mod.windows_bash()
print("bash:", bash)
found = subprocess.run([bash, str(history / "discover-sessions.sh"), "demo", "7", "--platform", "claude"],
                       capture_output=True, text=True, env=env, cwd=work)
for line in found.stdout.splitlines():
    print("discovered:", line, "| native Python can open it:", os.path.isfile(line))
print("discovery stderr:", found.stderr.strip()[:300])
state = subprocess.run([sys.executable, str(repo / "skills/ce-retro/scripts/retro-state.py"), "sessions", "--days", "7", "--out", str(out)],
                       capture_output=True, text=True, env=env, cwd=work)
print("retro-state exit:", state.returncode, state.stderr.strip()[:400])
result = json.loads(state.stdout.strip().splitlines()[-1])
print(json.dumps({k: result.get(k) for k in ("by_harness", "files_searched", "files_processed", "parse_errors", "filtered_by_cwd", "warnings")}, indent=1))
sessions = sum(c["sessions"] for c in result["by_harness"].values())
print("RESULT:", "PASS, the recorded session was found" if sessions == 1 else "FAIL, the recorded session was not found")
sys.exit(0 if sessions == 1 else 1)
