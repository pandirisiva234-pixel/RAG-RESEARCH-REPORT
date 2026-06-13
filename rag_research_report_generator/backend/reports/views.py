from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import FileResponse

from retrieval.pipeline import RetrievalPipeline
from services.gemini_service import generate_report
from guardrails.input_guardrails import check_input
from guardrails.output_guardrails import verify_output

from reports.pdf_generator import create_pdf
from reports.html_generator import create_html
from reports.docx_generator import create_docx
from reports.pptx_generator import create_pptx
from reports.xlsx_generator import create_xlsx

from .models import GeneratedReport
from documents.models import QueryHistory

import tempfile


class ReportGenerationView(APIView):

    def post(self, request):
        query = request.data.get("query", "").strip()

        # ── 1. INPUT GUARDRAIL ────────────────────────────────────────────────
        is_safe, reason = check_input(query)
        if not is_safe:
            return Response({"error": reason}, status=400)

        # ── 2. RETRIEVAL ──────────────────────────────────────────────────────
        pipeline = RetrievalPipeline()
        chunks = pipeline.retrieve(query)   # returns list of strings

        if not chunks:
            return Response(
                {"error": "No relevant documents found in the knowledge base for this query."},
                status=404
            )

        # ── 3. GENERATE (with built-in API fallback) ──────────────────────────
        # generate_report handles Gemini failures internally and returns
        # raw chunks with a warning instead of crashing.
        report = generate_report(query, chunks)

        # ── 4. OUTPUT GUARDRAIL ───────────────────────────────────────────────
        is_verified, unverified_claims = verify_output(report, chunks)
        if not is_verified:
            warning = (
                "\n\n---\n"
                "> ⚠️ **Output Verification Warning**\n"
                "> Some claims in this report could not be verified against "
                "the retrieved source documents. Please review critically.\n"
                f"> Unverified terms: `{', '.join(unverified_claims[:10])}`"
            )
            report += warning

        # ── 5. PERSIST ────────────────────────────────────────────────────────
        query_obj = QueryHistory.objects.create(query_text=query)
        GeneratedReport.objects.create(
            query=query_obj,
            report_title=query[:200],
            report_content=report,
            status="completed"
        )

        return Response({"query": query, "report": report})


class ReportHistoryView(APIView):

    def get(self, request):
        reports = GeneratedReport.objects.order_by("-created_at")
        data = [
            {
                "report_id": str(r.report_id),
                "title": r.report_title,
                "created_at": r.created_at,
                "status": r.status,
            }
            for r in reports
        ]
        return Response(data)


# ── Download Views (unchanged logic, DRY refactor) ────────────────────────────

def _download(request, creator_fn, suffix, filename):
    report = request.data.get("report")
    if not report:
        return Response({"error": "Report content is required."}, status=400)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    creator_fn(report, tmp.name)
    return FileResponse(open(tmp.name, "rb"), as_attachment=True, filename=filename)


class DownloadReportPDFView(APIView):
    def post(self, request):
        return _download(request, create_pdf, ".pdf", "Research_Report.pdf")

class DownloadHTMLView(APIView):
    def post(self, request):
        return _download(request, create_html, ".html", "Research_Report.html")

class DownloadDOCXView(APIView):
    def post(self, request):
        return _download(request, create_docx, ".docx", "Research_Report.docx")

class DownloadPPTXView(APIView):
    def post(self, request):
        return _download(request, create_pptx, ".pptx", "Research_Report.pptx")

class DownloadXLSXView(APIView):
    def post(self, request):
        return _download(request, create_xlsx, ".xlsx", "Research_Report.xlsx")