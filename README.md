# refusal-layer-classifier

A tiny utility that decides **which layer** (file, system, or platform) caused a refusal before any retry is attempted.  
It consumes a JSON evidence blob, classifies the refusal, and produces a four‑field report that tells an automation agent whether it should stop editing files immediately.

---

## Where the idea comes from

During a 2026‑11‑30 operations lesson a step was refused. The home files were still editable, yet the execution stayed blocked. The pattern indicated a **platform layer** problem, not a file issue.  
Later that week a local egress proxy answered a browser `CONNECT` with `403 policy_denied` while `curl` succeeded, proving the refusal was scoped to the calling process, not the files.  

The rule that stuck: **decide the layer first**. If it is a platform layer, stop editing files at once, report the layer, the evidence, whether it can be bypassed, and what remains. Never re‑package a platform refusal as a generic task failure and rerun it unchanged.

**Differentiator** – generic layered root‑cause tools classify incidents; this shell encodes the *agent stop‑rule* (platform = stop editing files) and the four‑field report shape.

---

## Design notes

* **Layers** – `file`, `system`, `platform`, `unknown`.
* **Heuristics**  
  * `file_editable == True` **and** `execution_blocked == True` → **platform**.  
  * Error signals containing `policy_denied` or `403` → **platform**.  
  * Unreadable / unwritable config paths (or `file_editable == False`) → **file**.  
  * Resource or timeout errors → **system**.  
  * Anything else → **unknown** (never guessed).  
* Pure functions live above the `# --- I/O ---` marker; all I/O (argparse, file reading, printing) is below it.  
* No real data – placeholders like `example.com` are used.

---

## Usage

```bash
python3 src/refusal_layer.py --evidence /tmp/evidence.json
```

The script prints the detected layer, the chosen action, and a formatted report.

---

## Tests

Run the test suite with:

```bash
python3 -m unittest discover
```

The tests cover all classification rules, action decisions, report formatting, and summarisation.

---

## License

MIT – see the `LICENSE` file.
