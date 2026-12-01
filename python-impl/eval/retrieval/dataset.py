"""Integrity checks and mandatory human-gold approval before scoring."""

from pathlib import Path

from eval.retrieval.schemas import DatasetManifest, Document, HumanReview, Query
from eval.run import sha256


class GoldReviewRequired(ValueError):
    pass


def load_dataset(folder: Path):
    manifest = DatasetManifest.model_validate_json((folder / "manifest.json").read_text("utf-8"))
    if (
        sha256(folder / "corpus.jsonl") != manifest.corpus_sha256
        or sha256(folder / "queries.jsonl") != manifest.queries_sha256
    ):
        raise ValueError("Frozen dataset integrity mismatch")
    documents = [
        Document.model_validate_json(line)
        for line in (folder / "corpus.jsonl").read_text("utf-8").splitlines()
        if line.strip()
    ]
    queries = [
        Query.model_validate_json(line)
        for line in (folder / "queries.jsonl").read_text("utf-8").splitlines()
        if line.strip()
    ]
    ids = {doc.doc_id for doc in documents}
    if len(ids) != len(documents) or len({q.case_id for q in queries}) != len(queries):
        raise ValueError("Duplicate document/case identity")
    if len(documents) != manifest.corpus_count or len(queries) != manifest.query_count:
        raise ValueError("Dataset counts mismatch")
    if any(set(q.relevant_doc_ids) - ids for q in queries):
        raise ValueError("Unknown gold document ID")
    if any(row.source != manifest.source_type for row in [*documents, *queries]):
        raise ValueError("Source provenance differs from manifest")
    return manifest, documents, queries


def require_human_review(manifest, review_path: Path | None = None):
    # A reviewed manifest alone is insufficient: also require explicit human attestation.
    if manifest.review_status != "fully_reviewed":
        raise GoldReviewRequired(
            "Dataset must be fully_reviewed; summary attestation cannot approve candidate data"
        )
    if review_path is None:
        raise GoldReviewRequired(
            "Human-reviewed gold attestation required; raw diagnostics may run without scoring"
        )
    review = HumanReview.model_validate_json(review_path.read_text("utf-8"))
    for key in ("dataset_version", "corpus_sha256", "queries_sha256"):
        if getattr(review, key) != getattr(manifest, key):
            raise GoldReviewRequired("Human review does not cover these exact dataset files")
    return review


def require_reviewed_dataset(folder: Path, review_path: Path | None = None):
    manifest, _, queries = load_dataset(folder)
    approval = require_human_review(manifest, review_path)
    if any(row.review_status != "reviewed" for row in queries):
        raise GoldReviewRequired("Every query must be reviewed")
    if sha256(folder / "reviews.json") != manifest.reviews_sha256:
        raise GoldReviewRequired("Per-query review record integrity mismatch")
    from eval.retrieval.review import ReviewPacket

    packet = ReviewPacket.model_validate_json((folder / "reviews.json").read_text("utf-8"))
    if (
        packet.reviewer_identifier != manifest.reviewer_identifier
        or packet.review_timestamp != manifest.review_timestamp
        or not packet.corpus_reviewed
    ):
        raise GoldReviewRequired("Reviewer metadata/corpus confirmation mismatch")
    records = {row.case_id: row for row in packet.queries}
    if len(records) != len(packet.queries) or set(records) != {row.case_id for row in queries}:
        raise GoldReviewRequired("Incomplete per-query review records")
    for query in queries:
        reviewed = records[query.case_id]
        if reviewed.review_status != "reviewed" or any(
            getattr(reviewed, key) != getattr(query, key)
            for key in (
                "query",
                "answerable",
                "relevant_doc_ids",
                "category",
                "difficulty",
                "query_type",
                "reviewer_note",
            )
        ):
            raise GoldReviewRequired("Reviewed query differs from recorded human decision")
    if (
        approval.reviewer != manifest.reviewer_identifier
        or approval.reviewed_at != manifest.review_timestamp
    ):
        raise GoldReviewRequired("Summary review differs from per-query reviewer metadata")
    return approval
