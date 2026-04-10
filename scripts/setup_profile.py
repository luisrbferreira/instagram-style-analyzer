#!/usr/bin/env python3
"""Cria a estrutura de pastas para um novo perfil do Instagram."""
import argparse
import os
import sys
from pathlib import Path

SUBDIRS = [
    "raw",
    "images",
    "videos",
    "audio",
    "transcripts",
    "metadata",
    "analysis",
    "skills",
]


def resolve_output_dir(arg_value: str | None) -> Path:
    if arg_value:
        return Path(arg_value).expanduser().resolve()
    env_value = os.environ.get("IGSA_OUTPUT_DIR")
    if env_value:
        return Path(env_value).expanduser().resolve()
    return Path.home() / "instagram-analyses"


def normalize_username(raw: str) -> str:
    username = raw.lstrip("@").strip("/")
    if "instagram.com" in username:
        username = username.rstrip("/").split("/")[-1]
    return username


def main():
    parser = argparse.ArgumentParser(
        description="Cria estrutura de pastas para um perfil do Instagram."
    )
    parser.add_argument("username", help="Username do perfil (com ou sem @)")
    parser.add_argument(
        "--output-dir",
        help="Diretório base para os perfis (default: ~/instagram-analyses ou $IGSA_OUTPUT_DIR)",
    )
    args = parser.parse_args()

    username = normalize_username(args.username)
    output_dir = resolve_output_dir(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    base = output_dir / f"@{username}"

    if base.exists():
        print(f"⚠️  {base} já existe")
        sys.exit(2)

    for sub in SUBDIRS:
        (base / sub).mkdir(parents=True, exist_ok=True)

    (base / "metadata" / "posts.json").write_text("[]", encoding="utf-8")
    print(f"✅ Estrutura criada em {base}")
    print(f"   Subpastas: {', '.join(SUBDIRS)}")


if __name__ == "__main__":
    main()
