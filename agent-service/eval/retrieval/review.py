"""Human-editable per-query checklist and exclusive reviewed-version finalization.

This module never decides relevance. Pending defaults are not approvals. The human
must enter decisions/notes/checks; identity is a pseudonym, not personal information.
"""

import argparse
import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from eval.retrieval.dataset import GoldReviewRequired, load_dataset
from eval.retrieval.schemas import Query
from eval.run import now, sha256, write_json


class QueryReview(Query):
    answerability_checked: StrictBool = False
    relevance_completeness_checked: StrictBool = False
    hard_negatives_checked: StrictBool = False
    corpus_scope_checked: StrictBool = False
    classification_checked: StrictBool = False
    focus_note: str = ""

    @model_validator(mode="after")
    def checked_if_reviewed(self):
        if self.review_status == "reviewed" and not all(
            (
                self.answerability_checked,
                self.relevance_completeness_checked,
                self.hard_negatives_checked,
                self.corpus_scope_checked,
                self.classification_checked,
            )
        ):
            raise ValueError("Reviewed rows require all five human checklist confirmations")
        return self


class ReviewPacket(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    dataset_version: str
    corpus_sha256: str
    queries_sha256: str
    reviewer_type: Literal["human"]
    reviewer_identifier: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    review_timestamp: str | None = None
    corpus_reviewed: StrictBool = False
    queries: list[QueryReview]


def prepare_review(dataset: Path, output: Path):
    manifest, docs, queries = load_dataset(dataset)
    output.mkdir(parents=True, exist_ok=False)
    rows = [QueryReview.model_validate(query.model_dump()) for query in queries]
    for row in rows:
        if row.case_id == "rag-dev.q005":
            row.focus_note = "人工审核重点：投诉措辞可能超出退款计时文档支持范围。请人工确认或修改 query/answerable/relevant_doc_ids；程序不会决定 Gold。"
    packet = ReviewPacket(
        dataset_version=manifest.dataset_version,
        corpus_sha256=manifest.corpus_sha256,
        queries_sha256=manifest.queries_sha256,
        reviewer_type="human",
        queries=rows,
    )
    write_json(output / "review.json", packet.model_dump())
    doc_map = {doc.doc_id: doc for doc in docs}
    lines = [
        "# 逐条人工 Gold 审核",
        "",
        "review.json 是待填写工作文件，不是已完成的审批。所有状态为 pending；原始 Dataset 不改。",
        "",
        "使用 reviewer-01 等非个人信息标识，填写实际 review_timestamp，并确认 corpus_reviewed。每条 query 必须明确填写 reviewer_note，逐项确认五项检查，最后将 review_status 改为 reviewed 或 rejected。任何 pending/rejected 都不能发布 fully_reviewed Dataset。",
        "",
        "五项检查：answerability；relevant_doc_ids 完整性；hard negative 混淆；corpus 支持范围；category/difficulty/query_type 合理性。人工修改字段会被原样复制到新版本，程序不推断 Gold。",
        "",
        "## 完整 Corpus",
        "",
    ]
    lines += [f"### {doc.doc_id} / {doc.title}\n\n{doc.content}\n" for doc in docs]
    for row in rows:
        lines += [
            f"## {row.case_id}",
            "",
            f"Query：{row.query}",
            f"候选 answerable：{row.answerable}；候选 relevant_doc_ids：{row.relevant_doc_ids}",
            f"分类：{row.category} / {row.difficulty} / {row.query_type}",
            f"审核状态：{row.review_status}；reviewer_note：待人工填写",
            "",
            "- [ ] answerable 正确",
            "- [ ] relevant_doc_ids 完整",
            "- [ ] 已检查 hard negative",
            "- [ ] query 没有超出 corpus 支持范围",
            "- [ ] category / difficulty / query_type 合理",
            "",
        ]
        if row.focus_note:
            lines += [f"**{row.focus_note}**", ""]
        lines += [
            f"候选证据 {identifier}：{doc_map[identifier].content}"
            for identifier in row.relevant_doc_ids
        ]
        lines += [""]
    (output / "CHECKLIST.md").write_text("\n".join(lines), encoding="utf-8")


def validated_packet(dataset: Path, packet_path: Path):
    manifest, documents, queries = load_dataset(dataset)
    packet = ReviewPacket.model_validate_json(packet_path.read_text("utf-8"))
    for key in ("dataset_version", "corpus_sha256", "queries_sha256"):
        if getattr(packet, key) != getattr(manifest, key):
            raise GoldReviewRequired("Review packet is bound to different dataset bytes")
    ids = [row.case_id for row in packet.queries]
    if len(set(ids)) != len(ids) or set(ids) != {row.case_id for row in queries}:
        raise GoldReviewRequired("Every original query requires exactly one review")
    if not packet.corpus_reviewed or not packet.reviewer_identifier or not packet.review_timestamp:
        raise GoldReviewRequired(
            "Corpus confirmation, pseudonymous reviewer and timestamp required"
        )
    from datetime import datetime

    timestamp = datetime.fromisoformat(packet.review_timestamp.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise GoldReviewRequired("Review timestamp must include timezone")
    if any(row.review_status != "reviewed" for row in packet.queries):
        raise GoldReviewRequired("Pending/rejected queries prevent fully_reviewed finalization")
    document_ids = {doc.doc_id for doc in documents}
    if any(set(row.relevant_doc_ids) - document_ids for row in packet.queries):
        raise GoldReviewRequired("Reviewed gold contains unknown document IDs")
    return manifest, documents, packet


def finalize_review(dataset: Path, packet_path: Path, output: Path):
    original, documents, packet = validated_packet(dataset, packet_path)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", output.name):
        raise ValueError("Invalid new dataset version")
    output.mkdir(parents=True, exist_ok=False)
    for name, rows in [
        (
            "corpus.jsonl",
            [{**doc.model_dump(), "source": "synthetic_reviewed"} for doc in documents],
        ),
        (
            "queries.jsonl",
            [
                {
                    **Query.model_validate(
                        {
                            key: value
                            for key, value in row.model_dump().items()
                            if key in Query.model_fields
                        }
                    ).model_dump(),
                    "source": "synthetic_reviewed",
                }
                for row in packet.queries
            ],
        ),
    ]:
        with (output / name).open("x", encoding="utf-8") as stream:
            stream.write("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    (output / "reviews.json").write_bytes(packet_path.read_bytes())
    manifest = {
        **original.model_dump(),
        "dataset_version": output.name,
        "created_at": now(),
        "source_type": "synthetic_reviewed",
        "review_status": "fully_reviewed",
        "gold_status": "human_reviewed_gold",
        "corpus_sha256": sha256(output / "corpus.jsonl"),
        "queries_sha256": sha256(output / "queries.jsonl"),
        "review_timestamp": packet.review_timestamp,
        "reviewer_identifier": packet.reviewer_identifier,
        "reviews_sha256": sha256(output / "reviews.json"),
    }
    write_json(output / "manifest.json", manifest)
    write_json(
        output / "human_review.json",
        {
            "reviewer_type": "human",
            "reviewer": packet.reviewer_identifier,
            "status": "approved",
            "reviewed_at": packet.review_timestamp,
            "dataset_version": output.name,
            "corpus_sha256": manifest["corpus_sha256"],
            "queries_sha256": manifest["queries_sha256"],
        },
    )
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--finalize",
        type=Path,
        help="Human-completed review.json; otherwise prepare pending checklist",
    )
    args = parser.parse_args()
    if args.finalize:
        finalize_review(args.dataset, args.finalize, args.output)
    else:
        prepare_review(args.dataset, args.output)


if __name__ == "__main__":
    main()
