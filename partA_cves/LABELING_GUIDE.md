# Part A labelling guide

`fetch_advisories.py` pre-fills `bug_class` from the CWE and writes
`data/cves_autolabeled.csv`. Copy it to `data/cves_labeled.csv` and check every
row by hand (read the advisory link). Set `reviewed=y` when done.

Answer the same four questions for every advisory:

| Column | Question | Allowed values |
|---|---|---|
| `bug_class` | What kind of bug is it? | `deserialization`, `ssrf`, `dos`, `memory_safety`, `code_injection`, `path_traversal`, `auth`, `side_channel`, `other` |
| `location` | Where does the buggy code run? | `python_cpu`, `native_cpu` (C++/Rust), `gpu_kernel`, `gpu_memory` (bad index into a GPU tensor), `network_dep` (a dependency, e.g. ZeroMQ, HTTP lib) |
| `attacker_controls` | What does the attacker actually supply? | `url`, `serialized_object`, `index_or_size`, `pointer`, `prompt_or_input`, `config`, `other` |
| `needs_absolute_address` | To exploit it, must the attacker know a real memory address? | `yes`, `no` |

Then `aslr_relevant` = `yes` only if `needs_absolute_address` = `yes`.

Rule of thumb:
- SSRF, deserialization (pickle), code injection, path traversal, auth, DoS → `no`.
  These are logic bugs; the attacker never touches an address.
- An out-of-bounds **index** into a tensor → usually `no`: the target is
  "N elements after the tensor start", a relative offset, which ASLR does not hide.
- Only a bug where the attacker must forge a **pointer** (e.g. overwrite a
  function pointer / return address) → `yes`.
