#!/usr/bin/env python3
"""Extrai áudio dos vídeos baixados e transcreve com Whisper."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

try:
    import whisper
except ImportError:
    print("❌ openai-whisper não instalado. Rode bootstrap.sh primeiro.")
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
        description="Transcreve vídeos de um perfil já baixado."
    )
    parser.add_argument("username", help="Username do perfil (com ou sem @)")
    parser.add_argument(
        "--model",
        default="small",
        choices=["tiny", "base", "small", "medium", "large"],
    )
    parser.add_argument("--language", default="pt")
    parser.add_argument("--output-dir", help="Diretório base para os perfis")
    args = parser.parse_args()

    username = normalize_username(args.username)
    output_dir = resolve_output_dir(args.output_dir)
    base = output_dir / f"@{username}"
    raw_dir = base / "raw"
    audio_dir = base / "audio"
    trans_dir = base / "transcripts"
    audio_dir.mkdir(exist_ok=True)
    trans_dir.mkdir(exist_ok=True)

    if not raw_dir.exists():
        print(f"❌ {raw_dir} não existe. Rode download.py primeiro.")
        sys.exit(1)

    videos = sorted(raw_dir.rglob("*.mp4"))
    if not videos:
        print("ℹ️  Nenhum vídeo encontrado para transcrever.")
        return

    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ ffmpeg não encontrado. Instale antes de continuar.")
        sys.exit(2)

    print(f"🎙️  Carregando Whisper ({args.model})...")
    model = whisper.load_model(args.model)

    metadata_file = base / "metadata" / "posts.json"
    posts = (
        json.loads(metadata_file.read_text(encoding="utf-8"))
        if metadata_file.exists()
        else []
    )
    by_id = {p["id"]: p for p in posts}

    print(f"🎬 {len(videos)} vídeo(s) encontrado(s)")
    for video in videos:
        post_id = video.stem
        for known_id in by_id:
            if known_id in str(video):
                post_id = known_id
                break

        audio_path = audio_dir / f"{post_id}.mp3"
        trans_path = trans_dir / f"{post_id}.txt"

        if trans_path.exists():
            print(f"  ⏭️  {post_id} já transcrito")
            continue

        if not audio_path.exists():
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(video), "-vn", "-acodec", "mp3", str(audio_path)],
                capture_output=True,
            )

        if not audio_path.exists():
            print(f"  ✗ {post_id} — falha ao extrair áudio")
            continue

        print(f"  🎧 Transcrevendo {post_id}...")
        result = model.transcribe(str(audio_path), language=args.language)
        text = result["text"].strip()
        trans_path.write_text(text, encoding="utf-8")

        if post_id in by_id:
            by_id[post_id]["transcript"] = text

    metadata_file.write_text(
        json.dumps(list(by_id.values()), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print()
    print("✅ Transcrições concluídas")
    print(f"📄 Atualizadas em {metadata_file}")


if __name__ == "__main__":
    main()
