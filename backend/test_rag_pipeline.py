#!/usr/bin/env python3
"""
Test RAG pipeline: KnowledgeService loads data, indexes into Milvus, and performs search.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
os.environ["MILVUS_HOST"] = "localhost"
os.environ["EMBEDDING_DEVICE"] = "cuda"
os.environ["KNOWLEDGE_DATA_DIR"] = str(Path(__file__).parent / "app" / "data")

from app.services.knowledge_service import knowledge_service
from app.services.vector_db_service import vector_db_service


def main():
    print("=" * 60)
    print("  RAG PIPELINE TEST (KnowledgeService + Milvus VectorDB)")
    print("=" * 60)

    # Drop old collection for clean test
    print("\n[1] Dropping old collection for clean test...")
    from pymilvus import MilvusClient
    c = MilvusClient(uri=f"http://{os.environ['MILVUS_HOST']}:{os.environ.get('MILVUS_PORT', '19530')}")
    if c.has_collection("heritage_qa_collection"):
        c.drop_collection("heritage_qa_collection")
        print("    Dropped existing collection.")
    else:
        print("    No existing collection found.")
    c.close()

    # Reset singletons
    knowledge_service._loaded = False
    knowledge_service._vector_indexed = False
    vector_db_service._initialized = False
    vector_db_service._enabled = True

    # Load knowledge base and auto-index into Milvus
    print("\n[2] Loading knowledge base and indexing into Milvus...")
    knowledge_service.load()

    print(f"\n    Knowledge loaded:      {knowledge_service.is_loaded}")
    print(f"    Vector search enabled: {knowledge_service.stats['vector_search_enabled']}")
    print(f"    Vector indexed:        {knowledge_service.stats['vector_indexed']}")
    print(f"    Sites:                 {knowledge_service.stats['sites']}")
    print(f"    Artists:               {knowledge_service.stats['artists']}")
    print(f"    Pieces:                {knowledge_service.stats['pieces']}")
    print(f"    Terminology:           {knowledge_service.stats['terminology']}")

    if not knowledge_service.stats["vector_indexed"]:
        print("\n[FAIL] Vector indexing did not complete. Aborting.")
        sys.exit(1)

    # Get collection stats
    print("\n[3] Milvus collection stats:")
    stats = vector_db_service.get_stats()
    print(f"    {stats}")

    # Test semantic search queries
    print("\n[4] Testing semantic search queries:")
    queries = [
        "Cho toi thong tin ve tac pham da co hoai lang",
        "nha hat cai luong o Sai Gon",
        "nghe si cai luong noi tieng",
        "cai luong la gi",
        "di tich van hoa mien Tay",
    ]

    all_pass = True
    for q in queries:
        print(f"\n  --- Query: \"{q}\" ---")
        ctx = knowledge_service.get_context_for_prompt(q)
        print(f"    matched_count: {ctx.matched_count}")
        print(f"    matched_ids:   {ctx.matched_ids}")
        print(f"    vector_hits:   {len(ctx.vector_hits)}")
        if ctx.vector_hits:
            for h in ctx.vector_hits[:3]:
                preview = h["text"][:70] + "..." if len(h["text"]) > 70 else h["text"]
                print(f"      -> {h['entity_id']} ({h['entity_type']}) dist={h['distance']:.4f}")
                print(f"         {preview}")
        ctx_preview = ctx.context_text[:200] + "..." if len(ctx.context_text) > 200 else ctx.context_text
        print(f"    context_preview: {ctx_preview}")
        if ctx.matched_count == 0:
            all_pass = False

    # Summary
    print("\n" + "=" * 60)
    print("  SUMMARY")
    print("=" * 60)
    checks = [
        ("Knowledge base loaded", knowledge_service.is_loaded),
        ("Vector indexed into Milvus", knowledge_service.stats["vector_indexed"]),
        ("All queries returned results", all_pass),
    ]
    all_ok = True
    for name, passed in checks:
        status = "[PASS]" if passed else "[FAIL]"
        if not passed:
            all_ok = False
        print(f"    {status} {name}")

    print()
    if all_ok:
        print("    *** ALL TESTS PASSED - RAG Pipeline is working correctly! ***")
    else:
        print("    *** SOME TESTS FAILED - Please review the output above. ***")
    print("=" * 60)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()