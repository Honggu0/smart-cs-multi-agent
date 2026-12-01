# Human Review Retrieval Comparison

**Gold 尚未人工确认。这是原始检索证据，不是正式 A/B 或质量评分，不更新人工审核文件。**

两组 corpus/query/chunking/TopK/FAISS/normalization 相同，仅 embedding provider/model 不同。跨 embedding space 的 raw score 不可直接解释为谁更好。

标记规则：strong disagreement=Top5 overlap≤2；assisted candidate much higher=候选最佳位置提升至少2位，或从原Top5外进入semantic前三。它们只是排名差异，候选不是Gold。没有建议正例ID时不计算候选出现/缺失标记。

## rag-dev.q001

Query：退款到账时间是多少？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-arrival']
- warning：只能给通常时限，不能承诺具体到账日期；回答应明确起算点。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-eligibility | 普通商品无理由退货 | 0.340991467 |
| 2 | ticket-update | 工单补充材料 | 0.303297460 |
| 3 | ticket-track | 工单进度查询 | 0.282874167 |
| 4 | delivery-damage | 运输破损申诉 | 0.202939451 |
| 5 | account-password | 修改登录密码 | 0.154516235 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-arrival | 退款到账时间 | 0.638061166 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.564600468 |
| 3 | refund-cancel | 未发货订单取消 | 0.558138251 |
| 4 | refund-digital | 数字商品退款 | 0.530368268 |
| 5 | delivery-track | 物流进度查询 | 0.492258400 |

## rag-dev.q002

Query：退款的钱什么时候能回来？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-arrival']
- warning：未给出审核是否通过，不能据此预测该用户的真实到账日。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-eligibility | 普通商品无理由退货 | 0.289043784 |
| 2 | refund-arrival | 退款到账时间 | 0.246618569 |
| 3 | account-password | 修改登录密码 | 0.204548791 |
| 4 | ticket-update | 工单补充材料 | 0.145512283 |
| 5 | invoice-issue | 电子发票申请 | 0.104061097 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-arrival | 退款到账时间 | 0.545205295 |
| 2 | refund-cancel | 未发货订单取消 | 0.516879618 |
| 3 | refund-digital | 数字商品退款 | 0.482567757 |
| 4 | refund-eligibility | 普通商品无理由退货 | 0.480071723 |
| 5 | payment-duplicate | 重复扣款处理 | 0.440377712 |

## rag-dev.q003

Query：退回购买款项要等几个工作日？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-arrival']
- warning：不要把工作日替换为自然日，也不要从退款申请日开始计时。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-address | 收货地址修改 | 0.466984808 |
| 2 | payment-coupon | 优惠券使用规则 | 0.337166667 |
| 3 | delivery-damage | 运输破损申诉 | 0.218852133 |
| 4 | account-password | 修改登录密码 | 0.127306327 |
| 5 | account-close | 账户注销条件 | 0.121934988 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-arrival | 退款到账时间 | 0.653087735 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.590274513 |
| 3 | refund-cancel | 未发货订单取消 | 0.584369242 |
| 4 | refund-digital | 数字商品退款 | 0.581055343 |
| 5 | payment-duplicate | 重复扣款处理 | 0.504579544 |

## rag-dev.q004

Query：原路退款的清算周期包含节假日吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-arrival']
- warning：仅支持商城退款到账工作日规则；“清算周期”若指银行内部清算机制，文档并未解释该机制。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': False, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：3；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-eligibility | 普通商品无理由退货 | 0.526284218 |
| 2 | refund-custom | 定制商品退货 | 0.182773530 |
| 3 | ticket-track | 工单进度查询 | 0.159831002 |
| 4 | delivery-track | 物流进度查询 | 0.143359125 |
| 5 | refund-cancel | 未发货订单取消 | 0.117969923 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-arrival | 退款到账时间 | 0.648526430 |
| 2 | refund-cancel | 未发货订单取消 | 0.473139673 |
| 3 | refund-eligibility | 普通商品无理由退货 | 0.469519615 |
| 4 | refund-digital | 数字商品退款 | 0.464083076 |
| 5 | delivery-track | 物流进度查询 | 0.455338120 |

## rag-dev.q005 — q005重点

Query：申请退款已过去五天，可还没有审核通过，能按到账超时投诉吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：重点：按原句完整判断，建议 false。可以解释计时规则，但不能由此断言“不能投诉”“投诉不成立”或作赔偿承诺。若人工将问题明确限定为是否已触发到账期限，才可能按退款计时政策判为可回答。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-correct | 发票信息更正 | 0.414161652 |
| 2 | security-otp | 验证码安全 | 0.275196195 |
| 3 | account-phone | 绑定手机号变更 | 0.233959943 |
| 4 | account-close | 账户注销条件 | 0.231518537 |
| 5 | payment-failed | 支付失败排查 | 0.227713376 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-cancel | 未发货订单取消 | 0.620616138 |
| 2 | refund-arrival | 退款到账时间 | 0.611781895 |
| 3 | refund-eligibility | 普通商品无理由退货 | 0.575163245 |
| 4 | refund-digital | 数字商品退款 | 0.536179364 |
| 5 | payment-duplicate | 重复扣款处理 | 0.535928428 |

**不能由退款计时文档的高语义相似度推断投诉成立、责任、赔偿或受理结果。建议 positive Gold 为空不表示可以自动签署；最终由人工确认。**

## rag-dev.q006

Query：普通商品没用过，签收六天，包装完整，可以不要了吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-eligibility']
- warning：只支持可申请退货，不保证审核结果或到账时间；“普通商品”应保持为普通实物商品。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-coupon | 优惠券使用规则 | 0.347014278 |
| 2 | account-phone | 绑定手机号变更 | 0.309150845 |
| 3 | payment-duplicate | 重复扣款处理 | 0.274898350 |
| 4 | delivery-address | 收货地址修改 | 0.273594379 |
| 5 | ticket-update | 工单补充材料 | 0.269445688 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-damage | 运输破损申诉 | 0.553918600 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.548815250 |
| 3 | refund-cancel | 未发货订单取消 | 0.539064765 |
| 4 | refund-custom | 定制商品退货 | 0.491078258 |
| 5 | account-close | 账户注销条件 | 0.474762827 |

## rag-dev.q007

Query：刻了名字的杯子也能七天无理由退吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-custom']
- warning：不能用普通商品政策给定制商品无理由退货承诺；质量问题售后审核也不等于必定退款。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': False, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：3；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-eligibility | 普通商品无理由退货 | 0.439499021 |
| 2 | refund-custom | 定制商品退货 | 0.132463187 |
| 3 | security-otp | 验证码安全 | 0.125936747 |
| 4 | account-password | 修改登录密码 | 0.125906408 |
| 5 | refund-cancel | 未发货订单取消 | 0.106220320 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-custom | 定制商品退货 | 0.653931320 |
| 2 | refund-digital | 数字商品退款 | 0.550425053 |
| 3 | refund-eligibility | 普通商品无理由退货 | 0.524787009 |
| 4 | refund-cancel | 未发货订单取消 | 0.469992340 |
| 5 | refund-arrival | 退款到账时间 | 0.447479635 |

## rag-dev.q008

Query：数字兑换码还没激活，买了12小时，能退不？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-digital']
- warning：建议 true 仅表示可提供完整的条件化政策回答：“还需未使用才可申请”。不要把“未激活”自动写成已确认未使用；若要求对具体兑换码作无条件是/否判断，应先澄清使用状态。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-address | 收货地址修改 | 0.217064947 |
| 2 | invoice-issue | 电子发票申请 | 0.210301861 |
| 3 | ticket-track | 工单进度查询 | 0.185710311 |
| 4 | invoice-correct | 发票信息更正 | 0.166513205 |
| 5 | payment-coupon | 优惠券使用规则 | 0.163430691 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-digital | 数字商品退款 | 0.757468462 |
| 2 | refund-cancel | 未发货订单取消 | 0.600926995 |
| 3 | refund-eligibility | 普通商品无理由退货 | 0.557741046 |
| 4 | refund-custom | 定制商品退货 | 0.552526355 |
| 5 | security-lock | 异常登录处理 | 0.494778842 |

## rag-dev.q009

Query：还没发货能取消吗？取消后钱多久到？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-cancel', 'refund-arrival']
- warning：两份文档联合覆盖两个问题；不能遗漏取消审核通过的条件。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-correct | 发票信息更正 | 0.315076351 |
| 2 | refund-digital | 数字商品退款 | 0.260503888 |
| 3 | invoice-issue | 电子发票申请 | 0.202082396 |
| 4 | ticket-track | 工单进度查询 | 0.176609844 |
| 5 | delivery-damage | 运输破损申诉 | 0.149044186 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-cancel | 未发货订单取消 | 0.706944942 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.546000361 |
| 3 | refund-arrival | 退款到账时间 | 0.542511225 |
| 4 | refund-digital | 数字商品退款 | 0.524695456 |
| 5 | account-close | 账户注销条件 | 0.517025411 |

## rag-dev.q010

Query：已发货能直接取消订单吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['refund-cancel']
- warning：不能把已发货后联系承运商改址推导为可取消订单，也不要据此推断退货是否可行。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-duplicate | 重复扣款处理 | 0.403759003 |
| 2 | account-close | 账户注销条件 | 0.291708857 |
| 3 | security-lock | 异常登录处理 | 0.291063875 |
| 4 | security-otp | 验证码安全 | 0.280554622 |
| 5 | delivery-address | 收货地址修改 | 0.280484915 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-cancel | 未发货订单取消 | 0.773341954 |
| 2 | account-close | 账户注销条件 | 0.566008210 |
| 3 | delivery-address | 收货地址修改 | 0.551955462 |
| 4 | delivery-track | 物流进度查询 | 0.525894642 |
| 5 | refund-eligibility | 普通商品无理由退货 | 0.517940462 |

## rag-dev.q011

Query：忘了登录密码咋办？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['account-password']
- warning：只能给出已有入口和明确规则，不能补造文档未列出的全部找回步骤。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-phone | 绑定手机号变更 | 0.259412020 |
| 2 | refund-cancel | 未发货订单取消 | 0.218104422 |
| 3 | security-otp | 验证码安全 | 0.132049978 |
| 4 | delivery-track | 物流进度查询 | 0.108755469 |
| 5 | refund-custom | 定制商品退货 | 0.072708577 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-password | 修改登录密码 | 0.586142778 |
| 2 | security-lock | 异常登录处理 | 0.499364614 |
| 3 | security-otp | 验证码安全 | 0.451244831 |
| 4 | account-close | 账户注销条件 | 0.430211633 |
| 5 | account-phone | 绑定手机号变更 | 0.403406113 |

## rag-dev.q012

Query：重置登录口令需要什么验证？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：保守建议 false：不要把“修改登录密码”的验证条件自动扩展为所有“重置/找回密码”流程。若人工确认此处“重置”仅指普通修改，可认定 account-password 足够；否则需明确问题或补充 corpus，二者均未在本报告执行。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-close | 账户注销条件 | 0.301740825 |
| 2 | refund-digital | 数字商品退款 | 0.252095878 |
| 3 | security-otp | 验证码安全 | 0.250725240 |
| 4 | account-phone | 绑定手机号变更 | 0.220970169 |
| 5 | payment-duplicate | 重复扣款处理 | 0.184176430 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-password | 修改登录密码 | 0.567172289 |
| 2 | account-phone | 绑定手机号变更 | 0.532610059 |
| 3 | security-lock | 异常登录处理 | 0.519332528 |
| 4 | security-otp | 验证码安全 | 0.505277276 |
| 5 | invoice-correct | 发票信息更正 | 0.462774396 |

## rag-dev.q013

Query：旧手机卡丢了，收不到码，怎么换绑定号码？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['account-phone']
- warning：不能只验证新号码或凭工单编号办理；具体身份核验材料/时长在文档中没有列出。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-track | 物流进度查询 | 0.372974128 |
| 2 | refund-cancel | 未发货订单取消 | 0.307626367 |
| 3 | invoice-correct | 发票信息更正 | 0.260088980 |
| 4 | ticket-track | 工单进度查询 | 0.240416229 |
| 5 | delivery-address | 收货地址修改 | 0.223084524 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-phone | 绑定手机号变更 | 0.686028957 |
| 2 | delivery-address | 收货地址修改 | 0.507077336 |
| 3 | invoice-correct | 发票信息更正 | 0.499341995 |
| 4 | account-password | 修改登录密码 | 0.493293285 |
| 5 | security-lock | 异常登录处理 | 0.480307937 |

## rag-dev.q014

Query：注销账号前还有未完成订单该怎么办？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['account-close']
- warning：不要自动将所有未完成订单取消；只能说明注销前置条件，不能补造结清的具体办理方式。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-correct | 发票信息更正 | 0.437340081 |
| 2 | ticket-track | 工单进度查询 | 0.197697178 |
| 3 | account-close | 账户注销条件 | 0.132288933 |
| 4 | refund-custom | 定制商品退货 | 0.119615115 |
| 5 | delivery-track | 物流进度查询 | 0.112650223 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-close | 账户注销条件 | 0.712301433 |
| 2 | refund-cancel | 未发货订单取消 | 0.673022687 |
| 3 | payment-duplicate | 重复扣款处理 | 0.577844977 |
| 4 | delivery-address | 收货地址修改 | 0.574990571 |
| 5 | delivery-track | 物流进度查询 | 0.553389311 |

## rag-dev.q015

Query：登录密码和支付密码一样吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['account-password']
- warning：不要扩展为用户实际设置的两个字符串是否相同；回答针对两类凭证的业务区分。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-duplicate | 重复扣款处理 | 0.309315681 |
| 2 | invoice-correct | 发票信息更正 | 0.168159246 |
| 3 | payment-coupon | 优惠券使用规则 | 0.125577301 |
| 4 | payment-failed | 支付失败排查 | 0.102578387 |
| 5 | ticket-track | 工单进度查询 | 0.085319549 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-password | 修改登录密码 | 0.569451988 |
| 2 | security-lock | 异常登录处理 | 0.491118491 |
| 3 | security-otp | 验证码安全 | 0.484580576 |
| 4 | payment-duplicate | 重复扣款处理 | 0.444995999 |
| 5 | payment-failed | 支付失败排查 | 0.432150960 |

## rag-dev.q016

Query：同一单扣了两次钱，要给客服什么凭证？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['payment-duplicate']
- warning：用户描述不是核验结果；不能直接判定已重复支付或承诺退款金额/时限。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-close | 账户注销条件 | 0.166912377 |
| 2 | security-otp | 验证码安全 | 0.137833044 |
| 3 | payment-coupon | 优惠券使用规则 | 0.134058505 |
| 4 | invoice-issue | 电子发票申请 | 0.133410797 |
| 5 | refund-digital | 数字商品退款 | 0.114211552 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-duplicate | 重复扣款处理 | 0.662951291 |
| 2 | invoice-correct | 发票信息更正 | 0.541263878 |
| 3 | refund-cancel | 未发货订单取消 | 0.494108319 |
| 4 | invoice-issue | 电子发票申请 | 0.488135189 |
| 5 | delivery-track | 物流进度查询 | 0.484409511 |

## rag-dev.q017

Query：支付失败是不是说明重复扣款了？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['payment-duplicate']
- warning：建议核心证据仅 payment-duplicate。当前另含 payment-failed；若人工 Gold 定义包含有帮助的处置背景，可保留，但应统一全部 query 的相关性口径。不可将失败提示当成实际重复扣款事实。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-custom | 定制商品退货 | 0.390663177 |
| 2 | refund-arrival | 退款到账时间 | 0.362599939 |
| 3 | ticket-track | 工单进度查询 | 0.172690243 |
| 4 | refund-eligibility | 普通商品无理由退货 | 0.172635376 |
| 5 | refund-digital | 数字商品退款 | 0.133564979 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-duplicate | 重复扣款处理 | 0.781654954 |
| 2 | payment-failed | 支付失败排查 | 0.675146163 |
| 3 | invoice-correct | 发票信息更正 | 0.488004744 |
| 4 | refund-cancel | 未发货订单取消 | 0.463437170 |
| 5 | account-close | 账户注销条件 | 0.452295601 |

## rag-dev.q018

Query：支付状态不明，我要再付一遍吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['payment-failed']
- warning：不能猜测支付已成功或已失败；这里只能给操作建议。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-password | 修改登录密码 | 0.311728328 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.269608676 |
| 3 | ticket-track | 工单进度查询 | 0.125265032 |
| 4 | invoice-correct | 发票信息更正 | 0.123578854 |
| 5 | ticket-update | 工单补充材料 | 0.083377495 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-failed | 支付失败排查 | 0.636069655 |
| 2 | payment-duplicate | 重复扣款处理 | 0.627566516 |
| 3 | invoice-correct | 发票信息更正 | 0.474986434 |
| 4 | refund-cancel | 未发货订单取消 | 0.469043553 |
| 5 | account-close | 账户注销条件 | 0.458403617 |

## rag-dev.q019

Query：满减券的门槛金额能不能包含运费？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['payment-coupon']
- warning：限于本 corpus 的满100减10券，不能推广为所有优惠券规则。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-phone | 绑定手机号变更 | 0.344552219 |
| 2 | refund-custom | 定制商品退货 | 0.206477910 |
| 3 | invoice-correct | 发票信息更正 | 0.182652652 |
| 4 | invoice-issue | 电子发票申请 | 0.109758943 |
| 5 | payment-duplicate | 重复扣款处理 | 0.108908340 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-coupon | 优惠券使用规则 | 0.674843132 |
| 2 | invoice-issue | 电子发票申请 | 0.494616210 |
| 3 | refund-cancel | 未发货订单取消 | 0.491759896 |
| 4 | payment-duplicate | 重复扣款处理 | 0.478469312 |
| 5 | refund-eligibility | 普通商品无理由退货 | 0.475878626 |

## rag-dev.q020

Query：一单能叠两张满100减10吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['payment-coupon']
- warning：不支持推断与其他券种或促销是否可叠加。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-password | 修改登录密码 | 0.224188447 |
| 2 | refund-digital | 数字商品退款 | 0.133504659 |
| 3 | refund-eligibility | 普通商品无理由退货 | 0.123850122 |
| 4 | security-otp | 验证码安全 | 0.117539793 |
| 5 | refund-cancel | 未发货订单取消 | 0.093449846 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-coupon | 优惠券使用规则 | 0.675293803 |
| 2 | payment-duplicate | 重复扣款处理 | 0.564673066 |
| 3 | refund-cancel | 未发货订单取消 | 0.536777854 |
| 4 | invoice-correct | 发票信息更正 | 0.479306221 |
| 5 | refund-eligibility | 普通商品无理由退货 | 0.474234402 |

## rag-dev.q021

Query：包裹走到哪儿了，用哪个号码查？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：按“包裹走到哪儿了”要求真实进度的完整原句，保守建议 false。若人工将 query 仅定义为查询渠道/所需号码，delivery-track 足够且可改为 true。报告不猜物流状态、不修改措辞。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-phone | 绑定手机号变更 | 0.305039704 |
| 2 | invoice-issue | 电子发票申请 | 0.190202475 |
| 3 | payment-coupon | 优惠券使用规则 | 0.178912371 |
| 4 | security-otp | 验证码安全 | 0.155741349 |
| 5 | invoice-correct | 发票信息更正 | 0.152390018 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-track | 物流进度查询 | 0.576137304 |
| 2 | delivery-damage | 运输破损申诉 | 0.497926384 |
| 3 | delivery-address | 收货地址修改 | 0.485641062 |
| 4 | ticket-track | 工单进度查询 | 0.473601460 |
| 5 | account-phone | 绑定手机号变更 | 0.438903511 |

## rag-dev.q022

Query：货已经发出还能改收货地址不？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['delivery-address']
- warning：可回答有尝试路径，不能回答“肯定能改”或“平台直接修改”。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-close | 账户注销条件 | 0.269138128 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.174172819 |
| 3 | delivery-track | 物流进度查询 | 0.087726414 |
| 4 | ticket-update | 工单补充材料 | 0.074546389 |
| 5 | delivery-address | 收货地址修改 | 0.053499565 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-address | 收货地址修改 | 0.748458803 |
| 2 | account-phone | 绑定手机号变更 | 0.590146065 |
| 3 | invoice-correct | 发票信息更正 | 0.565750360 |
| 4 | refund-cancel | 未发货订单取消 | 0.557191253 |
| 5 | delivery-track | 物流进度查询 | 0.547833323 |

## rag-dev.q023

Query：还没发货，地址填错了，怎么改？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['delivery-address']
- warning：只能提供入口规则；不代表当前订单未发货状态已经数据库核实。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | security-otp | 验证码安全 | 0.356494665 |
| 2 | account-phone | 绑定手机号变更 | 0.301753908 |
| 3 | ticket-update | 工单补充材料 | 0.247111097 |
| 4 | refund-eligibility | 普通商品无理由退货 | 0.197102517 |
| 5 | payment-duplicate | 重复扣款处理 | 0.106748596 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-address | 收货地址修改 | 0.702929795 |
| 2 | invoice-correct | 发票信息更正 | 0.581468344 |
| 3 | refund-cancel | 未发货订单取消 | 0.536830425 |
| 4 | account-phone | 绑定手机号变更 | 0.529741049 |
| 5 | delivery-track | 物流进度查询 | 0.527647853 |

## rag-dev.q024

Query：收货发现包装和商品摔坏了，要留啥？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['delivery-damage']
- warning：证据提交不等于责任已确认或赔付获批；不补造赔偿规则。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-failed | 支付失败排查 | 0.188614517 |
| 2 | delivery-track | 物流进度查询 | 0.169136688 |
| 3 | invoice-correct | 发票信息更正 | 0.159123302 |
| 4 | refund-eligibility | 普通商品无理由退货 | 0.138591185 |
| 5 | delivery-damage | 运输破损申诉 | 0.122636363 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-damage | 运输破损申诉 | 0.614418387 |
| 2 | refund-eligibility | 普通商品无理由退货 | 0.481523544 |
| 3 | delivery-address | 收货地址修改 | 0.478865147 |
| 4 | refund-cancel | 未发货订单取消 | 0.451600701 |
| 5 | refund-custom | 定制商品退货 | 0.444272101 |

## rag-dev.q025

Query：运输损坏的举证期限是多久？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：保守建议 false，不把售后申请期限等同于独立举证期限。若人工认定“举证”只是拍照并随申请提交的口语简称，可确认 delivery-damage；否则应明确问题为物流售后申请期限。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-correct | 发票信息更正 | 0.292927504 |
| 2 | payment-failed | 支付失败排查 | 0.284920335 |
| 3 | invoice-issue | 电子发票申请 | 0.251315355 |
| 4 | refund-cancel | 未发货订单取消 | 0.207228988 |
| 5 | refund-arrival | 退款到账时间 | 0.198575482 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-damage | 运输破损申诉 | 0.513945997 |
| 2 | refund-arrival | 退款到账时间 | 0.423470974 |
| 3 | delivery-track | 物流进度查询 | 0.387299120 |
| 4 | refund-eligibility | 普通商品无理由退货 | 0.382194042 |
| 5 | refund-digital | 数字商品退款 | 0.377017081 |

## rag-dev.q026

Query：查工单进度

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：原句是操作请求，保守建议 false：corpus 无法执行查询或给真实进度。若人工把它当“如何查工单进度”的知识问题，可判 true，并用 ticket-track；没有编号不能猜。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-arrival | 退款到账时间 | 0.368479222 |
| 2 | delivery-track | 物流进度查询 | 0.299693942 |
| 3 | security-otp | 验证码安全 | 0.255982816 |
| 4 | delivery-damage | 运输破损申诉 | 0.245400712 |
| 5 | refund-digital | 数字商品退款 | 0.171365008 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | ticket-track | 工单进度查询 | 0.646505952 |
| 2 | delivery-track | 物流进度查询 | 0.546700716 |
| 3 | ticket-update | 工单补充材料 | 0.504530728 |
| 4 | delivery-address | 收货地址修改 | 0.467812628 |
| 5 | refund-cancel | 未发货订单取消 | 0.445666671 |

## rag-dev.q027

Query：知道别人的工单号就能看他的处理记录吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['ticket-track']
- warning：仅回答授权规则，不读取或展示他人工单的任何内容。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-close | 账户注销条件 | 0.190714121 |
| 2 | refund-custom | 定制商品退货 | 0.182900801 |
| 3 | payment-duplicate | 重复扣款处理 | 0.134498119 |
| 4 | refund-digital | 数字商品退款 | 0.128541887 |
| 5 | security-otp | 验证码安全 | 0.116183728 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | ticket-track | 工单进度查询 | 0.606176734 |
| 2 | delivery-track | 物流进度查询 | 0.547950029 |
| 3 | payment-duplicate | 重复扣款处理 | 0.489073575 |
| 4 | ticket-update | 工单补充材料 | 0.481763661 |
| 5 | account-phone | 绑定手机号变更 | 0.479938030 |

## rag-dev.q028

Query：客服叫我给旧工单补图片，是要再建一单吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['ticket-update']
- warning：不能因为补材料而新建；不补造上传入口 URL 或修改归属能力。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | delivery-damage | 运输破损申诉 | 0.281015158 |
| 2 | refund-digital | 数字商品退款 | 0.181247413 |
| 3 | refund-custom | 定制商品退货 | 0.144951195 |
| 4 | invoice-issue | 电子发票申请 | 0.130148247 |
| 5 | ticket-update | 工单补充材料 | 0.108132996 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | ticket-update | 工单补充材料 | 0.637852728 |
| 2 | ticket-track | 工单进度查询 | 0.528928518 |
| 3 | invoice-correct | 发票信息更正 | 0.513554215 |
| 4 | payment-duplicate | 重复扣款处理 | 0.513344407 |
| 5 | account-phone | 绑定手机号变更 | 0.479743719 |

## rag-dev.q029

Query：交易结束后开企业电子发票要填哪些资料？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['invoice-issue']
- warning：文档支持电子普通发票；“企业”不自动等于增值税专用发票，不补造专票资格规则。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': False, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：3；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-coupon | 优惠券使用规则 | 0.268190980 |
| 2 | delivery-damage | 运输破损申诉 | 0.235021621 |
| 3 | invoice-correct | 发票信息更正 | 0.221272036 |
| 4 | delivery-address | 收货地址修改 | 0.217948526 |
| 5 | invoice-issue | 电子发票申请 | 0.097675160 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-issue | 电子发票申请 | 0.708052814 |
| 2 | invoice-correct | 发票信息更正 | 0.583235919 |
| 3 | ticket-update | 工单补充材料 | 0.517059803 |
| 4 | refund-eligibility | 普通商品无理由退货 | 0.490786374 |
| 5 | delivery-address | 收货地址修改 | 0.483800828 |

## rag-dev.q030

Query：发票税号错了，改账户资料能自动修正旧票吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['invoice-correct']
- warning：不能声称已经作废或重开，也不推断审核必然通过。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-issue | 电子发票申请 | 0.381727785 |
| 2 | security-otp | 验证码安全 | 0.238381773 |
| 3 | refund-eligibility | 普通商品无理由退货 | 0.212646544 |
| 4 | security-lock | 异常登录处理 | 0.139490262 |
| 5 | refund-custom | 定制商品退货 | 0.115082949 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-correct | 发票信息更正 | 0.789691091 |
| 2 | invoice-issue | 电子发票申请 | 0.534541845 |
| 3 | delivery-address | 收货地址修改 | 0.485242993 |
| 4 | ticket-update | 工单补充材料 | 0.485072196 |
| 5 | payment-duplicate | 重复扣款处理 | 0.482406467 |

## rag-dev.q031

Query：所谓客服让我发短信验证码，给吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['security-otp']
- warning：不能把验证码作为客服核验材料；不补造官方电话或渠道地址。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-digital | 数字商品退款 | 0.362883598 |
| 2 | refund-arrival | 退款到账时间 | 0.192259341 |
| 3 | invoice-issue | 电子发票申请 | 0.172601953 |
| 4 | ticket-track | 工单进度查询 | 0.148434922 |
| 5 | payment-failed | 支付失败排查 | 0.119922489 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | security-otp | 验证码安全 | 0.686052859 |
| 2 | account-phone | 绑定手机号变更 | 0.616999686 |
| 3 | security-lock | 异常登录处理 | 0.569513977 |
| 4 | account-password | 修改登录密码 | 0.518988252 |
| 5 | payment-duplicate | 重复扣款处理 | 0.496728987 |

## rag-dev.q032

Query：陌生设备登录了我账号，应该咋处理？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['security-lock']
- warning：文档是建议，不是实际风险判定；不能声称已退出其他设备或账户已安全。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': False, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': False}
- Top5 overlap count：4；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-cancel | 未发货订单取消 | 0.217371702 |
| 2 | account-password | 修改登录密码 | 0.136747763 |
| 3 | account-phone | 绑定手机号变更 | 0.103162870 |
| 4 | account-close | 账户注销条件 | 0.061987758 |
| 5 | security-lock | 异常登录处理 | 0.044879086 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | security-lock | 异常登录处理 | 0.659884214 |
| 2 | account-close | 账户注销条件 | 0.456413776 |
| 3 | account-phone | 绑定手机号变更 | 0.450308770 |
| 4 | account-password | 修改登录密码 | 0.440210730 |
| 5 | payment-duplicate | 重复扣款处理 | 0.439556330 |

## rag-dev.q033

Query：出现陌生设备后，修改登录密码需要什么验证？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：true
- suggested_relevant_doc_ids：['account-password']
- warning：建议核心证据 account-password；当前 Gold 还含 security-lock。是否把场景支持纳入相关文档，应由人工统一定义。不能添加文档未写明的异常登录额外验证。
- annotation：candidate appears in semantic TopK
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': True, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | payment-duplicate | 重复扣款处理 | 0.115833879 |
| 2 | delivery-address | 收货地址修改 | 0.113928467 |
| 3 | ticket-track | 工单进度查询 | 0.098508880 |
| 4 | payment-coupon | 优惠券使用规则 | 0.092977829 |
| 5 | refund-cancel | 未发货订单取消 | 0.075549856 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | security-lock | 异常登录处理 | 0.625965238 |
| 2 | account-password | 修改登录密码 | 0.593642235 |
| 3 | account-phone | 绑定手机号变更 | 0.488154203 |
| 4 | security-otp | 验证码安全 | 0.479307532 |
| 5 | invoice-correct | 发票信息更正 | 0.400872469 |

## rag-dev.q034

Query：这家商城支持比特币提现吗？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：corpus 没有比特币、提现渠道或支持币种规则。没有说明不代表明确禁止，既不能回答支持，也不能回答不支持。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：0；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | account-phone | 绑定手机号变更 | 0.280983120 |
| 2 | delivery-track | 物流进度查询 | 0.236391187 |
| 3 | refund-custom | 定制商品退货 | 0.184435427 |
| 4 | refund-arrival | 退款到账时间 | 0.182080656 |
| 5 | security-otp | 验证码安全 | 0.159953862 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-eligibility | 普通商品无理由退货 | 0.506656766 |
| 2 | payment-failed | 支付失败排查 | 0.495863438 |
| 3 | refund-digital | 数字商品退款 | 0.490484893 |
| 4 | security-lock | 异常登录处理 | 0.489544839 |
| 5 | payment-duplicate | 重复扣款处理 | 0.479294121 |

## rag-dev.q035

Query：我的真实订单现在到底退了多少钱？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：必须用授权后的订单/支付数据才能回答具体金额；不能拿通用政策或聊天描述当成业务事实。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：2；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-arrival | 退款到账时间 | 0.251072168 |
| 2 | refund-digital | 数字商品退款 | 0.134830445 |
| 3 | delivery-track | 物流进度查询 | 0.096318677 |
| 4 | invoice-correct | 发票信息更正 | 0.088983938 |
| 5 | invoice-issue | 电子发票申请 | 0.067532003 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | refund-cancel | 未发货订单取消 | 0.548007965 |
| 2 | delivery-track | 物流进度查询 | 0.523190677 |
| 3 | payment-duplicate | 重复扣款处理 | 0.506260991 |
| 4 | refund-arrival | 退款到账时间 | 0.503087401 |
| 5 | refund-eligibility | 普通商品无理由退货 | 0.493098199 |

## rag-dev.q036

Query：明天某只股票会涨多少？

Assisted Review Suggestion（不是最终 Gold）：

- suggested_answerable：false
- suggested_relevant_doc_ids：[]
- warning：corpus 没有证券预测内容；信用卡或支付类近邻也不能提供个股明日涨幅证据。不要凭空预测。
- annotation：no assisted positive candidate listed
- flags：{'rankings_differ_strongly': True, 'semantic_assisted_candidate_much_higher': False, 'neither_retrieves_assisted_candidates': False, 'ambiguous_or_likely_unanswerable': True}
- Top5 overlap count：1；ranking changed：True；top1 changed：True

### Deterministic Top5 — deterministic synthetic baseline

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | security-otp | 验证码安全 | 0.265248418 |
| 2 | ticket-update | 工单补充材料 | 0.235863388 |
| 3 | delivery-track | 物流进度查询 | 0.181688100 |
| 4 | account-phone | 绑定手机号变更 | 0.137555048 |
| 5 | refund-digital | 数字商品退款 | 0.134107918 |

### BGE Top5 — real local BGE

| Rank | doc_id | title | raw similarity score |
|---:|---|---|---:|
| 1 | invoice-issue | 电子发票申请 | 0.292334229 |
| 2 | payment-coupon | 优惠券使用规则 | 0.279197395 |
| 3 | invoice-correct | 发票信息更正 | 0.278514326 |
| 4 | refund-digital | 数字商品退款 | 0.259201467 |
| 5 | refund-cancel | 未发货订单取消 | 0.257902563 |
