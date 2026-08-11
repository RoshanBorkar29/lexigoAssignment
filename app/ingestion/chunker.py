from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_documents(documents,chunk_size=400,chunk_overlap=100):
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )
    chunks=[]

    for document in documents:
        split_texts=splitter.split_text(
            document["text"]

        )
        source=document["source"]
        source_stem=source.rsplit(".",1)[0]
        for index,text in enumerate(split_texts):
            chunks.append(
                {
                    "chunk_id":f"{source_stem}_{index:03d}",
                    "source":source,
                    "text":text,
                }
            )

    return chunks
