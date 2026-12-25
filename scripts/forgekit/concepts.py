"""Pick skills by what they are about, for no tokens.

klpeng/uce-gemma, a universal concept encoder, runs on this machine and places a text among 62,311 named concepts. Thousands of installed skills
are encoded once from their name and description; a search then encodes only the question. The model and its runtime are fetched on the user's word
into the data folder of the plugin: ready-made files, each checked by its hash. Without them the search by words still works.
"""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from .core import ForgeError, short_hash, write_json

MODEL = "https://huggingface.co/klpeng/uce-gemma/resolve/250b1e7efac4fc1ff47532fa998bb753738daa73/"
TEXT = "https://huggingface.co/onnx-community/embeddinggemma-2-ONNX/resolve/daa72c51243991dfcaf9f9137d2c573d8f7790c0/"
# On a CPU the graph in float32 is faster than the smaller ones and nearest to the published model (measured by github.com/Heman10x-NGU/uce-fast).
FILES = ((MODEL + "encoder.safetensors", 191668820, "507cae4b1a87e2977cfe16a42b7dfdf7382a9e9a87dd41218ff01746d6b41199"),
         (MODEL + "labels.csv", 30605764, "31dcdc4d261a8f541be4f38b041471cc973e4e5823c2f90fad8eb8e7ceb5f84e"),
         (TEXT + "tokenizer.json", 32170510, "4d777ef5bdc1aa36227abdfb77c3e49e7b9c892d16e1b6bda41c393504828be4"),
         (TEXT + "onnx/model.onnx", 421421, "bc47de15f81208a5c99e5ab10f746d5e33b51ea228b7dc0bef9c133a94f1c1c3"),
         (TEXT + "onnx/model.onnx_data", 1084170240, "9fd452bfc6916e5a92f080f8dada35598ca4512b21c65897d4c5974d5f9630a2"))
HERE = Path(__file__).resolve().parent
RUNTIME = 120 * 10 ** 6  # bytes that the three packages take
SENTENCE, CONCEPT = "Novak Djokovic won Wimbledon on Sunday.", "Wimbledon Championships"  # the published example: a wrong setup would not find it
FAR = 0.76  # the best score of a list that tells of no skill on the matter: 0.68 to 0.75 for nine topics without one, 0.79 to 0.91 for eight with many
AT_ONCE = 300  # texts that a search encodes by itself; more take minutes, so the user is asked to start that


def home():
    """The folder of the model in the data folder of the plugin, which outlives an update.

    No environment variable names another: a program is started from here, and the settings of a repository can set variables.
    """
    m = re.search(r"/plugins/cache/([^/]+)/([^/]+)/", HERE.as_posix())
    return Path.home() / ".claude/plugins/data" / (f"{m[2]}-{m[1]}" if m else "expert-forger") / "uce-250b1e7e"


def cache():
    return home() / "cache"


def room(questions):
    """How many skills to list for each question if nobody says it: the whole list is read by a model."""
    return min(25, max(3, 40 // questions))


def ready():
    return (home() / "ready.json").exists()


def python_of(env):
    return env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def told(command, what):
    r = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    if r.returncode:
        raise ForgeError(f"UNAVAILABLE: {what} failed: {(r.stderr or r.stdout).strip()[-600:]}")


def make_runtime(env):
    """An environment of its own with three packages. Only ready-made files whose hash is listed are taken, and nothing is compiled."""
    wanted, uv = HERE / "uce-requirements.txt", shutil.which("uv")
    shutil.rmtree(env, ignore_errors=True)
    if uv:
        told([uv, "venv", "-q", "--python=3.13", env], "making a Python environment")
        told([uv, "pip", "install", "-q", f"--python={python_of(env)}", "--no-deps", "--require-hashes", "--only-binary=:all:", "-r", wanted], "installing the runtime")
    elif (3, 12) <= sys.version_info[:2] <= (3, 14):
        told([sys.executable, "-m", "venv", env], "making a Python environment")
        told([python_of(env), "-m", "pip", "install", "-q", "--no-deps", "--require-hashes", "--only-binary=:all:", "-r", wanted], "installing the runtime")
    else:
        raise ForgeError("UNAVAILABLE: the concept search needs uv, or a Python from 3.12 to 3.14 to run this command")


def fetch(url, size, digest, folder):
    """Download one file and check its hash. A stopped download goes on where it was."""
    target = folder / url.rsplit("/", 1)[1]
    if target.exists():
        return
    part = target.with_name(target.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    if have < size:
        asked = urllib.request.Request(url, headers={"User-Agent": "expert-forge/1", **({"Range": f"bytes={have}-"} if have else {})})
        try:
            with urllib.request.urlopen(asked, timeout=60) as r, open(part, "ab" if r.status == 206 else "wb") as out:
                shutil.copyfileobj(r, out, 1 << 20)
        except OSError as e:
            raise ForgeError(f"UNAVAILABLE: {target.name}: {e}; run the command again, it goes on where it stopped") from e
    known = hashlib.sha256()
    with open(part, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            known.update(block)
    if known.hexdigest() != digest:
        part.unlink()
        raise ForgeError(f"{target.name} is not the file that was expected: its hash differs. It was deleted, and nothing was set up")
    part.rename(target)


def setup(yes):
    """Fetch the model and its runtime. Returns (text, done)."""
    place = home()
    if ready():
        return f"the concept search is set up in {place}", True
    todo = [f for f in FILES if not (place / f[0].rsplit("/", 1)[1]).exists()]
    size = sum(n for _, n, _ in todo) + RUNTIME
    if not yes:
        return (f"The concept search needs {size / 10 ** 9:.1f} GB, once: the model klpeng/uce-gemma with its text model (Apache-2.0, from huggingface.co) and numpy, onnxruntime and tokenizers (from pypi.org). "
                f"They go to {place}. Nothing is compiled, each of these files is checked by its hash, and no skill leaves this machine. Where uv finds no Python 3.13, it fetches one too. Nothing was downloaded yet: ask the user, then run expert-forge setup-concepts --yes"), False
    place.mkdir(parents=True, exist_ok=True)
    room = shutil.disk_usage(place).free
    if room < 2 * size:
        raise ForgeError(f"UNAVAILABLE: only {room / 10 ** 9:.1f} GB are free at {place}")
    make_runtime(place / "env")
    for url, n, digest in todo:
        print(f"{url.rsplit('/', 1)[1]}, {n / 10 ** 6:.0f} MB", file=sys.stderr, flush=True)
        fetch(url, n, digest, place)
    with open(place / "labels.csv", encoding="utf-8", newline="") as f:
        write_json(place / "labels.json", [[row["label"], row["category"]] for row in sorted(csv.DictReader(f), key=lambda row: int(row["concept_id"]))])
    if CONCEPT not in work({}, [SENTENCE], 1)[0]["query"]:
        raise ForgeError("UNAVAILABLE: the model does not give the published result on this machine, so it is not used")
    write_json(place / "ready.json", {"files": {url.rsplit("/", 1)[1]: digest for url, _, digest in FILES}})
    return f"the concept search is set up in {place}; next: expert-forge index-skills, which encodes the installed skills once", True


def work(texts, queries=(), top=25):
    """Encode what is new and return one answer for each query. The worker runs in its own environment, and its progress goes to standard error."""
    job = {"home": str(home()), "cache": str(cache()), "texts": texts, "queries": list(queries), "top": top}
    r = subprocess.run([str(python_of(home() / "env")), "-I", "-B", str(HERE / "uce_worker.py")], input=json.dumps(job), stdout=subprocess.PIPE, text=True, encoding="utf-8")
    if r.returncode:
        raise ForgeError(f"the concept search stopped with code {r.returncode}; its last words stand above")
    return json.loads(r.stdout)


def encoded():
    """The keys of all texts that are encoded. The worker lists them beside its arrays, which this Python cannot read."""
    keys = cache() / "keys.txt"
    return set(keys.read_text(encoding="utf-8").split()) if keys.exists() else set()


def gist(name, meta, body):
    """What is encoded of a skill: its name and description, and where that says little, its headings and first words."""
    about = " ".join((meta.get("description") or "").split())
    if len(about) > 40:
        return f"{name}: {about[:600]}"
    heads = "; ".join(re.findall(r"(?m)^#{1,3} +(.+)$", re.sub(r"(?ms)^```.*?^```", "", body))[:14])
    return f"{name}: {about} {heads[:300]} {' '.join(body.split())[:300]}"


def key(text):
    return short_hash(text, 20)
