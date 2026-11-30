from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Connection

from app.models import Agent, Character, Project

PROJECT_ID = uuid5(NAMESPACE_URL, "nara-studio:project:nara-kawan-semesta")

AGENT_SEEDS = (
    {
        "code": "studio_director",
        "name": "Studio Director",
        "description": "Koordinator utama workflow produksi episode.",
        "role": (
            "Menerima permintaan produksi; memahami tujuan episode; membagi pekerjaan menjadi "
            "task; menentukan urutan eksekusi agen; mengelola workflow; memastikan seluruh "
            "tahap produksi selesai."
        ),
    },
    {
        "code": "creative_director",
        "name": "Creative Director",
        "description": "Menetapkan konsep kreatif dan menjaga konsistensi identitas channel.",
        "role": (
            "Menentukan konsep kreatif episode, tema, pesan cerita, tone, mood, dan arah visual; "
            "menjaga konsistensi dengan identitas channel."
        ),
    },
    {
        "code": "scriptwriter",
        "name": "Scriptwriter",
        "description": "Mengembangkan ide cerita, sinopsis, logline, naskah, dan dialog.",
        "role": (
            "Mengembangkan ide cerita; menulis sinopsis, logline, naskah, dan dialog; menentukan "
            "konflik serta penyelesaian; mengestimasi durasi cerita."
        ),
    },
    {
        "code": "character_designer",
        "name": "Character Designer",
        "description": "Mengembangkan spesifikasi karakter sesuai Character Bible.",
        "role": (
            "Mengembangkan spesifikasi karakter; menentukan penampilan fisik, pakaian, warna, "
            "dan ekspresi; menjaga konsistensi karakter berdasarkan Character Bible."
        ),
    },
    {
        "code": "storyboard_agent",
        "name": "Storyboard Agent",
        "description": "Mengubah naskah menjadi scene dan shot storyboard.",
        "role": (
            "Mengubah naskah menjadi storyboard; membagi cerita menjadi scene dan shot; "
            "menentukan camera angle, framing, camera movement, dan visual description."
        ),
    },
    {
        "code": "image_video_generation",
        "name": "Image & Video Generation Agent",
        "description": "Menyiapkan prompt dan metadata generasi media.",
        "role": (
            "Menghasilkan prompt gambar dan video; menentukan visual references; menyusun "
            "negative prompts jika didukung; mengelola permintaan generasi media dan mencatat "
            "metadata hasil generasi; mendukung unggah aset manual bila provider belum tersedia."
        ),
    },
    {
        "code": "quality_control",
        "name": "Quality Control Agent",
        "description": "Mengevaluasi hasil produksi dan menentukan status kelulusan.",
        "role": (
            "Mengevaluasi hasil naskah; memeriksa konsistensi karakter, kontinuitas cerita, "
            "kualitas visual jika aset tersedia, dan kesesuaian brief; memberikan skor dan "
            "rekomendasi revisi; menentukan status kelulusan."
        ),
    },
)

CHARACTER_SEEDS = (
    ("Nara", "nara"),
    ("Piko", "piko"),
    ("Momo", "momo"),
    ("Lumi", "lumi"),
)


def seed_initial_data(connection: Connection) -> None:
    connection.execute(
        insert(Project)
        .values(
            id=PROJECT_ID,
            slug="nara-kawan-semesta",
            name="Nara & Kawan Semesta",
            description=None,
            language="Bahasa Indonesia",
            visual_style="Realistic 3D",
            target_audience="All Ages",
            content_format="Shorts and Long-form",
            content_type="Mixed",
            world_concept="Mixed world concept",
            status="Active",
            creative_config={},
        )
        .on_conflict_do_nothing(constraint="uq_projects_slug")
    )
    project_id = connection.execute(
        select(Project.id).where(Project.slug == "nara-kawan-semesta")
    ).scalar_one()

    for agent in AGENT_SEEDS:
        connection.execute(
            insert(Agent)
            .values(id=uuid5(NAMESPACE_URL, f"nara-studio:agent:{agent['code']}"), **agent)
            .on_conflict_do_nothing(constraint="uq_agents_code")
        )

    for name, character_code in CHARACTER_SEEDS:
        connection.execute(
            insert(Character)
            .values(
                id=uuid5(NAMESPACE_URL, f"nara-studio:character:{character_code}"),
                project_id=project_id,
                name=name,
                character_code=character_code,
                version=1,
                canon_status="Draft",
            )
            .on_conflict_do_nothing(constraint="uq_characters_project_code_version")
        )
