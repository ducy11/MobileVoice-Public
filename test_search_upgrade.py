import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "backend"))

from backend.app.services.knowledge_service import knowledge_service

if __name__ == "__main__":
    print("--- STARTING CORE SEARCH REPLACEMENT TEST ---")

    knowledge_service.load()

    sample_query = "Cho toi thong tin ve tac pham da co hoai lang"
    print(f"\n[USER SEARCH COMMAND]: '{sample_query}'")

    context_output = knowledge_service.get_context_for_prompt(sample_query)

    print("\n[UPGRADED GENERATED CONTEXT TEXT]:")
    print(context_output.context_text)
    print("\n[MATCHED ENTITY TRACKING LABELS]:", context_output.matched_ids)
    print("--- SEARCH REPLACEMENT TEST END ---")