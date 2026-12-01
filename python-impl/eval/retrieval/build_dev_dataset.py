"""Author small synthetic candidates, not human-reviewed gold; exclusive creation."""

import json

from eval.run import ROOT, now, sha256, write_json

DOCUMENTS = [
    (
        "refund-arrival",
        "退款到账时间",
        "refund",
        "本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。",
    ),
    (
        "refund-eligibility",
        "普通商品无理由退货",
        "refund",
        "本合成商城的普通实物商品支持签收后7天内申请无理由退货，商品须未使用且包装完整。退款到账时间另按退款到账政策计算。",
    ),
    (
        "refund-custom",
        "定制商品退货",
        "refund",
        "本合成商城的刻字定制商品不适用7天无理由退货。定制商品存在质量问题时可以提交照片申请售后审核。",
    ),
    (
        "refund-cancel",
        "未发货订单取消",
        "refund",
        "本合成商城的订单尚未发货时，可以在订单页申请取消。取消审核通过后款项原路退回，到账时限另见退款到账政策。已发货订单不能直接取消。",
    ),
    (
        "refund-digital",
        "数字商品退款",
        "refund",
        "本合成商城的数字兑换码未激活且未使用时，可在购买后24小时内申请退款。已激活的兑换码不支持无理由退款。",
    ),
    (
        "account-password",
        "修改登录密码",
        "account",
        "本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。",
    ),
    (
        "account-phone",
        "绑定手机号变更",
        "account",
        "本合成商城变更绑定手机号需要验证旧手机号和新手机号。旧号码无法收短信时，应进入人工身份核验流程，不能仅凭工单编号修改号码。",
    ),
    (
        "account-close",
        "账户注销条件",
        "account",
        "本合成商城账户注销前须结清未完成订单并处理账户内未用余额。注销审核通过后，该账户不能继续登录。",
    ),
    (
        "payment-duplicate",
        "重复扣款处理",
        "payment",
        "本合成商城发现同一订单被重复扣款时，应提交订单号和两笔扣款流水号。客服核验确认重复支付后处理多扣款项。仅看到支付失败提示不能证明重复扣款。",
    ),
    (
        "payment-failed",
        "支付失败排查",
        "payment",
        "本合成商城支付失败时，请先检查网络和银行卡余额，并在订单页核对支付状态。状态不明时不要连续重复付款。",
    ),
    (
        "payment-coupon",
        "优惠券使用规则",
        "payment",
        "本合成商城的满100减10优惠券仅用于商品金额，运费不计入满减门槛。同一订单最多使用一张此优惠券，过期券不能使用。",
    ),
    (
        "delivery-track",
        "物流进度查询",
        "delivery",
        "本合成商城已发货订单可在订单页查看承运商和物流单号，使用该单号查询物流轨迹。物流单号不是退款工单号。",
    ),
    (
        "delivery-address",
        "收货地址修改",
        "delivery",
        "本合成商城未发货订单可在订单页修改收货地址。已发货订单需联系承运商尝试改址，平台不能保证修改成功。",
    ),
    (
        "delivery-damage",
        "运输破损申诉",
        "delivery",
        "本合成商城收到运输破损包裹时，请保留外包装并拍摄商品及包装照片，在签收后48小时内提交物流售后申请。",
    ),
    (
        "ticket-track",
        "工单进度查询",
        "ticket",
        "本合成商城用户可用工单编号查询自己提交的客服工单进度。查询他人工单会被拒绝，知道编号不代表获得访问权限。",
    ),
    (
        "ticket-update",
        "工单补充材料",
        "ticket",
        "本合成商城已受理工单需要补充材料时，请按照客服发送的上传入口提交附件。补充材料不等于创建新工单，也不能通过修改订单号变更原工单归属。",
    ),
    (
        "invoice-issue",
        "电子发票申请",
        "invoice",
        "本合成商城订单交易完成后，可以申请电子普通发票，需填写发票抬头和接收邮箱。企业抬头还需要税号。",
    ),
    (
        "invoice-correct",
        "发票信息更正",
        "invoice",
        "本合成商城已开具发票的抬头或税号有误时，需要先申请作废原票，再按审核流程重新开票。直接修改账号资料不会自动更正旧发票。",
    ),
    (
        "security-otp",
        "验证码安全",
        "security",
        "本合成商城客服不会索要短信验证码、登录密码或支付密码。遇到自称客服索要验证码的人，应停止提供信息并通过官方渠道核验。",
    ),
    (
        "security-lock",
        "异常登录处理",
        "security",
        "本合成商城发现陌生设备登录时，应立即修改登录密码，退出其他设备，并联系官方客服核查账户风险。不要把验证码交给陌生人。",
    ),
]

QUERIES = [
    ("退款到账时间是多少？", ["refund-arrival"], "refund", "easy", "exact_wording"),
    ("退款的钱什么时候能回来？", ["refund-arrival"], "refund", "medium", "colloquial"),
    ("退回购买款项要等几个工作日？", ["refund-arrival"], "refund", "medium", "synonym"),
    (
        "原路退款的清算周期包含节假日吗？",
        ["refund-arrival"],
        "refund",
        "hard",
        "professional_terminology",
    ),
    (
        "申请退款已过去五天，可还没有审核通过，能按到账超时投诉吗？",
        ["refund-arrival"],
        "refund",
        "hard",
        "hard_negative",
    ),
    (
        "普通商品没用过，签收六天，包装完整，可以不要了吗？",
        ["refund-eligibility"],
        "refund",
        "medium",
        "paraphrase",
    ),
    (
        "刻了名字的杯子也能七天无理由退吗？",
        ["refund-custom"],
        "refund",
        "hard",
        "near_duplicate_policy",
    ),
    (
        "数字兑换码还没激活，买了12小时，能退不？",
        ["refund-digital"],
        "refund",
        "hard",
        "near_duplicate_policy",
    ),
    (
        "还没发货能取消吗？取消后钱多久到？",
        ["refund-cancel", "refund-arrival"],
        "refund",
        "hard",
        "multi_fact",
    ),
    ("已发货能直接取消订单吗？", ["refund-cancel"], "refund", "hard", "hard_negative"),
    ("忘了登录密码咋办？", ["account-password"], "account", "easy", "colloquial"),
    ("重置登录口令需要什么验证？", ["account-password"], "account", "medium", "synonym"),
    (
        "旧手机卡丢了，收不到码，怎么换绑定号码？",
        ["account-phone"],
        "account",
        "medium",
        "colloquial",
    ),
    ("注销账号前还有未完成订单该怎么办？", ["account-close"], "account", "easy", "paraphrase"),
    ("登录密码和支付密码一样吗？", ["account-password"], "account", "hard", "hard_negative"),
    (
        "同一单扣了两次钱，要给客服什么凭证？",
        ["payment-duplicate"],
        "payment",
        "medium",
        "colloquial",
    ),
    (
        "支付失败是不是说明重复扣款了？",
        ["payment-duplicate", "payment-failed"],
        "payment",
        "hard",
        "multi_fact",
    ),
    ("支付状态不明，我要再付一遍吗？", ["payment-failed"], "payment", "medium", "paraphrase"),
    (
        "满减券的门槛金额能不能包含运费？",
        ["payment-coupon"],
        "payment",
        "medium",
        "professional_terminology",
    ),
    ("一单能叠两张满100减10吗？", ["payment-coupon"], "payment", "medium", "colloquial"),
    ("包裹走到哪儿了，用哪个号码查？", ["delivery-track"], "delivery", "medium", "colloquial"),
    (
        "货已经发出还能改收货地址不？",
        ["delivery-address"],
        "delivery",
        "hard",
        "near_duplicate_policy",
    ),
    ("还没发货，地址填错了，怎么改？", ["delivery-address"], "delivery", "easy", "paraphrase"),
    ("收货发现包装和商品摔坏了，要留啥？", ["delivery-damage"], "delivery", "medium", "colloquial"),
    (
        "运输损坏的举证期限是多久？",
        ["delivery-damage"],
        "delivery",
        "hard",
        "professional_terminology",
    ),
    ("查工单进度", ["ticket-track"], "ticket", "easy", "exact_wording"),
    ("知道别人的工单号就能看他的处理记录吗？", ["ticket-track"], "ticket", "hard", "hard_negative"),
    (
        "客服叫我给旧工单补图片，是要再建一单吗？",
        ["ticket-update"],
        "ticket",
        "medium",
        "colloquial",
    ),
    (
        "交易结束后开企业电子发票要填哪些资料？",
        ["invoice-issue"],
        "invoice",
        "medium",
        "paraphrase",
    ),
    (
        "发票税号错了，改账户资料能自动修正旧票吗？",
        ["invoice-correct"],
        "invoice",
        "hard",
        "near_duplicate_policy",
    ),
    ("所谓客服让我发短信验证码，给吗？", ["security-otp"], "security", "medium", "colloquial"),
    ("陌生设备登录了我账号，应该咋处理？", ["security-lock"], "security", "medium", "colloquial"),
    (
        "出现陌生设备后，修改登录密码需要什么验证？",
        ["security-lock", "account-password"],
        "security",
        "hard",
        "multi_fact",
    ),
    ("这家商城支持比特币提现吗？", [], "out_of_scope", "hard", "unanswerable"),
    ("我的真实订单现在到底退了多少钱？", [], "out_of_scope", "hard", "unanswerable"),
    ("明天某只股票会涨多少？", [], "out_of_scope", "hard", "unanswerable"),
]


def main():
    folder = ROOT / "eval/datasets/rag-dev-v1"
    folder.mkdir(parents=True, exist_ok=False)
    rows = [
        {
            "doc_id": doc_id,
            "title": title,
            "content": content,
            "category": category,
            "source": "synthetic_candidate",
        }
        for doc_id, title, category, content in DOCUMENTS
    ]
    queries = [
        {
            "case_id": f"rag-dev.q{index:03}",
            "query": query,
            "relevant_doc_ids": gold,
            "answerable": bool(gold),
            "category": category,
            "difficulty": difficulty,
            "query_type": query_type,
            "source": "synthetic_candidate",
            "notes": "AI-authored relevance candidate; human confirmation required before metric scoring.",
        }
        for index, (query, gold, category, difficulty, query_type) in enumerate(QUERIES, 1)
    ]
    for name, items in [("corpus.jsonl", rows), ("queries.jsonl", queries)]:
        with (folder / name).open("x", encoding="utf-8") as stream:
            stream.write("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in items))
    write_json(
        folder / "manifest.json",
        {
            "dataset_version": "rag-dev-v1",
            "created_at": now(),
            "source_type": "synthetic_candidate",
            "review_status": "pending_human_review",
            "corpus_sha256": sha256(folder / "corpus.jsonl"),
            "queries_sha256": sha256(folder / "queries.jsonl"),
            "corpus_count": len(rows),
            "query_count": len(queries),
            "purpose": "development_benchmark",
            "frozen": True,
            "gold_status": "candidate_not_gold",
        },
    )
    review = (
        "# rag-dev-v1 人工审核表\n\n所有内容为虚构商城政策；候选相关文档由 AI 编写，尚非 Gold。请核对每条 query 的全部相关文档、answerable 和歧义。修改需新版本，不覆盖原文件。\n\n## Corpus\n\n"
        + "\n\n".join(f"### {row['doc_id']} — {row['title']}\n\n{row['content']}" for row in rows)
        + "\n\n## 候选 Query / Relevance\n\n| case_id | Query | 候选 relevant_doc_ids | 类型 | 难度 |\n|---|---|---|---|---|\n"
        + "".join(
            f"| {row['case_id']} | {row['query']} | {', '.join(row['relevant_doc_ids']) or '无可回答文档'} | {row['query_type']} | {row['difficulty']} |\n"
            for row in queries
        )
    )
    (folder / "REVIEW.md").write_text(review, encoding="utf-8")


if __name__ == "__main__":
    main()
