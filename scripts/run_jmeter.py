"""Run the bundled, loopback-only JMeter plan with capped load parameters."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

if __package__:
    from .safety import ROOT, load_safety, validate_load
else:
    from safety import ROOT, load_safety, validate_load


def find_jmeter():
    configured = os.environ.get("JMETER_BIN")
    if configured:
        candidate = Path(configured).expanduser()
        if candidate.is_file():
            return candidate
        raise FileNotFoundError(f"JMETER_BIN does not point to a file: {candidate}")

    home = os.environ.get("JMETER_HOME")
    if home:
        bin_dir = Path(home).expanduser() / "bin"
        for name in ("jmeter.bat", "jmeter", "jmeter.sh"):
            candidate = bin_dir / name
            if candidate.is_file():
                return candidate

    for name in ("jmeter", "jmeter.bat", "jmeter.sh"):
        resolved = shutil.which(name)
        if resolved:
            return Path(resolved)
    return None


def build_command(executable, threads, duration_seconds, results_file):
    return [
        str(executable),
        "-n",
        "-t",
        str(ROOT / "jmeter" / "loopback-smoke.jmx"),
        f"-Jthreads={threads}",
        f"-Jduration_seconds={duration_seconds}",
        "-l",
        str(results_file),
    ]


def main(argv=None):
    safety = load_safety()
    limits = safety["load"]
    parser = argparse.ArgumentParser(description="Run the safe local JMeter smoke plan (127.0.0.1 only).")
    parser.add_argument("--threads", type=int, default=limits["default_threads"])
    parser.add_argument("--duration-seconds", type=int, default=limits["default_duration_seconds"])
    args = parser.parse_args(argv)

    try:
        validate_load(args.threads, args.duration_seconds, safety)
    except ValueError as error:
        parser.error(str(error))

    executable = find_jmeter()
    if executable is None:
        print("JMeter was not found. Set JMETER_BIN or JMETER_HOME, or add jmeter to PATH.", file=sys.stderr)
        return 2

    fixture = safety["fixture"]
    results_file = ROOT / "results" / "smoke.jtl"
    results_file.parent.mkdir(exist_ok=True)
    command = build_command(executable, args.threads, args.duration_seconds, results_file)
    print(
        f"Running local plan against http://{fixture['host']}:{fixture['port']}{fixture['path']} "
        f"with {args.threads} thread(s) for {args.duration_seconds}s."
    )
    if os.name == "nt" and executable.suffix.lower() in (".bat", ".cmd"):
        command = [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/s", "/c", subprocess.list2cmdline(command)]
    return subprocess.run(command, cwd=ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())