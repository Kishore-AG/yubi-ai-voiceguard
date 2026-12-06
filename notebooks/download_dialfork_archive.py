"""Resume and verify the DialFork Zenodo archive download.

Run from the repository root with:
    python notebooks/download_dialfork_archive.py

Partial byte ranges are retained under notebooks/data/voiceguard/dialfork/ and
resumed on the next run. The final archive is created only after size and MD5
verification succeed. No archive members are extracted by this script.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import math
import os
import pathlib
import shutil
import time

import requests


REPOSITORY_ROOT = pathlib.Path(__file__).resolve().parents[1]
DIALFORK_DIR = REPOSITORY_ROOT / "notebooks" / "data" / "voiceguard" / "dialfork"
CHUNKS_DIR = DIALFORK_DIR / ".DialFork-download-chunks"
ARCHIVE_PATH = DIALFORK_DIR / "DialFork-Audio_Challenge_2026.tar.gz"
ASSEMBLED_PATH = DIALFORK_DIR / "DialFork-Audio_Challenge_2026.tar.gz.assembled.part"

DOWNLOAD_URL = (
    "https://zenodo.org/api/records/24468613/files/"
    "DialFork-Audio_Challenge_2026.tar.gz/content"
)
EXPECTED_SIZE = 5_273_092_393
EXPECTED_MD5 = "224c026afc866822c1dcab3c6b3c3d51"
CHUNK_SIZE = 8 * 1024 * 1024
WORKER_COUNT = 12
MAX_ATTEMPTS = 6


def expected_chunk_size(index: int) -> int:
    start = index * CHUNK_SIZE
    return min(CHUNK_SIZE, EXPECTED_SIZE - start)


def fetch_range(index: int) -> tuple[int, int]:
    start = index * CHUNK_SIZE
    end = start + expected_chunk_size(index) - 1
    expected = end - start + 1
    final_path = CHUNKS_DIR / f"{index:06d}.bin"
    partial_path = CHUNKS_DIR / f"{index:06d}.tmp"

    if final_path.exists() and final_path.stat().st_size == expected:
        return index, 0

    for attempt in range(MAX_ATTEMPTS):
        offset = partial_path.stat().st_size if partial_path.exists() else 0
        if offset > expected:
            partial_path.unlink()
            offset = 0
        if offset == expected:
            os.replace(partial_path, final_path)
            return index, expected

        request_start = start + offset
        requested_range = f"bytes {request_start}-{end}/{EXPECTED_SIZE}"
        try:
            with requests.get(
                DOWNLOAD_URL,
                headers={"Range": f"bytes={request_start}-{end}"},
                stream=True,
                allow_redirects=True,
                timeout=(20, 180),
            ) as response:
                if response.status_code != 206:
                    raise RuntimeError(
                        f"Range {index}: expected HTTP 206, received {response.status_code}"
                    )
                actual_range = response.headers.get("Content-Range")
                if actual_range != requested_range:
                    raise RuntimeError(
                        f"Range {index}: expected {requested_range!r}, received {actual_range!r}"
                    )
                with partial_path.open("ab" if offset else "wb") as sink:
                    for block in response.iter_content(chunk_size=1024 * 1024):
                        if block:
                            sink.write(block)

            received = partial_path.stat().st_size
            if received > expected:
                raise RuntimeError(f"Range {index}: received too many bytes ({received})")
            if received == expected:
                os.replace(partial_path, final_path)
                return index, expected
        except Exception:
            if attempt == MAX_ATTEMPTS - 1:
                raise
            time.sleep(min(2**attempt, 20))

    raise RuntimeError(f"Could not finish range {index}")


def assemble_and_verify(chunk_count: int) -> None:
    digest = hashlib.md5()
    written = 0
    ASSEMBLED_PATH.unlink(missing_ok=True)

    with ASSEMBLED_PATH.open("wb") as destination:
        for index in range(chunk_count):
            chunk_path = CHUNKS_DIR / f"{index:06d}.bin"
            expected = expected_chunk_size(index)
            if not chunk_path.exists() or chunk_path.stat().st_size != expected:
                raise RuntimeError(f"Missing or incomplete range {index}")
            with chunk_path.open("rb") as source:
                for block in iter(lambda: source.read(8 * 1024 * 1024), b""):
                    destination.write(block)
                    digest.update(block)
                    written += len(block)

    actual_md5 = digest.hexdigest()
    if written != EXPECTED_SIZE or actual_md5 != EXPECTED_MD5:
        raise RuntimeError(
            f"Archive verification failed: size={written}, md5={actual_md5}; "
            f"expected size={EXPECTED_SIZE}, md5={EXPECTED_MD5}"
        )

    os.replace(ASSEMBLED_PATH, ARCHIVE_PATH)
    print(f"Complete, verified archive: {ARCHIVE_PATH}")
    print(f"Size: {written:,} bytes; MD5: {actual_md5}")
    if CHUNKS_DIR.parent == DIALFORK_DIR and CHUNKS_DIR.name == ".DialFork-download-chunks":
        shutil.rmtree(CHUNKS_DIR)


def main() -> None:
    DIALFORK_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    if ARCHIVE_PATH.exists():
        digest = hashlib.md5()
        with ARCHIVE_PATH.open("rb") as source:
            for block in iter(lambda: source.read(8 * 1024 * 1024), b""):
                digest.update(block)
        if ARCHIVE_PATH.stat().st_size == EXPECTED_SIZE and digest.hexdigest() == EXPECTED_MD5:
            print(f"Already complete and verified: {ARCHIVE_PATH}")
            return
        raise RuntimeError("An archive exists but does not match Zenodo's size/checksum; inspect it before replacing.")

    chunk_count = math.ceil(EXPECTED_SIZE / CHUNK_SIZE)
    missing = [
        index
        for index in range(chunk_count)
        if not (CHUNKS_DIR / f"{index:06d}.bin").exists()
        or (CHUNKS_DIR / f"{index:06d}.bin").stat().st_size != expected_chunk_size(index)
    ]
    partial_bytes = sum(
        (CHUNKS_DIR / f"{index:06d}.tmp").stat().st_size
        for index in missing
        if (CHUNKS_DIR / f"{index:06d}.tmp").exists()
    )
    print(f"Ranges remaining: {len(missing)} of {chunk_count}")
    print(f"Resuming {partial_bytes / (1024 * 1024):.1f} MiB of partial ranges")

    started = time.time()
    completed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKER_COUNT) as pool:
        futures = [pool.submit(fetch_range, index) for index in missing]
        for future in concurrent.futures.as_completed(futures):
            future.result()
            completed += 1
            if completed % 25 == 0 or completed == len(futures):
                print(
                    f"Completed {completed}/{len(futures)} remaining ranges "
                    f"in {time.time() - started:.0f} seconds"
                )

    assemble_and_verify(chunk_count)


if __name__ == "__main__":
    main()
