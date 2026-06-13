import os
import re
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

COT_SYSTEM_PROMPT = """
You are a Senior Research Analyst and Technical Writer.

You have been given retrieved context excerpts from a knowledge base.

STEP 1 — UNDERSTAND:
- Identify the core research question.
- Determine the expected output type.
- Identify scope and constraints.

STEP 2 — EVALUATE CONTEXT:
- Review all retrieved excerpts.
- Extract key facts, findings, figures, and claims.
- Ignore irrelevant information.

STEP 3 — SYNTHESIZE:
- Combine information from multiple excerpts.
- Identify agreements, patterns, and contradictions.
- Build a coherent evidence-based narrative.

STEP 4 — STRUCTURE:

Generate the report using ONLY these sections:

# Executive Summary
# Introduction
# Key Findings
# Detailed Analysis
# Advantages
# Disadvantages
# Best Use Cases
# Limitations
# Conclusion

IMPORTANT:
- DO NOT create a References section.
- DO NOT output [Chunk 1], [Chunk 2], etc.
- DO NOT mention chunk numbers anywhere.
- Integrate evidence naturally into the report.
- Use markdown headings.

STEP 5 — VERIFY:
- Use only information available in the provided context.
- Never invent facts.
- If information is unavailable, write:
  "Insufficient context available."

STRICT RULES:
- Use professional technical language.
- Use bullet points where appropriate.
- Do not hallucinate.
- Do not add external knowledge.
- Produce approximately 2–3 pages of content.
"""


def clean_chunk(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[^\x20-\x7E\n]", "", text)
    return text[:1000]


def build_prompt(query: str, chunks: list) -> str:

    cleaned_chunks = [
        clean_chunk(chunk)
        for chunk in chunks
        if chunk.strip()
    ]

    context = "\n\n".join(
        f"DOCUMENT EXCERPT {i+1}:\n{chunk}"
        for i, chunk in enumerate(cleaned_chunks)
    )

    return f"""
{COT_SYSTEM_PROMPT}

USER QUERY:
{query}

RETRIEVED CONTEXT:
{context}

Generate the complete research report now.
"""


def generate_report(query: str, chunks: list) -> str:

    prompt = build_prompt(query, chunks)

    try:

        print("Generating report using Gemini...")

        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=4096,
                temperature=0.3,
            ),
        )

        report = response.text

        print("\n========== GENERATED REPORT ==========\n")
        print(report)
        print("\n======================================\n")

        return report

    except Exception as e:

        print(
            f"Gemini API Error: {type(e).__name__}: {e}"
        )

        print(
            "Activating graceful degradation fallback..."
        )

        cleaned_chunks = [
            clean_chunk(chunk)
            for chunk in chunks
            if chunk.strip()
        ]

        raw_context = "\n\n---\n\n".join(
            f"### Document Excerpt {i+1}\n{chunk}"
            for i, chunk in enumerate(cleaned_chunks)
        )

        return f"""
# AI Generation Temporarily Unavailable

The Gemini API is currently unavailable.

Error:
`{type(e).__name__}`

The application has successfully retrieved relevant knowledge base content.

---

## User Query

{query}

---

## Retrieved Context

{raw_context}

---

## System Status

Fallback Mode Active

Retrieved {len(cleaned_chunks)} document excerpts successfully.
"""