#!/usr/bin/env python3
"""
Test script to verify Vector Database (Milvus) is working correctly.
Tests: connection, embedding generation, collection creation, insert, and search.
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

os.environ["MILVUS_HOST"] = "localhost"
os.environ["EMBEDDING_DEVICE"] = "cuda" 

from app.services.vector_db_service import VectorDBService
from app.core.config import settings


def print_separator(title=""):
    print(f"\n{'='*60}")
    if title:
        print(f"  {title}")
        print(f"{'='*60}")


def main():
    print_separator("VECTOR DATABASE TEST - Milvus v2.6")
    print(f"Milvus URI:    http://{settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
    print(f"Collection:    {settings.MILVUS_COLLECTION_NAME}")
    print(f"Dimension:     {settings.MILVUS_DIMENSION}")
    print(f"Embedding:     {settings.EMBEDDING_MODEL_NAME}")
    print(f"Device:        {settings.EMBEDDING_DEVICE}")
    print(f"Vector Search: {settings.VECTOR_SEARCH_ENABLED}")

    # --- Step 1: Initialize service ---
    print_separator("STEP 1: Initialize VectorDBService")
    service = VectorDBService()
    print(f"  is_enabled:      {service.is_enabled}")
    print(f"  is_initialized:  {service.is_initialized}")

    ok = service._ensure_initialized()
    print(f"  _ensure_initialized() -> {ok}")
    print(f"  is_initialized after: {service.is_initialized}")

    if not ok:
        print("\n[FAIL] Could not initialize VectorDBService. Aborting.")
        sys.exit(1)

    print("\n  [PASS] Service initialized successfully!")

    # --- Step 2: Test embedding generation ---
    print_separator("STEP 2: Test Embedding Generation")
    test_text = "Cải lương là nghệ thuật truyền thống của miền Nam Việt Nam"
    print(f"  Input text: {test_text}")

    vec = service.embed_text(test_text)
    if vec is None:
        print("\n  [FAIL] Embedding generation returned None. Aborting.")
        sys.exit(1)

    print(f"  Vector dimension: {len(vec)}")
    print(f"  First 5 values:   {vec[:5]}")
    assert len(vec) == settings.MILVUS_DIMENSION, \
        f"Dimension mismatch: expected {settings.MILVUS_DIMENSION}, got {len(vec)}"
    print("\n  [PASS] Embedding generation works correctly!")

    # --- Step 3: Test batch embedding ---
    print_separator("STEP 3: Test Batch Embedding")
    batch_texts = [
        "Nhà hát Cải lương Trần Hữu Trang",
        "Nghệ sĩ Bảy Nởu là danh hài nổi tiếng",
        "Tác phẩm Đồ Sơn Phong Vân Ký",
    ]
    print(f"  Input: {len(batch_texts)} texts")
    batch_vecs = service.embed_batch(batch_texts)
    if batch_vecs is None:
        print("\n  [FAIL] Batch embedding returned None. Aborting.")
        sys.exit(1)
    print(f"  Output: {len(batch_vecs)} vectors, each dim={len(batch_vecs[0])}")
    assert len(batch_vecs) == len(batch_texts)
    print("\n  [PASS] Batch embedding works correctly!")

    # --- Step 4: Test insert ---
    print_separator("STEP 4: Test Insert into Milvus")
    test_records = [
        {
            "text": "Cải lương là loại hình nghệ thuật sân khấu truyền thống của miền Nam Việt Nam, ra đời đầu thế kỷ 20.",
            "entity_id": "test-cai-luong",
            "entity_type": "art_form",
        },
        {
            "text": "Nhà hát Cải lương Trần Hữu Trang là nhà hát chuyên nghiệp lớn nhất về nghệ thuật Cải lương tại TP.HCM.",
            "entity_id": "test-tran-huu-trang",
            "entity_type": "site",
        },
        {
            "text": "Nghệ sĩ Bảy Nởu là một trong những danh hài nổi tiếng nhất của sân khấu Cải lương miền Nam.",
            "entity_id": "test-bay-neou",
            "entity_type": "artist",
        },
        {
            "text": "Tác phẩm Đồ Sơn Phong Vân Ký là một trong những vở diễn Cải lương kinh điển được yêu thích.",
            "entity_id": "test-do-son",
            "entity_type": "piece",
        },
    ]
    print(f"  Inserting {len(test_records)} test records...")
    insert_ok = service.insert_texts(test_records)
    print(f"  insert_texts() -> {insert_ok}")

    if not insert_ok:
        print("\n  [FAIL] Insert failed. Aborting.")
        sys.exit(1)

    # Flush to make data searchable
    service.flush()
    print("  Flushed data to make it searchable.")
    # Give Milvus a moment to process
    time.sleep(2)
    print("\n  [PASS] Insert works correctly!")

    # --- Step 5: Test search ---
    print_separator("STEP 5: Test Semantic Search")
    queries = [
        "nghệ thuật truyền thống miền Nam",
        "nhà hát cải lương ở Sài Gòn",
        "danh hài nổi tiếng sân khấu",
        "vở diễn kinh điển cải lương",
    ]

    all_pass = True
    for q in queries:
        print(f"\n  Query: '{q}'")
        hits = service.search(q, top_k=3)
        print(f"  Hits: {len(hits)}")
        for i, hit in enumerate(hits):
            text_preview = hit["text"][:80] + "..." if len(hit["text"]) > 80 else hit["text"]
            print(f"    [{i+1}] entity_id={hit['entity_id']}, type={hit['entity_type']}, "
                  f"distance={hit['distance']:.4f}")
            print(f"        text: {text_preview}")
        if len(hits) == 0:
            all_pass = False

    if all_pass:
        print("\n  [PASS] Search returns results for all queries!")
    else:
        print("\n  [WARN] Some queries returned no results (may be normal for small dataset)")

    # --- Step 6: Test stats ---
    print_separator("STEP 6: Test Collection Stats")
    stats = service.get_stats()
    print(f"  Stats: {stats}")
    if "error" in stats:
        print("\n  [WARN] Stats returned an error (non-critical)")
    else:
        print("\n  [PASS] Stats retrieval works!")

    # --- Summary ---
    print_separator("SUMMARY")
    checks = [
        ("Milvus connection", ok),
        ("Embedding generation", vec is not None),
        ("Batch embedding", batch_vecs is not None),
        ("Insert records", insert_ok),
        ("Search results", all_pass),
    ]
    all_ok = True
    for name, passed in checks:
        status = "[PASS]" if passed else "[FAIL]"
        if not passed:
            all_ok = False
        print(f"  {status} {name}")

    print()
    if all_ok:
        print("  *** ALL TESTS PASSED - Vector Database is working correctly! ***")
    else:
        print("  *** SOME TESTS FAILED - Please review the output above. ***")

    print_separator()
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()