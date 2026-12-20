import argparse
import json
import os
import re
import sys
import urllib.request
from typing import Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def normalize_base_url(url: str) -> str:
    return url.strip().strip("[]").strip('"').strip("'").rstrip("/")


def clean_json_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def resolve_model(base_url: str, model: Optional[str], timeout: int = 30) -> str:
    if model:
        return model.strip()
    env_model = os.getenv("LLM_MODEL") or os.getenv("LM_STUDIO_MODEL")
    if env_model:
        return env_model.strip()

    url = normalize_base_url(base_url)
    req = urllib.request.Request(f"{url}/models")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    models = [m.get("id", "") for m in data.get("data", []) if m.get("id")]
    chat_models = [m for m in models if "embed" not in m.lower()]
    if not chat_models:
        raise RuntimeError("Aktif bir chat modeli bulunamadi; --model parametresi ver.")
    return chat_models[0]


def generate_prompt(topic: str, base_url: str, model: str, timeout: int = 300) -> dict:
    url = normalize_base_url(base_url)
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Return strict JSON only with keys: "
                    "positive, negative, cfg, steps. No extra text."
                ),
            },
            {"role": "user", "content": topic},
        ],
        "temperature": 0.4,
        "max_tokens": 512,
    }
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    raw = data["choices"][0]["message"]["content"]
    return json.loads(clean_json_fences(raw))


def main() -> None:
    parser = argparse.ArgumentParser(description="Perla — Local LLM Prompt Pipeline CLI")
    parser.add_argument("--topic", "-t", required=True, help="Anahtar kelimeler / sahne tarifi")
    parser.add_argument(
        "--base-url",
        default=os.getenv("LLM_BASE_URL", "[http://127.0.0.1:1234/v1](http://127.0.0.1:1234/v1)"),
        help="OpenAI-uyumlu API adresi (LM Studio, Ollama vb.)",
    )
    parser.add_argument("--model", default=None, help="Model ID (boss a aktif model otomatik secilir)")
    parser.add_argument("--timeout", type=int, default=300, help="Istek zaman asimi (saniye)")
    parser.add_argument("--output", "-o", default="demo/last_output.json", help="Cikti JSON dosyasi")
    parser.add_argument("--no-comfyui", action="store_true", help="ComfyUI'ye gondermeden sadece JSON uret")
    args = parser.parse_args()

    selected_model = resolve_model(args.base_url, args.model)
    result = generate_prompt(args.topic, args.base_url, selected_model, args.timeout)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"\nModel: {selected_model}\nKaydedildi: {args.output}")

    if not args.no_comfyui:
        from comfy_client import submit_to_queue

        print("ComfyUI entegrasyonu icin submit_to_queue() cagrilabilir.")


if __name__ == "__main__":
    main()