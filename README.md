# Local JMeter Performance Testing Starter

A small Apache JMeter starter that targets only its bundled HTTP fixture on `127.0.0.1:8000`. It makes no external requests, needs no credentials, and intentionally has conservative limits: **1 thread and 5 seconds by default**, with a hard cap of **2 threads and 5 seconds**.

## Description and workflow

**Description:** A loopback-only Apache JMeter smoke-test starter with a bundled HTTP fixture, no
credentials, and tightly bounded load settings.

**Workflow:**
1. Start the bundled fixture on `127.0.0.1:8000`.
2. Run the JMeter plan in non-GUI mode against the fixed loopback endpoint.
3. The runner validates configured load limits and writes the smoke results to the ignored
   results directory.

**Run and validate:** Run offline checks with `python -m unittest discover -s tests -v`. For a live run, start
   `python scripts/start_fixture.py`, set `JMETER_HOME`, then run `python scripts/run_jmeter.py`.

## Requirements

- Python 3.9+ (standard library only)
- Apache JMeter 5.6.x and Java 11+ only for a live JMeter run

No Python packages need to be installed. `requirements.txt` documents the empty third-party dependency set.

## Run the local fixture

In one terminal, from the repository root:

```powershell
python scripts/start_fixture.py
```

The fixture binds exclusively to `127.0.0.1` and serves `GET /health` on port `8000`. Stop it with Ctrl+C.

## Run the JMeter plan

In another terminal, set `JMETER_HOME` to the installation directory and run:

```powershell
$env:JMETER_HOME = "$env:LOCALAPPDATA\Programs\ApacheJMeter\apache-jmeter-5.6.3"
python scripts/run_jmeter.py
```

The runner invokes the importable `jmeter/loopback-smoke.jmx` in non-GUI mode and writes results to the ignored `results/smoke.jtl`. JMeter may also be selected with `JMETER_BIN` (path to its executable/script) or `JMETER_HOME` (JMeter installation directory).

Optional parameters are bounded and validated by `config/safety.json`:

```powershell
python scripts/run_jmeter.py --threads 2 --duration-seconds 5
```

The runner rejects thread counts outside 1–2 and durations outside 1–5 seconds. The target host, port, and path are deliberately not command-line parameters; the plan and fixture are loopback-only.

## Offline validation

These checks do not require JMeter or network access:

```powershell
python -m pip check
python -m unittest discover -s tests -v
```

The tests parse the JMX and verify its thread group, local-only sampler target, property defaults, and load caps. A successful offline test run does **not** imply that JMeter was installed or that a live test was run.

## Validation status

Apache JMeter 5.6.3 was installed locally after verifying its published SHA-512
checksum. The live loopback smoke run completed **912 requests with 0 errors**;
the four offline structure and safety tests and `pip check` also pass. JMeter is
installed under `%LOCALAPPDATA%\Programs\ApacheJMeter\apache-jmeter-5.6.3` and
was not added to the global `PATH`.
