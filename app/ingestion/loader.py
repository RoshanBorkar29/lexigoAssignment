from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = PROJECT_ROOT / "corpus" / "gen_ai_takehome_sample_corpus"

def load_documents():
    documents=[]

    for file_paths in sorted(CORPUS_DIR.glob("*.md")):
        text=file_paths.read_text(
            encoding="utf-8"
        )
        documents.append({
            "source":file_paths.name,
            "path":str(file_paths),
            "text":text
        })

    return documents