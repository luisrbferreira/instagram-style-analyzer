#!/usr/bin/env python3
"""Copia as 4 skills geradas para ~/.claude/skills/ tornando-as globais."""
import argparse
import os
import shutil
import sys
from pathlib import Path

SKILL_TYPES = ["caption-style", "visual-style", "video-script", "content-ideation"]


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
        description="Instala as skills geradas em ~/.claude/skills/"
    )
    parser.add_argument("username", help="Username do perfil")
    parser.add_argument("--output-dir", help="Diretório base dos perfis")
    parser.add_argument(
        "--force", action="store_true", help="Sobrescreve skills já instaladas"
    )
    args = parser.parse_args()

    username = normalize_username(args.username)
    output_dir = resolve_output_dir(args.output_dir)
    src_base = output_dir / f"@{username}" / "skills"

    if not src_base.exists():
        print(f"❌ {src_base} não existe. Rode o pipeline de análise primeiro.")
        sys.exit(1)

    dest_base = Path.home() / ".claude" / "skills"
    dest_base.mkdir(parents=True, exist_ok=True)

    installed = []
    skipped = []
    for skill_type in SKILL_TYPES:
        skill_name = f"{skill_type}-{username}"
        src = src_base / skill_name
        dest = dest_base / skill_name

        if not src.exists():
            print(f"⚠️  {skill_name} não encontrada em {src}")
            continue

        if dest.exists():
            if not args.force:
                print(f"⏭️  {skill_name} já instalada (use --force para sobrescrever)")
                skipped.append(skill_name)
                continue
            shutil.rmtree(dest)

        shutil.copytree(src, dest)
        print(f"✅ {skill_name} instalada em {dest}")
        installed.append(skill_name)

    print()
    print(f"📦 {len(installed)} skill(s) instalada(s) globalmente")
    if skipped:
        print(f"⏭️  {len(skipped)} skill(s) puladas (já existiam)")
    print()
    print("Agora você pode usar em qualquer projeto Claude Code:")
    print(f'  "escreva uma caption no estilo de @{username} sobre X"')
    print(f'  "roteiro de Reel no estilo de @{username}"')
    print(f'  "ideias de post no estilo de @{username}"')


if __name__ == "__main__":
    main()
