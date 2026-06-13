from sentence_transformers import SentenceTransformer
import chromadb
import uuid


class EmbeddingManager:

    def __init__(self):

        print("Loading Sentence Transformer...")

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Connecting to ChromaDB...")

        self.client = chromadb.PersistentClient(
            path="chromadb_storage"
        )

        self.collection = self.client.get_or_create_collection(
            name="research_documents"
        )

        print("ChromaDB collection ready.")

    def store_chunks(self, chunks, source_name):

        print("=================================")
        print("Chunks received:", len(chunks))
        print("=================================")

        if not chunks:
            raise Exception("No chunks generated from document")

        print("Generating embeddings...")

        embeddings = self.model.encode(
            chunks,
            show_progress_bar=True
        )

        print("Embeddings generated:", len(embeddings))

        ids = [str(uuid.uuid4()) for _ in chunks]

        print("IDs generated:", len(ids))

        metadatas = [{"source": source_name} for _ in chunks]

        BATCH_SIZE = 500
        total_batches = (len(chunks) + BATCH_SIZE - 1) // BATCH_SIZE

        print(f"Storing in {total_batches} batches...")

        for i in range(0, len(chunks), BATCH_SIZE):

            batch_number = (i // BATCH_SIZE) + 1

            self.collection.add(
                ids=ids[i:i + BATCH_SIZE],
                documents=chunks[i:i + BATCH_SIZE],
                embeddings=embeddings[i:i + BATCH_SIZE].tolist(),
                metadatas=metadatas[i:i + BATCH_SIZE]
            )

            print(f"Stored Batch {batch_number}/{total_batches}")

        print("=================================")
        print("Stored successfully in ChromaDB")
        print("=================================")

        return len(chunks)

    def store_chunks_with_metadata(self, chunks_with_metadata, document_title):
        """
        Stores chunks in ChromaDB with full page-level metadata.
        Each chunk dict must have:
        {
            "text",
            "document_id",
            "page_number",
            "chunk_index",
            "title"
        }
        """

        if not chunks_with_metadata:
            print("No chunks to store.")
            return 0

        texts = []
        ids = []
        metadatas = []

        for chunk in chunks_with_metadata:

            chunk_id = (
                f"{chunk['document_id']}"
                f"_p{chunk['page_number']}"
                f"_c{chunk['chunk_index']}"
            )

            texts.append(chunk["text"])
            ids.append(chunk_id)
            metadatas.append({
                "document_id": chunk["document_id"],
                "page_number":  chunk["page_number"],
                "chunk_index":  chunk["chunk_index"],
                "title":        chunk["title"]
            })

        print("Generating embeddings...")

        embeddings = self.model.encode(
            texts,
            show_progress_bar=True
        )

        self.collection.upsert(
            documents=texts,
            ids=ids,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(f"Stored {len(texts)} chunks with metadata for: {document_title}")

        return len(texts)

    def delete_document_chunks(self, document_id):
        """
        Deletes all ChromaDB chunks belonging to a document_id.
        FIX: now filters by 'document_id' (was incorrectly using 'source').
        """

        try:
            print(f"Deleting ChromaDB chunks for: {document_id}")

            self.collection.delete(
                where={"document_id": str(document_id)}
            )

            print(f"Successfully deleted chunks for: {document_id}")
            return True

        except Exception as e:
            print("ChromaDB delete error:", str(e))
            return False

    def delete_chunks_by_document_id(self, document_id):
        """
        Deletes all ChromaDB chunks belonging to a document_id.
        Uses get() + delete(ids=...) for explicit confirmation of what's removed.
        """

        try:
            results = self.collection.get(
                where={"document_id": str(document_id)}
            )

            ids_to_delete = results.get("ids", [])

            if ids_to_delete:
                self.collection.delete(ids=ids_to_delete)
                print(f"Deleted {len(ids_to_delete)} chunks for document_id: {document_id}")
            else:
                print(f"No chunks found for document_id: {document_id}")

        except Exception as e:
            print(f"Error deleting chunks: {e}")

    def update_page_chunks(self, document_id: str, page_number: int, new_chunks: list):
        """
        Replaces all chunks for a specific page within a document.
        Enables targeted page-level updates without re-indexing the whole document.
        Satisfies spec 2-A: Dynamic CRUD / Modify.
        """

        try:
            results = self.collection.get(
                where={
                    "$and": [
                        {"document_id": str(document_id)},
                        {"page_number": page_number},
                    ]
                }
            )

            existing_ids = results.get("ids", [])

            if existing_ids:
                self.collection.delete(ids=existing_ids)
                print(
                    f"Removed {len(existing_ids)} old chunks "
                    f"for doc={document_id} page={page_number}"
                )

        except Exception as e:
            print(f"Warning: could not delete old page chunks: {e}")

        if new_chunks:
            self.store_chunks_with_metadata(
                new_chunks,
                document_title=f"doc_{document_id}_page_{page_number}"
            )

    def get_collection_count(self):

        try:
            count = self.collection.count()
            print(f"Total vectors in ChromaDB: {count}")
            return count

        except Exception as e:
            print("Count error:", str(e))
            return 0