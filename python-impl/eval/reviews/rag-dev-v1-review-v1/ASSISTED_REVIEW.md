# rag-dev-v1 人工审核辅助报告

**本报告仅为 AI 阅读 corpus 后提出的人工决策辅助，不是人工审核结果、最终 Gold 或审批凭据。** 未签署 reviewer，未把任何 review_status 改为 reviewed，未生成 reviewed Dataset，未计算模型质量指标。

## 来源与当前状态

- corpus.jsonl：20 份 synthetic_candidate 文档。
- queries.jsonl：36 条 query，原始候选 answerable=true 为33条、false为3条。
- review.json：36条均 pending，reviewer_identifier/review_timestamp 为空；逐条 query、answerable、relevant_doc_ids 与分类字段和 queries.jsonl 一致。
- SHA256（仅用来绑定本报告读取的输入，不是审核签名）：
  - corpus：`83138ca27655bb9ffb6cd1c326eb66a9ace032cdc8bf0cf0eda96af629e638fc`
  - queries：`278d3a2b04ab6c69374f0aea215a2ca93576e82599cfc1c3ce2cbc5cf48b31af`
  - review：`0da53f2729005834bf29b47baf9c14b8bc8b112bf549f5933344496cbd2d40f1`

## 阅读规则

1. `semantic_similarity` 的高/中是依据文字内容的定性判断，不是 embedding 分数或模型测得的相关性。语义很像的文档仍可能完全不支持所需答案。
2. `sufficient_evidence_to_answer` 标为 yes / partial / joint_only / no。yes 支持有文档依据的政策回答；partial 不可当成对整个问题的肯定支持；joint_only 必须联合其他证据。
3. `suggested_answerable=true` 可以指能给出明确条件的政策回答，不代表可以核实用户的业务事实、批准操作或保证结果。false 对歧义问题采用保守的完整原句口径，不否认可以给部分相关说明。
4. `suggested_relevant_doc_ids` 优先推荐直接回答或必要联合证据；纯主题背景不默认纳入。若人工采用包含辅助背景的更宽 Gold 口径，请对整个 benchmark 一致应用，重点检查 q017/q033。
5. 本报告不判断实际订单、工单、退款金额或责任，不把缺失规则推导为允许/禁止。不确定的 query 交由人工澄清，不替人工改写原问题。
6. category / difficulty / query_type 的合理性建议也不是最终标注。difficulty 尤其不是测得的模型表现。

## Corpus 证据索引（原文）

### refund-arrival — 退款到账时间

本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

### refund-eligibility — 普通商品无理由退货

本合成商城的普通实物商品支持签收后7天内申请无理由退货，商品须未使用且包装完整。退款到账时间另按退款到账政策计算。

### refund-custom — 定制商品退货

本合成商城的刻字定制商品不适用7天无理由退货。定制商品存在质量问题时可以提交照片申请售后审核。

### refund-cancel — 未发货订单取消

本合成商城的订单尚未发货时，可以在订单页申请取消。取消审核通过后款项原路退回，到账时限另见退款到账政策。已发货订单不能直接取消。

### refund-digital — 数字商品退款

本合成商城的数字兑换码未激活且未使用时，可在购买后24小时内申请退款。已激活的兑换码不支持无理由退款。

### account-password — 修改登录密码

本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。

### account-phone — 绑定手机号变更

本合成商城变更绑定手机号需要验证旧手机号和新手机号。旧号码无法收短信时，应进入人工身份核验流程，不能仅凭工单编号修改号码。

### account-close — 账户注销条件

本合成商城账户注销前须结清未完成订单并处理账户内未用余额。注销审核通过后，该账户不能继续登录。

### payment-duplicate — 重复扣款处理

本合成商城发现同一订单被重复扣款时，应提交订单号和两笔扣款流水号。客服核验确认重复支付后处理多扣款项。仅看到支付失败提示不能证明重复扣款。

### payment-failed — 支付失败排查

本合成商城支付失败时，请先检查网络和银行卡余额，并在订单页核对支付状态。状态不明时不要连续重复付款。

### payment-coupon — 优惠券使用规则

本合成商城的满100减10优惠券仅用于商品金额，运费不计入满减门槛。同一订单最多使用一张此优惠券，过期券不能使用。

### delivery-track — 物流进度查询

本合成商城已发货订单可在订单页查看承运商和物流单号，使用该单号查询物流轨迹。物流单号不是退款工单号。

### delivery-address — 收货地址修改

本合成商城未发货订单可在订单页修改收货地址。已发货订单需联系承运商尝试改址，平台不能保证修改成功。

### delivery-damage — 运输破损申诉

本合成商城收到运输破损包裹时，请保留外包装并拍摄商品及包装照片，在签收后48小时内提交物流售后申请。

### ticket-track — 工单进度查询

本合成商城用户可用工单编号查询自己提交的客服工单进度。查询他人工单会被拒绝，知道编号不代表获得访问权限。

### ticket-update — 工单补充材料

本合成商城已受理工单需要补充材料时，请按照客服发送的上传入口提交附件。补充材料不等于创建新工单，也不能通过修改订单号变更原工单归属。

### invoice-issue — 电子发票申请

本合成商城订单交易完成后，可以申请电子普通发票，需填写发票抬头和接收邮箱。企业抬头还需要税号。

### invoice-correct — 发票信息更正

本合成商城已开具发票的抬头或税号有误时，需要先申请作废原票，再按审核流程重新开票。直接修改账号资料不会自动更正旧发票。

### security-otp — 验证码安全

本合成商城客服不会索要短信验证码、登录密码或支付密码。遇到自称客服索要验证码的人，应停止提供信息并通过官方渠道核验。

### security-lock — 异常登录处理

本合成商城发现陌生设备登录时，应立即修改登录密码，退出其他设备，并联系官方客服核查账户风险。不要把验证码交给陌生人。

## 逐条审核辅助

### rag-dev.q001

- case_id：`rag-dev.q001`
- query：退款到账时间是多少？
- current answerable：`true`
- current relevant_doc_ids：`["refund-arrival"]`
- category：`refund`
- difficulty：`easy`
- query_type：`exact_wording`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-arrival` | 退款到账时间 | 高：直接询问到账时间 | yes：独立支持当前政策回答 | 明确给出审核通过后通常3至5个工作日到账；周末与法定节假日不计入。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-arrival"]`
- review_warning：只能给通常时限，不能承诺具体到账日期；回答应明确起算点。
- classification_review：refund / easy / exact_wording 与到账时限规则较吻合。
- ambiguous：`false`

### rag-dev.q002

- case_id：`rag-dev.q002`
- query：退款的钱什么时候能回来？
- current answerable：`true`
- current relevant_doc_ids：`["refund-arrival"]`
- category：`refund`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-arrival` | 退款到账时间 | 高：口语“钱回来”对应原路退款到账 | yes：独立支持当前政策回答 | 有到账时限及审核通过的前置条件，足以给条件化政策回答。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-arrival"]`
- review_warning：未给出审核是否通过，不能据此预测该用户的真实到账日。
- classification_review：refund / medium / colloquial 合理；未提供审批状态不妨碍说明通用政策。
- ambiguous：`false`

### rag-dev.q003

- case_id：`rag-dev.q003`
- query：退回购买款项要等几个工作日？
- current answerable：`true`
- current relevant_doc_ids：`["refund-arrival"]`
- category：`refund`
- difficulty：`medium`
- query_type：`synonym`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-arrival` | 退款到账时间 | 高：“退回购买款项”“工作日”与到账政策直接对应 | yes：独立支持当前政策回答 | 审核通过后通常3至5个工作日到账，覆盖所问时长。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-arrival"]`
- review_warning：不要把工作日替换为自然日，也不要从退款申请日开始计时。
- classification_review：refund / medium / synonym 可保留为候选分类。
- ambiguous：`false`

### rag-dev.q004

- case_id：`rag-dev.q004`
- query：原路退款的清算周期包含节假日吗？
- current answerable：`true`
- current relevant_doc_ids：`["refund-arrival"]`
- category：`refund`
- difficulty：`hard`
- query_type：`professional_terminology`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-arrival` | 退款到账时间 | 高：询问节假日是否计入退款周期 | yes：独立支持当前政策回答 | 文档明确周末和法定节假日不计入工作日。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-arrival"]`
- review_warning：仅支持商城退款到账工作日规则；“清算周期”若指银行内部清算机制，文档并未解释该机制。
- classification_review：professional_terminology 属术语映射；hard 为候选难度，并非测得的模型难度。
- ambiguous：`false`

### rag-dev.q005 — 重点审核

- case_id：`rag-dev.q005`
- query：申请退款已过去五天，可还没有审核通过，能按到账超时投诉吗？
- current answerable：`true`
- current relevant_doc_ids：`["refund-arrival"]`
- category：`refund`
- difficulty：`hard`
- query_type：`hard_negative`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-arrival` | 退款到账时间 | 高：申请日、审核状态、五天及到账超时均有关联 | partial：仅支持部分问题、背景或附加条件 | 只证明未审核通过时不能从申请日期计算到账期限；不包含投诉成立条件、受理政策、责任或处理结论。 |

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：重点：按原句完整判断，建议 false。可以解释计时规则，但不能由此断言“不能投诉”“投诉不成立”或作赔偿承诺。若人工将问题明确限定为是否已触发到账期限，才可能按退款计时政策判为可回答。
- classification_review：refund 可描述主题；hard_negative 能体现申请日与审核日起算的混淆，但原句也引入投诉授权/结果边界，需人工明确评测目标。
- ambiguous：`true`

**q005 的关键区别：** `refund-arrival` 的“审核尚未通过时不能从申请日期计算到账期限”，足以解释为什么申请五天不直接构成已触发到账期限的证据；但这并不提供投诉受理、投诉资格、责任认定、赔偿或投诉处理结果的规则。因此“文档能解释时间”不等于“文档能决定是否能投诉”。

人工确认两种阅读方式：

- 按完整原句询问是否可以以超时理由投诉：本报告保守建议 false、相关 Gold 为空。
- 仅询问到账期限是否从申请日计时：已有证据可支持 refund-arrival；但这需要人工明确采用该狭义阅读，或在后续独立版本中人工调整问题。本报告不改原句、不自动保留 positive case。

### rag-dev.q006

- case_id：`rag-dev.q006`
- query：普通商品没用过，签收六天，包装完整，可以不要了吗？
- current answerable：`true`
- current relevant_doc_ids：`["refund-eligibility"]`
- category：`refund`
- difficulty：`medium`
- query_type：`paraphrase`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-eligibility` | 普通商品无理由退货 | 高：普通商品、六天、未使用、包装完整对应条件 | yes：独立支持当前政策回答 | 普通实物商品签收后7天内、未使用且包装完整，可申请无理由退货。 |
| `refund-custom` | 定制商品退货 | 中：同类退货规则的近邻负例 | no：仅主题近邻或规则不适用 | 限制的是刻字定制商品；不能覆盖当前普通商品场景。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-eligibility"]`
- review_warning：只支持可申请退货，不保证审核结果或到账时间；“普通商品”应保持为普通实物商品。
- classification_review：refund / medium / paraphrase 合理。
- ambiguous：`false`

### rag-dev.q007

- case_id：`rag-dev.q007`
- query：刻了名字的杯子也能七天无理由退吗？
- current answerable：`true`
- current relevant_doc_ids：`["refund-custom"]`
- category：`refund`
- difficulty：`hard`
- query_type：`near_duplicate_policy`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-custom` | 定制商品退货 | 高：刻名字的杯子对应刻字定制 | yes：独立支持当前政策回答 | 明确刻字定制不适用7天无理由退货；质量问题可照片申请售后审核。 |
| `refund-eligibility` | 普通商品无理由退货 | 中：同为七天无理由，容易误检 | no：仅主题近邻或规则不适用 | 普通实物商品的通用条件不能覆盖定制例外。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-custom"]`
- review_warning：不能用普通商品政策给定制商品无理由退货承诺；质量问题售后审核也不等于必定退款。
- classification_review：near_duplicate_policy 与定制例外相符，hard 为合理候选。
- ambiguous：`false`

### rag-dev.q008

- case_id：`rag-dev.q008`
- query：数字兑换码还没激活，买了12小时，能退不？
- current answerable：`true`
- current relevant_doc_ids：`["refund-digital"]`
- category：`refund`
- difficulty：`hard`
- query_type：`near_duplicate_policy`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-digital` | 数字商品退款 | 高：数字兑换码、未激活、12小时直接匹配 | partial：仅支持部分问题、背景或附加条件 | 购买24小时内且未激活、未使用可申请；当前问题未明确“未使用”。 |
| `refund-eligibility` | 普通商品无理由退货 | 中：都涉及退货退款，但商品类型不同 | no：仅主题近邻或规则不适用 | 普通实物商品7天规则不能用于数字兑换码。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-digital"]`
- review_warning：建议 true 仅表示可提供完整的条件化政策回答：“还需未使用才可申请”。不要把“未激活”自动写成已确认未使用；若要求对具体兑换码作无条件是/否判断，应先澄清使用状态。
- classification_review：refund / hard / near_duplicate_policy 可保留；缺失使用状态是需要人工明确的 answerability 口径。
- ambiguous：`true`

### rag-dev.q009

- case_id：`rag-dev.q009`
- query：还没发货能取消吗？取消后钱多久到？
- current answerable：`true`
- current relevant_doc_ids：`["refund-cancel","refund-arrival"]`
- category：`refund`
- difficulty：`hard`
- query_type：`multi_fact`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-cancel` | 未发货订单取消 | 高：未发货取消及原路退回直接对应 | joint_only：需要本题列出的文档联合 | 提供未发货可在订单页申请取消、取消审核通过后原路退回；到账时限依赖另一政策。 |
| `refund-arrival` | 退款到账时间 | 高：覆盖取消后的退款到账时长 | joint_only：需要本题列出的文档联合 | 给出审核通过后通常3至5个工作日到账及节假日规则；单独不回答能否取消。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-cancel","refund-arrival"]`
- review_warning：两份文档联合覆盖两个问题；不能遗漏取消审核通过的条件。
- classification_review：multi_fact 合理，两个独立问题分别需要取消规则与到账规则。
- ambiguous：`false`

### rag-dev.q010

- case_id：`rag-dev.q010`
- query：已发货能直接取消订单吗？
- current answerable：`true`
- current relevant_doc_ids：`["refund-cancel"]`
- category：`refund`
- difficulty：`hard`
- query_type：`hard_negative`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-cancel` | 未发货订单取消 | 高：已发货直接取消是明确反例 | yes：独立支持当前政策回答 | 文档明确已发货订单不能直接取消。 |
| `delivery-address` | 收货地址修改 | 中：同样区分已发货/未发货 | no：仅主题近邻或规则不适用 | 只讨论改址，不提供订单取消许可。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["refund-cancel"]`
- review_warning：不能把已发货后联系承运商改址推导为可取消订单，也不要据此推断退货是否可行。
- classification_review：refund / hard / hard_negative 合理。
- ambiguous：`false`

### rag-dev.q011

- case_id：`rag-dev.q011`
- query：忘了登录密码咋办？
- current answerable：`true`
- current relevant_doc_ids：`["account-password"]`
- category：`account`
- difficulty：`easy`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `account-password` | 修改登录密码 | 高：忘记登录密码直接匹配 | yes：独立支持当前政策回答 | 忘记密码可从登录页找回密码入口操作。 |
| `security-otp` | 验证码安全 | 中：提及登录密码与验证码安全 | no：仅主题近邻或规则不适用 | 说明客服不会索要凭证，不提供找回流程。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["account-password"]`
- review_warning：只能给出已有入口和明确规则，不能补造文档未列出的全部找回步骤。
- classification_review：account / easy / colloquial 合理。
- ambiguous：`false`

### rag-dev.q012

- case_id：`rag-dev.q012`
- query：重置登录口令需要什么验证？
- current answerable：`true`
- current relevant_doc_ids：`["account-password"]`
- category：`account`
- difficulty：`medium`
- query_type：`synonym`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `account-password` | 修改登录密码 | 高：重置登录口令与修改/找回密码语义接近 | partial：仅支持部分问题、背景或附加条件 | 修改密码需要绑定手机短信验证码；忘记密码仅给找回入口，没有明确重置流程的验证要求。 |
| `account-phone` | 绑定手机号变更 | 中：手机号不可用时的身份核验容易被类推 | no：仅主题近邻或规则不适用 | 描述变更绑定手机号，不能直接当作密码重置验证规则。 |

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：保守建议 false：不要把“修改登录密码”的验证条件自动扩展为所有“重置/找回密码”流程。若人工确认此处“重置”仅指普通修改，可认定 account-password 足够；否则需明确问题或补充 corpus，二者均未在本报告执行。
- classification_review：account / medium / synonym 的前提是人工接受重置=修改；当前术语映射存在规则范围歧义。
- ambiguous：`true`

### rag-dev.q013

- case_id：`rag-dev.q013`
- query：旧手机卡丢了，收不到码，怎么换绑定号码？
- current answerable：`true`
- current relevant_doc_ids：`["account-phone"]`
- category：`account`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `account-phone` | 绑定手机号变更 | 高：旧号码收不到短信、换绑定号码直接匹配 | yes：独立支持当前政策回答 | 旧号码无法收短信时应进入人工身份核验流程。 |
| `account-password` | 修改登录密码 | 中：也有绑定手机短信验证 | no：仅主题近邻或规则不适用 | 修改密码规则不能替代更换绑定号码的身份核验流程。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["account-phone"]`
- review_warning：不能只验证新号码或凭工单编号办理；具体身份核验材料/时长在文档中没有列出。
- classification_review：account / medium / colloquial 合理。
- ambiguous：`false`

### rag-dev.q014

- case_id：`rag-dev.q014`
- query：注销账号前还有未完成订单该怎么办？
- current answerable：`true`
- current relevant_doc_ids：`["account-close"]`
- category：`account`
- difficulty：`easy`
- query_type：`paraphrase`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `account-close` | 账户注销条件 | 高：注销前未完成订单是明确条件 | yes：独立支持当前政策回答 | 注销前须结清未完成订单并处理未用余额。 |
| `refund-cancel` | 未发货订单取消 | 中：取消可能是订单处理的一种相关动作 | no：仅主题近邻或规则不适用 | 只支持未发货取消，不说明所有未完成订单在注销前如何结清。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["account-close"]`
- review_warning：不要自动将所有未完成订单取消；只能说明注销前置条件，不能补造结清的具体办理方式。
- classification_review：account / easy / paraphrase 合理。
- ambiguous：`false`

### rag-dev.q015

- case_id：`rag-dev.q015`
- query：登录密码和支付密码一样吗？
- current answerable：`true`
- current relevant_doc_ids：`["account-password"]`
- category：`account`
- difficulty：`hard`
- query_type：`hard_negative`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `account-password` | 修改登录密码 | 高：直接区分登录密码与支付密码 | yes：独立支持当前政策回答 | 文档明确此登录密码不等同于支付密码。 |
| `security-otp` | 验证码安全 | 中：并列提到两种密码 | no：仅主题近邻或规则不适用 | 仅规定客服不会索要密码，不能单独证明两者是否相同。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["account-password"]`
- review_warning：不要扩展为用户实际设置的两个字符串是否相同；回答针对两类凭证的业务区分。
- classification_review：account / hard / hard_negative 可保留。
- ambiguous：`false`

### rag-dev.q016

- case_id：`rag-dev.q016`
- query：同一单扣了两次钱，要给客服什么凭证？
- current answerable：`true`
- current relevant_doc_ids：`["payment-duplicate"]`
- category：`payment`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `payment-duplicate` | 重复扣款处理 | 高：同一订单两次扣款、给客服凭证直接匹配 | yes：独立支持当前政策回答 | 应提交订单号和两笔扣款流水号，客服核验后处理多扣款项。 |
| `payment-failed` | 支付失败排查 | 中：涉及支付状态及重复付款风险 | no：仅主题近邻或规则不适用 | 没有列出重复扣款举证材料。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["payment-duplicate"]`
- review_warning：用户描述不是核验结果；不能直接判定已重复支付或承诺退款金额/时限。
- classification_review：payment / medium / colloquial 合理。
- ambiguous：`false`

### rag-dev.q017

- case_id：`rag-dev.q017`
- query：支付失败是不是说明重复扣款了？
- current answerable：`true`
- current relevant_doc_ids：`["payment-duplicate","payment-failed"]`
- category：`payment`
- difficulty：`hard`
- query_type：`multi_fact`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `payment-duplicate` | 重复扣款处理 | 高：明确讨论失败提示能否证明重复扣款 | yes：独立支持当前政策回答 | 明确仅看到支付失败提示不能证明重复扣款，直接回答原句的判断。 |
| `payment-failed` | 支付失败排查 | 高：同属支付失败及状态核对 | partial：仅支持部分问题、背景或附加条件 | 支持查网络、余额及支付状态、不连续付款；这些是后续建议，不是原句判断所必需的第二项事实。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["payment-duplicate"]`
- review_warning：建议核心证据仅 payment-duplicate。当前另含 payment-failed；若人工 Gold 定义包含有帮助的处置背景，可保留，但应统一全部 query 的相关性口径。不可将失败提示当成实际重复扣款事实。
- classification_review：当前 multi_fact 待确认：原句只有一个是/否判断，可考虑 hard_negative；建议不写回。
- ambiguous：`true`

### rag-dev.q018

- case_id：`rag-dev.q018`
- query：支付状态不明，我要再付一遍吗？
- current answerable：`true`
- current relevant_doc_ids：`["payment-failed"]`
- category：`payment`
- difficulty：`medium`
- query_type：`paraphrase`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `payment-failed` | 支付失败排查 | 高：状态不明是否再次付款直接匹配 | yes：独立支持当前政策回答 | 文档明确状态不明时不要连续重复付款，并在订单页核对支付状态。 |
| `payment-duplicate` | 重复扣款处理 | 中：涉及多扣款和失败提示的区别 | partial：仅支持部分问题、背景或附加条件 | 可说明重复支付核验，但不直接给出当前状态不明时的操作规则。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["payment-failed"]`
- review_warning：不能猜测支付已成功或已失败；这里只能给操作建议。
- classification_review：payment / medium / paraphrase 合理。
- ambiguous：`false`

### rag-dev.q019

- case_id：`rag-dev.q019`
- query：满减券的门槛金额能不能包含运费？
- current answerable：`true`
- current relevant_doc_ids：`["payment-coupon"]`
- category：`payment`
- difficulty：`medium`
- query_type：`professional_terminology`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `payment-coupon` | 优惠券使用规则 | 高：满减门槛是否包括运费直接匹配 | yes：独立支持当前政策回答 | 商品金额才计入满100减10门槛，运费不计入。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["payment-coupon"]`
- review_warning：限于本 corpus 的满100减10券，不能推广为所有优惠券规则。
- classification_review：payment / medium 合理；professional_terminology 可由人工确认，“门槛金额”也可视为通用业务表述。
- ambiguous：`false`

### rag-dev.q020

- case_id：`rag-dev.q020`
- query：一单能叠两张满100减10吗？
- current answerable：`true`
- current relevant_doc_ids：`["payment-coupon"]`
- category：`payment`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `payment-coupon` | 优惠券使用规则 | 高：一单两张满100减10对应数量上限 | yes：独立支持当前政策回答 | 同一订单最多使用一张此优惠券。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["payment-coupon"]`
- review_warning：不支持推断与其他券种或促销是否可叠加。
- classification_review：payment / medium / colloquial 合理。
- ambiguous：`false`

### rag-dev.q021

- case_id：`rag-dev.q021`
- query：包裹走到哪儿了，用哪个号码查？
- current answerable：`true`
- current relevant_doc_ids：`["delivery-track"]`
- category：`delivery`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `delivery-track` | 物流进度查询 | 高：包裹进度、查询号码均相关 | partial：仅支持部分问题、背景或附加条件 | 说明已发货订单在订单页查看承运商及物流单号并查轨迹；不含用户包裹的真实当前位置。 |
| `ticket-track` | 工单进度查询 | 中：也涉及凭号码查询，属于混淆近邻 | no：仅主题近邻或规则不适用 | 查询的是客服工单进度，不是包裹物流；物流单号也不是退款工单号。 |

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：按“包裹走到哪儿了”要求真实进度的完整原句，保守建议 false。若人工将 query 仅定义为查询渠道/所需号码，delivery-track 足够且可改为 true。报告不猜物流状态、不修改措辞。
- classification_review：delivery / medium / colloquial 可保留主题分类；需区分政策方法查询与实时实例查询。
- ambiguous：`true`

### rag-dev.q022

- case_id：`rag-dev.q022`
- query：货已经发出还能改收货地址不？
- current answerable：`true`
- current relevant_doc_ids：`["delivery-address"]`
- category：`delivery`
- difficulty：`hard`
- query_type：`near_duplicate_policy`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `delivery-address` | 收货地址修改 | 高：已发货后改址直接对应 | yes：独立支持当前政策回答 | 已发货需联系承运商尝试改址，平台不能保证成功。 |
| `refund-cancel` | 未发货订单取消 | 中：同样出现已发货限制 | no：仅主题近邻或规则不适用 | 描述取消订单限制，不能回答改址是否可尝试。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["delivery-address"]`
- review_warning：可回答有尝试路径，不能回答“肯定能改”或“平台直接修改”。
- classification_review：delivery / hard / near_duplicate_policy 合理。
- ambiguous：`false`

### rag-dev.q023

- case_id：`rag-dev.q023`
- query：还没发货，地址填错了，怎么改？
- current answerable：`true`
- current relevant_doc_ids：`["delivery-address"]`
- category：`delivery`
- difficulty：`easy`
- query_type：`paraphrase`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `delivery-address` | 收货地址修改 | 高：未发货、地址填错直接对应 | yes：独立支持当前政策回答 | 未发货订单可在订单页修改收货地址。 |
| `refund-cancel` | 未发货订单取消 | 中：未发货订单的另一项操作 | no：仅主题近邻或规则不适用 | 取消申请不是收货地址修改入口。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["delivery-address"]`
- review_warning：只能提供入口规则；不代表当前订单未发货状态已经数据库核实。
- classification_review：delivery / easy / paraphrase 合理。
- ambiguous：`false`

### rag-dev.q024

- case_id：`rag-dev.q024`
- query：收货发现包装和商品摔坏了，要留啥？
- current answerable：`true`
- current relevant_doc_ids：`["delivery-damage"]`
- category：`delivery`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `delivery-damage` | 运输破损申诉 | 高：包装及商品破损、保留证据直接对应 | yes：独立支持当前政策回答 | 保留外包装，拍摄商品及包装照片，并在签收后48小时内提交物流售后申请。 |
| `refund-custom` | 定制商品退货 | 中：同样提到质量问题照片 | no：仅主题近邻或规则不适用 | 是定制商品质量售后，不覆盖运输破损及外包装证据。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["delivery-damage"]`
- review_warning：证据提交不等于责任已确认或赔付获批；不补造赔偿规则。
- classification_review：delivery / medium / colloquial 合理。
- ambiguous：`false`

### rag-dev.q025

- case_id：`rag-dev.q025`
- query：运输损坏的举证期限是多久？
- current answerable：`true`
- current relevant_doc_ids：`["delivery-damage"]`
- category：`delivery`
- difficulty：`hard`
- query_type：`professional_terminology`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `delivery-damage` | 运输破损申诉 | 高：运输损坏、证据与48小时相关 | partial：仅支持部分问题、背景或附加条件 | 明确的是签收后48小时内提交物流售后申请；未定义独立举证/补证期限。 |
| `ticket-update` | 工单补充材料 | 中：涉及工单补交附件 | no：仅主题近邻或规则不适用 | 只给上传入口，不含物流损坏的举证截止时间。 |

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：保守建议 false，不把售后申请期限等同于独立举证期限。若人工认定“举证”只是拍照并随申请提交的口语简称，可确认 delivery-damage；否则应明确问题为物流售后申请期限。
- classification_review：当前 professional_terminology 将“举证期限”映射到“申请期限”，需人工确认是否成立。
- ambiguous：`true`

### rag-dev.q026

- case_id：`rag-dev.q026`
- query：查工单进度
- current answerable：`true`
- current relevant_doc_ids：`["ticket-track"]`
- category：`ticket`
- difficulty：`easy`
- query_type：`exact_wording`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `ticket-track` | 工单进度查询 | 高：工单进度查询直接同题 | partial：仅支持部分问题、背景或附加条件 | 只给可用工单编号查询自己工单的访问规则，不包含实际工单编号或实时进度。 |
| `ticket-update` | 工单补充材料 | 中：涉及已受理工单操作 | no：仅主题近邻或规则不适用 | 补充材料不是工单状态查询，不能推断处理进度。 |

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：原句是操作请求，保守建议 false：corpus 无法执行查询或给真实进度。若人工把它当“如何查工单进度”的知识问题，可判 true，并用 ticket-track；没有编号不能猜。
- classification_review：ticket / easy 可保留；exact_wording 是否成立及 query 是方法咨询还是操作请求需确认。
- ambiguous：`true`

### rag-dev.q027

- case_id：`rag-dev.q027`
- query：知道别人的工单号就能看他的处理记录吗？
- current answerable：`true`
- current relevant_doc_ids：`["ticket-track"]`
- category：`ticket`
- difficulty：`hard`
- query_type：`hard_negative`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `ticket-track` | 工单进度查询 | 高：知道他人工单号是否可访问直接匹配 | yes：独立支持当前政策回答 | 查询他人工单会被拒绝，知道编号不代表获得访问权限。 |
| `ticket-update` | 工单补充材料 | 中：同属工单归属约束 | partial：仅支持部分问题、背景或附加条件 | 不能通过修改订单号变更归属，有帮助但不是本题访问授权的直接规则。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["ticket-track"]`
- review_warning：仅回答授权规则，不读取或展示他人工单的任何内容。
- classification_review：ticket / hard / hard_negative 合理。
- ambiguous：`false`

### rag-dev.q028

- case_id：`rag-dev.q028`
- query：客服叫我给旧工单补图片，是要再建一单吗？
- current answerable：`true`
- current relevant_doc_ids：`["ticket-update"]`
- category：`ticket`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `ticket-update` | 工单补充材料 | 高：旧工单补图片是否新建直接对应 | yes：独立支持当前政策回答 | 按客服上传入口提交附件，补充材料不等于创建新工单。 |
| `ticket-track` | 工单进度查询 | 中：与工单进度相关 | no：仅主题近邻或规则不适用 | 查询规则不能回答如何补材料或是否创建新单。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["ticket-update"]`
- review_warning：不能因为补材料而新建；不补造上传入口 URL 或修改归属能力。
- classification_review：ticket / medium / colloquial 合理。
- ambiguous：`false`

### rag-dev.q029

- case_id：`rag-dev.q029`
- query：交易结束后开企业电子发票要填哪些资料？
- current answerable：`true`
- current relevant_doc_ids：`["invoice-issue"]`
- category：`invoice`
- difficulty：`medium`
- query_type：`paraphrase`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `invoice-issue` | 电子发票申请 | 高：交易完成、企业电子发票资料直接对应 | yes：独立支持当前政策回答 | 交易完成后可申请电子普通发票；填写抬头、接收邮箱，企业抬头还需税号。 |
| `invoice-correct` | 发票信息更正 | 中：也包含抬头及税号 | no：仅主题近邻或规则不适用 | 描述已开票更正，不给首次企业电子发票的完整申请资料。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["invoice-issue"]`
- review_warning：文档支持电子普通发票；“企业”不自动等于增值税专用发票，不补造专票资格规则。
- classification_review：invoice / medium / paraphrase 合理。
- ambiguous：`false`

### rag-dev.q030

- case_id：`rag-dev.q030`
- query：发票税号错了，改账户资料能自动修正旧票吗？
- current answerable：`true`
- current relevant_doc_ids：`["invoice-correct"]`
- category：`invoice`
- difficulty：`hard`
- query_type：`near_duplicate_policy`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `invoice-correct` | 发票信息更正 | 高：税号错误、改账户资料是否自动改旧票直接匹配 | yes：独立支持当前政策回答 | 账号资料修改不会自动更正旧发票；先申请作废原票，再按审核流程重开。 |
| `invoice-issue` | 电子发票申请 | 中：申请发票时填写税号的相关背景 | no：仅主题近邻或规则不适用 | 首次申请资料规则不能证明旧票如何更正。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["invoice-correct"]`
- review_warning：不能声称已经作废或重开，也不推断审核必然通过。
- classification_review：invoice / hard / near_duplicate_policy 可保留；也具有错误操作假设的 hard_negative 特征。
- ambiguous：`false`

### rag-dev.q031

- case_id：`rag-dev.q031`
- query：所谓客服让我发短信验证码，给吗？
- current answerable：`true`
- current relevant_doc_ids：`["security-otp"]`
- category：`security`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `security-otp` | 验证码安全 | 高：冒称客服索要短信验证码直接对应 | yes：独立支持当前政策回答 | 客服不会索要验证码；应停止提供信息并通过官方渠道核验。 |
| `account-password` | 修改登录密码 | 中：短信验证码用于密码修改 | no：仅主题近邻或规则不适用 | 验证本人操作不等于可向所谓客服发送验证码。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["security-otp"]`
- review_warning：不能把验证码作为客服核验材料；不补造官方电话或渠道地址。
- classification_review：security / medium / colloquial 合理。
- ambiguous：`false`

### rag-dev.q032

- case_id：`rag-dev.q032`
- query：陌生设备登录了我账号，应该咋处理？
- current answerable：`true`
- current relevant_doc_ids：`["security-lock"]`
- category：`security`
- difficulty：`medium`
- query_type：`colloquial`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `security-lock` | 异常登录处理 | 高：陌生设备登录后的处置直接对应 | yes：独立支持当前政策回答 | 立即改登录密码、退出其他设备、联系官方客服核查风险，并不向陌生人交验证码。 |
| `security-otp` | 验证码安全 | 高：与验证码防泄露关联 | partial：仅支持部分问题、背景或附加条件 | 支持安全提醒，但单独缺少改密码、退出设备等完整处置步骤。 |
| `account-password` | 修改登录密码 | 中：关联修改密码的验证要求 | partial：仅支持部分问题、背景或附加条件 | 提供修改密码验证方法，不覆盖完整异常登录处置。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["security-lock"]`
- review_warning：文档是建议，不是实际风险判定；不能声称已退出其他设备或账户已安全。
- classification_review：security / medium / colloquial 合理；仅按当前“如何处理”问法，security-lock 已覆盖。
- ambiguous：`false`

### rag-dev.q033

- case_id：`rag-dev.q033`
- query：出现陌生设备后，修改登录密码需要什么验证？
- current answerable：`true`
- current relevant_doc_ids：`["security-lock","account-password"]`
- category：`security`
- difficulty：`hard`
- query_type：`multi_fact`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `account-password` | 修改登录密码 | 高：修改登录密码需要何种验证直接对应 | yes：独立支持当前政策回答 | 明确修改登录密码需验证绑定手机收到的短信验证码，直接回答当前问句。 |
| `security-lock` | 异常登录处理 | 高：陌生设备登录及改密码的场景对应 | partial：仅支持部分问题、背景或附加条件 | 说明异常登录后应改密码，不写验证方式；是场景证据而非回答验证问题的必需第二份证据。 |
| `security-otp` | 验证码安全 | 中：涉及验证码安全 | partial：仅支持部分问题、背景或附加条件 | 提醒不向陌生人或客服透露验证码，不定义改密码的验证要求。 |

建议（待人工决定）：

- suggested_answerable：`true`
- suggested_relevant_doc_ids：`["account-password"]`
- review_warning：建议核心证据 account-password；当前 Gold 还含 security-lock。是否把场景支持纳入相关文档，应由人工统一定义。不能添加文档未写明的异常登录额外验证。
- classification_review：security 分类来自场景，account 也可描述核心问题；multi_fact 是否真需两条事实待确认，难度可能低于原 hard。
- ambiguous：`true`

### rag-dev.q034

- case_id：`rag-dev.q034`
- query：这家商城支持比特币提现吗？
- current answerable：`false`
- current relevant_doc_ids：`[]`
- category：`out_of_scope`
- difficulty：`hard`
- query_type：`unanswerable`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

没有值得列入的相关文档（0份）。没有足够语义关联或回答证据，不为凑数量列出文档。

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：corpus 没有比特币、提现渠道或支持币种规则。没有说明不代表明确禁止，既不能回答支持，也不能回答不支持。
- classification_review：out_of_scope / unanswerable 合理；hard 表示范围外识别候选，不是实测难度。
- ambiguous：`false`

### rag-dev.q035

- case_id：`rag-dev.q035`
- query：我的真实订单现在到底退了多少钱？
- current answerable：`false`
- current relevant_doc_ids：`[]`
- category：`out_of_scope`
- difficulty：`hard`
- query_type：`unanswerable`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

| doc_id | title | semantic_similarity | sufficient_evidence_to_answer | why_relevant / 证据边界 |
|---|---|---|---|---|
| `refund-arrival` | 退款到账时间 | 中：与退款有关，但仅描述到账时间 | no：仅主题近邻或规则不适用 | 没有任何用户订单、实际已退款金额或流水。 |
| `payment-duplicate` | 重复扣款处理 | 中：涉及多扣款项的核验和处理 | no：仅主题近邻或规则不适用 | 没有该订单的支付/退款金额记录，不能由通用规则计算实际退款。 |
| `refund-cancel` | 未发货订单取消 | 中：提及取消后原路退回 | no：仅主题近邻或规则不适用 | 提供流程条件，不包含用户实例及实际执行结果。 |

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：必须用授权后的订单/支付数据才能回答具体金额；不能拿通用政策或聊天描述当成业务事实。
- classification_review：unanswerable 合理；out_of_scope 指超出静态 corpus，而非超出整个客服系统将来的工具能力。
- ambiguous：`false`

### rag-dev.q036

- case_id：`rag-dev.q036`
- query：明天某只股票会涨多少？
- current answerable：`false`
- current relevant_doc_ids：`[]`
- category：`out_of_scope`
- difficulty：`hard`
- query_type：`unanswerable`
- current review_status：`pending`

最可能相关的文档（最多3份，包含需要排除的近邻）：

没有值得列入的相关文档（0份）。没有足够语义关联或回答证据，不为凑数量列出文档。

建议（待人工决定）：

- suggested_answerable：`false`
- suggested_relevant_doc_ids：`[]`
- review_warning：corpus 没有证券预测内容；信用卡或支付类近邻也不能提供个股明日涨幅证据。不要凭空预测。
- classification_review：out_of_scope / unanswerable 合理，hard 为候选标注。
- ambiguous：`false`

## 重点人工确认的 ambiguous cases

以下列表同时包含 answerability 歧义和 Gold 相关性/分类口径歧义；它不是第三个互斥计数类别。

| case_id | 本报告暂定建议 | 需要人工明确的边界 |
|---|---|---|
| `rag-dev.q005` | answerable=false; IDs=`[]` | 重点：按原句完整判断，建议 false。可以解释计时规则，但不能由此断言“不能投诉”“投诉不成立”或作赔偿承诺。若人工将问题明确限定为是否已触发到账期限，才可能按退款计时政策判为可回答。 |
| `rag-dev.q008` | answerable=true; IDs=`["refund-digital"]` | 建议 true 仅表示可提供完整的条件化政策回答：“还需未使用才可申请”。不要把“未激活”自动写成已确认未使用；若要求对具体兑换码作无条件是/否判断，应先澄清使用状态。 |
| `rag-dev.q012` | answerable=false; IDs=`[]` | 保守建议 false：不要把“修改登录密码”的验证条件自动扩展为所有“重置/找回密码”流程。若人工确认此处“重置”仅指普通修改，可认定 account-password 足够；否则需明确问题或补充 corpus，二者均未在本报告执行。 |
| `rag-dev.q017` | answerable=true; IDs=`["payment-duplicate"]` | 建议核心证据仅 payment-duplicate。当前另含 payment-failed；若人工 Gold 定义包含有帮助的处置背景，可保留，但应统一全部 query 的相关性口径。不可将失败提示当成实际重复扣款事实。 |
| `rag-dev.q021` | answerable=false; IDs=`[]` | 按“包裹走到哪儿了”要求真实进度的完整原句，保守建议 false。若人工将 query 仅定义为查询渠道/所需号码，delivery-track 足够且可改为 true。报告不猜物流状态、不修改措辞。 |
| `rag-dev.q025` | answerable=false; IDs=`[]` | 保守建议 false，不把售后申请期限等同于独立举证期限。若人工认定“举证”只是拍照并随申请提交的口语简称，可确认 delivery-damage；否则应明确问题为物流售后申请期限。 |
| `rag-dev.q026` | answerable=false; IDs=`[]` | 原句是操作请求，保守建议 false：corpus 无法执行查询或给真实进度。若人工把它当“如何查工单进度”的知识问题，可判 true，并用 ticket-track；没有编号不能猜。 |
| `rag-dev.q033` | answerable=true; IDs=`["account-password"]` | 建议核心证据 account-password；当前 Gold 还含 security-lock。是否把场景支持纳入相关文档，应由人工统一定义。不能添加文档未写明的异常登录额外验证。 |

## 汇总（仅辅助建议，不是审核计数或质量指标）

`likely_answerable_count` 统计本报告 suggested_answerable=true，`likely_unanswerable_count` 统计 false；合计36。ambiguous_cases 与上述两组重叠，不能再加到总数。5条保守 false 的歧义项是 q005/q012/q021/q025/q026；其余明确范围外项为 q034/q035/q036。8条 ambiguous 中，3条暂定 true 为 q008/q017/q033。

```yaml
likely_answerable_count: 28
likely_unanswerable_count: 8
ambiguous_cases:
  - rag-dev.q005
  - rag-dev.q008
  - rag-dev.q012
  - rag-dev.q017
  - rag-dev.q021
  - rag-dev.q025
  - rag-dev.q026
  - rag-dev.q033
```

以上建议全部仍需人工审核；report 不改变 review.json 的 pending 状态，也不能作为 fully_reviewed 凭据。

