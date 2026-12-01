"""Compara LLMs para ensinar mandarim (zh-CN) a um falante de português.

Uso (na raiz do repo):
  _local\\.venv\\Scripts\\python.exe _local\\tests\\compare_models.py --list-nvidia
  _local\\.venv\\Scripts\\python.exe _local\\tests\\compare_models.py --ollama qwen3:4b-instruct-2507-q4_K_M
  _local\\.venv\\Scripts\\python.exe _local\\tests\\compare_models.py --nvidia meta/llama-3.3-70b-instruct ...

A chave NVIDIA é lida de NVIDIA_API_KEY no arquivo .env (ignorado pelo git). Nunca é impressa.
Testes: (1) tons do pinyin contra gabarito do pypinyin, (2) JSON de exercícios válido,
(3) correção de frases com resposta conhecida, (4) latência e tokens.
"""

import argparse
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pypinyin import Style, lazy_pinyin

ROOT = Path(__file__).resolve().parents[2]
NVIDIA_URL = "https://integrate.api.nvidia.com/v1"
OLLAMA_URL = "http://localhost:11434/v1"

WORDS = ["你好", "谢谢", "吃饭", "学校", "朋友", "对不起", "没关系", "再见", "老师", "苹果", "漂亮", "图书馆"]

SENTENCES = [  # (frase, correta?)
    ("我昨天去了学校。", True),
    ("我去学校昨天。", False),
    ("他是很高。", False),
    ("我喜欢喝茶。", True),
]

# Variantes com tom neutro que dicionários/livros também aceitam (pypinyin só dá o tom base).
NEUTRAL_OK = {
    "谢谢": {"xie4xie"},
    "朋友": {"peng2you"},
    "对不起": {"dui4buqi3"},
    "没关系": {"mei2guan1xi"},
    "漂亮": {"piao4liang"},
    "图书馆": set(),
}

TONE_MARKS ={"̄": "1", "́": "2", "̌": "3", "̀": "4"}


def load_key():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("NVIDIA_API_KEY="):
                return line.split("=", 1)[1].strip()
    return ""


def call(base, key, model, prompt, max_tokens=1500):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }).encode()
    req = urllib.request.Request(
        base + "/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return None, time.time() - t0, 0, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return None, time.time() - t0, 0, type(e).__name__
    text = data["choices"][0]["message"].get("content") or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    toks = (data.get("usage") or {}).get("total_tokens", 0)
    return text, time.time() - t0, toks, ""


def extract_json(text):
    m = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.S)
    if m:
        text = m.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=-1)
    if start < 0:
        raise ValueError("sem JSON")
    return json.loads(text[start:])


def to_tone3(pinyin):
    """'nǐ hǎo' -> 'ni3hao3' (ü -> v) para comparar com pypinyin TONE3."""
    s = unicodedata.normalize("NFD", re.sub(r"[\s'·-]+", "", pinyin.strip().lower()))
    chars, marks = [], []  # marks: (índice da vogal, tom)
    for ch in s:
        if ch in TONE_MARKS:
            marks.append((len(chars) - 1, TONE_MARKS[ch]))
        elif ch == "̈":
            if chars:
                chars[-1] = "v"  # ü = u + trema
        else:
            chars.append(ch)
    vowels = "aeiouv"
    inserts = {}
    for idx, tone in marks:
        end = idx
        while end + 1 < len(chars) and chars[end + 1] in vowels:
            end += 1
        # coda n / ng só pertence à sílaba se não vier vogal depois
        if end + 1 < len(chars) and chars[end + 1] == "n":
            if end + 2 >= len(chars) or chars[end + 2] not in vowels:
                end += 1
                if end + 1 < len(chars) and chars[end + 1] == "g" and (
                    end + 2 >= len(chars) or chars[end + 2] not in vowels
                ):
                    end += 1
        elif end + 1 < len(chars) and chars[end + 1] == "r" and end + 2 >= len(chars):
            end += 1
        inserts[end] = tone
    return "".join(c + inserts.get(i, "") for i, c in enumerate(chars))


def test_tones(base, key, model):
    prompt = (
        "Para cada palavra chinesa abaixo, dê o pinyin com marcas de tom (ex.: nǐ hǎo) e a tradução "
        "em português. Responda SOMENTE com JSON: uma lista de objetos "
        '{"hanzi": "...", "pinyin": "...", "pt": "..."}.\nPalavras: ' + ", ".join(WORDS)
    )
    text, dt, toks, err = call(base, key, model, prompt)
    if text is None:
        return {"ok": 0, "total": len(WORDS), "dt": dt, "toks": 0, "note": err}
    broken = ""
    try:
        items = {i["hanzi"]: i["pinyin"] for i in extract_json(text)}
    except Exception as e:  # noqa: BLE001
        # Pontua os tons mesmo com JSON quebrado, mas registra a falha de formato.
        pairs = re.findall(r'"hanzi"\s*:\s*"([^"]+)"\s*,\s*"pinyin"\s*:\s*"([^"]+)"', text)
        if not pairs:
            return {"ok": 0, "total": len(WORDS), "dt": dt, "toks": toks, "note": f"JSON inválido ({e})"}
        items = dict(pairs)
        broken = f"JSON QUEBRADO ({type(e).__name__}); "
    ok, wrong = 0, []
    for w in WORDS:
        exp = "".join(lazy_pinyin(w, style=Style.TONE3, v_to_u=False))
        got = to_tone3(items.get(w, ""))
        if got == exp or got in NEUTRAL_OK.get(w, ()):
            ok += 1
        else:
            wrong.append(f"{w}: {items.get(w, '—')}")
    return {"ok": ok, "total": len(WORDS), "dt": dt, "toks": toks, "note": broken + "; ".join(wrong)}


def test_exercises(base, key, model):
    prompt = (
        "Crie 3 exercícios de múltipla escolha para um brasileiro nível A1 de mandarim sobre saudações. "
        "Responda SOMENTE com JSON: lista de objetos "
        '{"question": "...", "options": ["a","b","c","d"], "answer_index": 0, "explanation": "..."} '
        "(4 opções, answer_index de 0 a 3, explicação em português)."
    )
    text, dt, toks, err = call(base, key, model, prompt)
    if text is None:
        return {"ok": 0, "total": 3, "dt": dt, "toks": 0, "note": err}
    try:
        items = extract_json(text)
        good = sum(
            1 for i in items
            if isinstance(i.get("options"), list) and len(i["options"]) == 4
            and isinstance(i.get("answer_index"), int) and 0 <= i["answer_index"] <= 3
            and i.get("question") and i.get("explanation")
        )
        return {"ok": good, "total": 3, "dt": dt, "toks": toks, "note": "" if len(items) == 3 else f"{len(items)} itens"}
    except Exception as e:  # noqa: BLE001
        return {"ok": 0, "total": 3, "dt": dt, "toks": toks, "note": f"JSON inválido ({e})"}


def test_correction(base, key, model):
    listing = "\n".join(f"{i+1}. {s}" for i, (s, _) in enumerate(SENTENCES))
    prompt = (
        "Estas frases foram escritas por um aluno de mandarim. Para cada uma diga se a gramática está "
        'correta. Responda SOMENTE com JSON: lista de {"n": 1, "correct": true/false, "fix": "..."}.\n' + listing
    )
    text, dt, toks, err = call(base, key, model, prompt)
    if text is None:
        return {"ok": 0, "total": len(SENTENCES), "dt": dt, "toks": 0, "note": err}
    try:
        got = {i["n"]: bool(i["correct"]) for i in extract_json(text)}
    except Exception as e:  # noqa: BLE001
        return {"ok": 0, "total": len(SENTENCES), "dt": dt, "toks": toks, "note": f"JSON inválido ({e})"}
    ok = sum(1 for i, (_, truth) in enumerate(SENTENCES, 1) if got.get(i) == truth)
    return {"ok": ok, "total": len(SENTENCES), "dt": dt, "toks": toks, "note": ""}


def list_nvidia(key):
    req = urllib.request.Request(NVIDIA_URL + "/models", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        ids = sorted(m["id"] for m in json.load(r)["data"])
    print("\n".join(ids))
    print(f"\n{len(ids)} modelos")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-nvidia", action="store_true")
    ap.add_argument("--nvidia", nargs="*", default=[])
    ap.add_argument("--ollama", nargs="*", default=[])
    a = ap.parse_args()
    key = load_key()
    if (a.list_nvidia or a.nvidia) and not key:
        sys.exit("NVIDIA_API_KEY vazio em .env")
    if a.list_nvidia:
        return list_nvidia(key)

    runs = [(OLLAMA_URL, "ollama", f"ollama:{m}", m) for m in a.ollama]
    runs += [(NVIDIA_URL, key, f"nvidia:{m}", m) for m in a.nvidia]
    print(f"{'modelo':55} {'tons':>6} {'JSON':>5} {'corr.':>6} {'tempo':>7} {'tokens':>7}", flush=True)
    notes = []

    def run_one(item):
        base, k, label, model = item
        return label, [f(base, k, model) for f in (test_tones, test_exercises, test_correction)]

    # Modelos em paralelo (cada um faz 3 chamadas em sequência: bem abaixo de 40 req/min).
    with ThreadPoolExecutor(max_workers=max(1, len(runs))) as pool:
        for fut in as_completed([pool.submit(run_one, r) for r in runs]):
            label, res = fut.result()
            t = res[0]
            print(f"{label:55} {t['ok']}/{t['total']:<4} {res[1]['ok']}/{res[1]['total']:<3} "
                  f"{res[2]['ok']}/{res[2]['total']:<4} {sum(r['dt'] for r in res):6.1f}s "
                  f"{sum(r['toks'] for r in res):7}", flush=True)
            for name, r in zip(("tons", "json", "correção"), res):
                if r["note"]:
                    notes.append(f"  [{label}] {name}: {r['note']}")
    if notes:
        print("\nDetalhes dos erros:")
        print("\n".join(notes))


if __name__ == "__main__":
    main()
