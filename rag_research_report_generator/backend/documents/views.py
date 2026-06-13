"""
documents/views.py

Changes:
  1. DeleteDocumentView now calls delete_chunks_by_document_id() (bug fix).
  2. Added UpdateDocumentView — PUT /api/documents/<id>/update/
     satisfies spec 2-A (Dynamic CRUD / Modify).
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Document
from .serializers import DocumentSerializer
from .chunking import DocumentChunker
from .embeddings import EmbeddingManager

from retrieval.retriever import Retriever
from guardrails.input_guardrails import check_input

import traceback
import os


class DocumentUploadView(APIView):

    def get(self, request):
        return Response({"message": "Upload endpoint working"})

    def post(self, request):
        serializer = DocumentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        document = serializer.save()

        try:
            document.file_size = document.file.size
            document.file_type = document.file.name.split(".")[-1].lower()
            document.processing_status = "PROCESSING"
            document.save()

            file_path = document.file.path
            print("======================")
            print("File Path:", file_path)
            print("File Type:", document.file_type)
            print("======================")

            chunker = DocumentChunker()
            pages = chunker.extract_text_with_pages(file_path)
            chunks_with_metadata = chunker.chunk_pages(
                pages,
                document_id=str(document.document_id),
                title=document.title
            )
            print(f"Total chunks with metadata: {len(chunks_with_metadata)}")

            embedding_manager = EmbeddingManager()
            embedding_manager.store_chunks_with_metadata(chunks_with_metadata, document.title)

            document.total_chunks = len(chunks_with_metadata)
            document.processing_status = "COMPLETED"
            document.save()

            return Response(
                {
                    "message": "Document uploaded and indexed successfully",
                    "document_id": str(document.document_id),
                    "file_type": document.file_type,
                    "file_size": document.file_size,
                    "chunks_created": len(chunks_with_metadata),
                    "pages_processed": len(pages),
                },
                status=status.HTTP_201_CREATED
            )

        except Exception as e:
            traceback.print_exc()
            document.processing_status = "FAILED"
            document.save()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UpdateDocumentView(APIView):
    """
    PUT /api/documents/<document_id>/update/

    Replaces the file and re-indexes without rebuilding the entire vector store.
    Steps: delete old vectors → delete old file → save new file → re-chunk → re-embed.
    """

    def put(self, request, document_id):
        try:
            doc = Document.objects.get(document_id=document_id)
        except Document.DoesNotExist:
            return Response({"error": "Document not found"}, status=status.HTTP_404_NOT_FOUND)

        new_file = request.FILES.get("file")
        if not new_file:
            return Response(
                {"error": "A new file must be provided."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            embedding_manager = EmbeddingManager()

            # Step 1: Remove old vectors
            print(f"Removing old vectors for document_id: {document_id}")
            embedding_manager.delete_chunks_by_document_id(str(document_id))

            # Step 2: Remove old physical file
            if doc.file and os.path.isfile(doc.file.path):
                os.remove(doc.file.path)
                print(f"Removed old file: {doc.file.path}")

            # Step 3: Save new file
            doc.file = new_file
            doc.file_size = new_file.size
            doc.file_type = new_file.name.split(".")[-1].lower()
            doc.processing_status = "PROCESSING"
            doc.save()

            # Step 4: Re-index
            chunker = DocumentChunker()
            pages = chunker.extract_text_with_pages(doc.file.path)
            chunks_with_metadata = chunker.chunk_pages(
                pages,
                document_id=str(doc.document_id),
                title=doc.title
            )
            embedding_manager.store_chunks_with_metadata(chunks_with_metadata, doc.title)

            doc.total_chunks = len(chunks_with_metadata)
            doc.processing_status = "COMPLETED"
            doc.save()

            return Response(
                {
                    "message": "Document updated and re-indexed successfully",
                    "document_id": str(doc.document_id),
                    "chunks_created": len(chunks_with_metadata),
                    "pages_processed": len(pages),
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            traceback.print_exc()
            doc.processing_status = "FAILED"
            doc.save()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteDocumentView(APIView):

    def delete(self, request, document_id):
        try:
            doc = Document.objects.get(document_id=document_id)
            print(f"Deleting document: {doc.title}")

            embedding_manager = EmbeddingManager()
            # FIX: now calls the corrected method (was using wrong metadata key)
            embedding_manager.delete_chunks_by_document_id(str(doc.document_id))

            if doc.file and os.path.isfile(doc.file.path):
                os.remove(doc.file.path)

            doc.delete()

            return Response(
                {"message": "Document, file and ChromaDB chunks deleted successfully"},
                status=status.HTTP_200_OK
            )

        except Document.DoesNotExist:
            return Response({"error": "Document not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            traceback.print_exc()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DocumentListView(APIView):

    def get(self, request):
        documents = Document.objects.all().order_by("-uploaded_at")
        serializer = DocumentSerializer(documents, many=True)
        return Response(serializer.data)


class QueryView(APIView):

    def post(self, request):
        query = request.data.get("query", "").strip()
        if not query:
            return Response({"error": "Query is required"}, status=400)

        is_safe, reason = check_input(query)
        if not is_safe:
            return Response({"error": reason}, status=400)

        retriever = Retriever()
        results = retriever.search(query)
        return Response({"query": query, "results": results})