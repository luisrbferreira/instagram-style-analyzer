#!/usr/bin/env python3
"""Baixa os N posts mais recentes de um perfil do Instagram via instaloader."""
import argparse
import json
import os
import sys
from pathlib import Path

try:
    import instaloader
except ImportError:
    print("❌ instaloader não instalado. Rode bootstrap.sh primeiro.")
    sys.exit(1)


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
        description="Baixa posts recentes de um perfil do Instagram."
    )
    parser.add_argument("username", help="Username do perfil (com ou sem @)")
    parser.add_argument("--limit", type=int, default=50, help="Quantidade de posts")
    parser.add_argument("--output-dir", help="Diretório base para os perfis")
    args = parser.parse_args()

    username = normalize_username(args.username)
    output_dir = resolve_output_dir(args.output_dir)
    base = output_dir / f"@{username}"

    if not base.exists():
        print(f"❌ Pasta {base} não existe. Rode setup_profile.py primeiro.")
        sys.exit(1)

    raw_dir = base / "raw"
    raw_dir.mkdir(exist_ok=True)

    L = instaloader.Instaloader(
        dirname_pattern=str(raw_dir),
        save_metadata=True,
        download_comments=False,
        post_metadata_txt_pattern="",
        quiet=True,
    )

    print(f"🔍 Buscando perfil @{username}...")
    try:
        profile = instaloader.Profile.from_username(L.context, username)
    except instaloader.exceptions.ProfileNotExistsException:
        print(f"❌ Perfil @{username} não existe")
        sys.exit(2)
    except instaloader.exceptions.LoginRequiredException:
        print(f"❌ Perfil @{username} é privado ou exige login")
        print("   Faça login com: instaloader --login=SEU_USERNAME")
        sys.exit(3)
    except instaloader.exceptions.ConnectionException as e:
        print(f"❌ Erro de conexão: {e}")
        print("   Pode ser rate limit. Aguarde algumas horas e tente novamente.")
        sys.exit(4)

    print(f"📥 Baixando até {args.limit} posts mais recentes...")
    posts_data = []
    for i, post in enumerate(profile.get_posts()):
        if i >= args.limit:
            break
        try:
            L.download_post(post, target=username)
            post_type = (
                "video"
                if post.is_video
                else ("carousel" if post.typename == "GraphSidecar" else "image")
            )
            posts_data.append(
                {
                    "id": post.shortcode,
                    "date": post.date_utc.isoformat(),
                    "type": post_type,
                    "caption": post.caption or "",
                    "hashtags": list(post.caption_hashtags),
                    "mentions": list(post.caption_mentions),
                    "likes": post.likes,
                    "comments": post.comments,
                    "video_duration": post.video_duration if post.is_video else None,
                    "url": f"https://instagram.com/p/{post.shortcode}/",
                }
            )
            print(f"  [{i+1}/{args.limit}] {post.shortcode} ({post_type}) ✓")
        except Exception as e:
            print(f"  [{i+1}/{args.limit}] {post.shortcode} ✗ {e}")

    metadata_file = base / "metadata" / "posts.json"
    metadata_file.write_text(
        json.dumps(posts_data, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    n_img = sum(1 for p in posts_data if p["type"] == "image")
    n_car = sum(1 for p in posts_data if p["type"] == "carousel")
    n_vid = sum(1 for p in posts_data if p["type"] == "video")
    print()
    print(f"✅ {len(posts_data)} posts baixados")
    print(f"   {n_img} imagens | {n_car} carrosséis | {n_vid} vídeos")
    print(f"📄 Metadados: {metadata_file}")


if __name__ == "__main__":
    main()
