# 逐条人工 Gold 审核

review.json 是待填写工作文件，不是已完成的审批。所有状态为 pending；原始 Dataset 不改。

使用 reviewer-01 等非个人信息标识，填写实际 review_timestamp，并确认 corpus_reviewed。每条 query 必须明确填写 reviewer_note，逐项确认五项检查，最后将 review_status 改为 reviewed 或 rejected。任何 pending/rejected 都不能发布 fully_reviewed Dataset。

五项检查：answerability；relevant_doc_ids 完整性；hard negative 混淆；corpus 支持范围；category/difficulty/query_type 合理性。人工修改字段会被原样复制到新版本，程序不推断 Gold。

## 完整 Corpus

### refund-arrival / 退款到账时间

本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

### refund-eligibility / 普通商品无理由退货

本合成商城的普通实物商品支持签收后7天内申请无理由退货，商品须未使用且包装完整。退款到账时间另按退款到账政策计算。

### refund-custom / 定制商品退货

本合成商城的刻字定制商品不适用7天无理由退货。定制商品存在质量问题时可以提交照片申请售后审核。

### refund-cancel / 未发货订单取消

本合成商城的订单尚未发货时，可以在订单页申请取消。取消审核通过后款项原路退回，到账时限另见退款到账政策。已发货订单不能直接取消。

### refund-digital / 数字商品退款

本合成商城的数字兑换码未激活且未使用时，可在购买后24小时内申请退款。已激活的兑换码不支持无理由退款。

### account-password / 修改登录密码

本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。

### account-phone / 绑定手机号变更

本合成商城变更绑定手机号需要验证旧手机号和新手机号。旧号码无法收短信时，应进入人工身份核验流程，不能仅凭工单编号修改号码。

### account-close / 账户注销条件

本合成商城账户注销前须结清未完成订单并处理账户内未用余额。注销审核通过后，该账户不能继续登录。

### payment-duplicate / 重复扣款处理

本合成商城发现同一订单被重复扣款时，应提交订单号和两笔扣款流水号。客服核验确认重复支付后处理多扣款项。仅看到支付失败提示不能证明重复扣款。

### payment-failed / 支付失败排查

本合成商城支付失败时，请先检查网络和银行卡余额，并在订单页核对支付状态。状态不明时不要连续重复付款。

### payment-coupon / 优惠券使用规则

本合成商城的满100减10优惠券仅用于商品金额，运费不计入满减门槛。同一订单最多使用一张此优惠券，过期券不能使用。

### delivery-track / 物流进度查询

本合成商城已发货订单可在订单页查看承运商和物流单号，使用该单号查询物流轨迹。物流单号不是退款工单号。

### delivery-address / 收货地址修改

本合成商城未发货订单可在订单页修改收货地址。已发货订单需联系承运商尝试改址，平台不能保证修改成功。

### delivery-damage / 运输破损申诉

本合成商城收到运输破损包裹时，请保留外包装并拍摄商品及包装照片，在签收后48小时内提交物流售后申请。

### ticket-track / 工单进度查询

本合成商城用户可用工单编号查询自己提交的客服工单进度。查询他人工单会被拒绝，知道编号不代表获得访问权限。

### ticket-update / 工单补充材料

本合成商城已受理工单需要补充材料时，请按照客服发送的上传入口提交附件。补充材料不等于创建新工单，也不能通过修改订单号变更原工单归属。

### invoice-issue / 电子发票申请

本合成商城订单交易完成后，可以申请电子普通发票，需填写发票抬头和接收邮箱。企业抬头还需要税号。

### invoice-correct / 发票信息更正

本合成商城已开具发票的抬头或税号有误时，需要先申请作废原票，再按审核流程重新开票。直接修改账号资料不会自动更正旧发票。

### security-otp / 验证码安全

本合成商城客服不会索要短信验证码、登录密码或支付密码。遇到自称客服索要验证码的人，应停止提供信息并通过官方渠道核验。

### security-lock / 异常登录处理

本合成商城发现陌生设备登录时，应立即修改登录密码，退出其他设备，并联系官方客服核查账户风险。不要把验证码交给陌生人。

## rag-dev.q001

Query：退款到账时间是多少？
候选 answerable：True；候选 relevant_doc_ids：['refund-arrival']
分类：refund / easy / exact_wording
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-arrival：本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

## rag-dev.q002

Query：退款的钱什么时候能回来？
候选 answerable：True；候选 relevant_doc_ids：['refund-arrival']
分类：refund / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-arrival：本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

## rag-dev.q003

Query：退回购买款项要等几个工作日？
候选 answerable：True；候选 relevant_doc_ids：['refund-arrival']
分类：refund / medium / synonym
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-arrival：本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

## rag-dev.q004

Query：原路退款的清算周期包含节假日吗？
候选 answerable：True；候选 relevant_doc_ids：['refund-arrival']
分类：refund / hard / professional_terminology
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-arrival：本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

## rag-dev.q005

Query：申请退款已过去五天，可还没有审核通过，能按到账超时投诉吗？
候选 answerable：True；候选 relevant_doc_ids：['refund-arrival']
分类：refund / hard / hard_negative
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

**人工审核重点：投诉措辞可能超出退款计时文档支持范围。请人工确认或修改 query/answerable/relevant_doc_ids；程序不会决定 Gold。**

候选证据 refund-arrival：本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

## rag-dev.q006

Query：普通商品没用过，签收六天，包装完整，可以不要了吗？
候选 answerable：True；候选 relevant_doc_ids：['refund-eligibility']
分类：refund / medium / paraphrase
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-eligibility：本合成商城的普通实物商品支持签收后7天内申请无理由退货，商品须未使用且包装完整。退款到账时间另按退款到账政策计算。

## rag-dev.q007

Query：刻了名字的杯子也能七天无理由退吗？
候选 answerable：True；候选 relevant_doc_ids：['refund-custom']
分类：refund / hard / near_duplicate_policy
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-custom：本合成商城的刻字定制商品不适用7天无理由退货。定制商品存在质量问题时可以提交照片申请售后审核。

## rag-dev.q008

Query：数字兑换码还没激活，买了12小时，能退不？
候选 answerable：True；候选 relevant_doc_ids：['refund-digital']
分类：refund / hard / near_duplicate_policy
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-digital：本合成商城的数字兑换码未激活且未使用时，可在购买后24小时内申请退款。已激活的兑换码不支持无理由退款。

## rag-dev.q009

Query：还没发货能取消吗？取消后钱多久到？
候选 answerable：True；候选 relevant_doc_ids：['refund-cancel', 'refund-arrival']
分类：refund / hard / multi_fact
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-cancel：本合成商城的订单尚未发货时，可以在订单页申请取消。取消审核通过后款项原路退回，到账时限另见退款到账政策。已发货订单不能直接取消。
候选证据 refund-arrival：本合成商城的原路退款，在审核通过后通常需要3至5个工作日到账。周末和法定节假日不计入工作日。审核尚未通过时不能从申请日期计算到账期限。

## rag-dev.q010

Query：已发货能直接取消订单吗？
候选 answerable：True；候选 relevant_doc_ids：['refund-cancel']
分类：refund / hard / hard_negative
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 refund-cancel：本合成商城的订单尚未发货时，可以在订单页申请取消。取消审核通过后款项原路退回，到账时限另见退款到账政策。已发货订单不能直接取消。

## rag-dev.q011

Query：忘了登录密码咋办？
候选 answerable：True；候选 relevant_doc_ids：['account-password']
分类：account / easy / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 account-password：本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。

## rag-dev.q012

Query：重置登录口令需要什么验证？
候选 answerable：True；候选 relevant_doc_ids：['account-password']
分类：account / medium / synonym
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 account-password：本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。

## rag-dev.q013

Query：旧手机卡丢了，收不到码，怎么换绑定号码？
候选 answerable：True；候选 relevant_doc_ids：['account-phone']
分类：account / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 account-phone：本合成商城变更绑定手机号需要验证旧手机号和新手机号。旧号码无法收短信时，应进入人工身份核验流程，不能仅凭工单编号修改号码。

## rag-dev.q014

Query：注销账号前还有未完成订单该怎么办？
候选 answerable：True；候选 relevant_doc_ids：['account-close']
分类：account / easy / paraphrase
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 account-close：本合成商城账户注销前须结清未完成订单并处理账户内未用余额。注销审核通过后，该账户不能继续登录。

## rag-dev.q015

Query：登录密码和支付密码一样吗？
候选 answerable：True；候选 relevant_doc_ids：['account-password']
分类：account / hard / hard_negative
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 account-password：本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。

## rag-dev.q016

Query：同一单扣了两次钱，要给客服什么凭证？
候选 answerable：True；候选 relevant_doc_ids：['payment-duplicate']
分类：payment / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 payment-duplicate：本合成商城发现同一订单被重复扣款时，应提交订单号和两笔扣款流水号。客服核验确认重复支付后处理多扣款项。仅看到支付失败提示不能证明重复扣款。

## rag-dev.q017

Query：支付失败是不是说明重复扣款了？
候选 answerable：True；候选 relevant_doc_ids：['payment-duplicate', 'payment-failed']
分类：payment / hard / multi_fact
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 payment-duplicate：本合成商城发现同一订单被重复扣款时，应提交订单号和两笔扣款流水号。客服核验确认重复支付后处理多扣款项。仅看到支付失败提示不能证明重复扣款。
候选证据 payment-failed：本合成商城支付失败时，请先检查网络和银行卡余额，并在订单页核对支付状态。状态不明时不要连续重复付款。

## rag-dev.q018

Query：支付状态不明，我要再付一遍吗？
候选 answerable：True；候选 relevant_doc_ids：['payment-failed']
分类：payment / medium / paraphrase
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 payment-failed：本合成商城支付失败时，请先检查网络和银行卡余额，并在订单页核对支付状态。状态不明时不要连续重复付款。

## rag-dev.q019

Query：满减券的门槛金额能不能包含运费？
候选 answerable：True；候选 relevant_doc_ids：['payment-coupon']
分类：payment / medium / professional_terminology
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 payment-coupon：本合成商城的满100减10优惠券仅用于商品金额，运费不计入满减门槛。同一订单最多使用一张此优惠券，过期券不能使用。

## rag-dev.q020

Query：一单能叠两张满100减10吗？
候选 answerable：True；候选 relevant_doc_ids：['payment-coupon']
分类：payment / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 payment-coupon：本合成商城的满100减10优惠券仅用于商品金额，运费不计入满减门槛。同一订单最多使用一张此优惠券，过期券不能使用。

## rag-dev.q021

Query：包裹走到哪儿了，用哪个号码查？
候选 answerable：True；候选 relevant_doc_ids：['delivery-track']
分类：delivery / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 delivery-track：本合成商城已发货订单可在订单页查看承运商和物流单号，使用该单号查询物流轨迹。物流单号不是退款工单号。

## rag-dev.q022

Query：货已经发出还能改收货地址不？
候选 answerable：True；候选 relevant_doc_ids：['delivery-address']
分类：delivery / hard / near_duplicate_policy
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 delivery-address：本合成商城未发货订单可在订单页修改收货地址。已发货订单需联系承运商尝试改址，平台不能保证修改成功。

## rag-dev.q023

Query：还没发货，地址填错了，怎么改？
候选 answerable：True；候选 relevant_doc_ids：['delivery-address']
分类：delivery / easy / paraphrase
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 delivery-address：本合成商城未发货订单可在订单页修改收货地址。已发货订单需联系承运商尝试改址，平台不能保证修改成功。

## rag-dev.q024

Query：收货发现包装和商品摔坏了，要留啥？
候选 answerable：True；候选 relevant_doc_ids：['delivery-damage']
分类：delivery / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 delivery-damage：本合成商城收到运输破损包裹时，请保留外包装并拍摄商品及包装照片，在签收后48小时内提交物流售后申请。

## rag-dev.q025

Query：运输损坏的举证期限是多久？
候选 answerable：True；候选 relevant_doc_ids：['delivery-damage']
分类：delivery / hard / professional_terminology
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 delivery-damage：本合成商城收到运输破损包裹时，请保留外包装并拍摄商品及包装照片，在签收后48小时内提交物流售后申请。

## rag-dev.q026

Query：查工单进度
候选 answerable：True；候选 relevant_doc_ids：['ticket-track']
分类：ticket / easy / exact_wording
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 ticket-track：本合成商城用户可用工单编号查询自己提交的客服工单进度。查询他人工单会被拒绝，知道编号不代表获得访问权限。

## rag-dev.q027

Query：知道别人的工单号就能看他的处理记录吗？
候选 answerable：True；候选 relevant_doc_ids：['ticket-track']
分类：ticket / hard / hard_negative
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 ticket-track：本合成商城用户可用工单编号查询自己提交的客服工单进度。查询他人工单会被拒绝，知道编号不代表获得访问权限。

## rag-dev.q028

Query：客服叫我给旧工单补图片，是要再建一单吗？
候选 answerable：True；候选 relevant_doc_ids：['ticket-update']
分类：ticket / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 ticket-update：本合成商城已受理工单需要补充材料时，请按照客服发送的上传入口提交附件。补充材料不等于创建新工单，也不能通过修改订单号变更原工单归属。

## rag-dev.q029

Query：交易结束后开企业电子发票要填哪些资料？
候选 answerable：True；候选 relevant_doc_ids：['invoice-issue']
分类：invoice / medium / paraphrase
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 invoice-issue：本合成商城订单交易完成后，可以申请电子普通发票，需填写发票抬头和接收邮箱。企业抬头还需要税号。

## rag-dev.q030

Query：发票税号错了，改账户资料能自动修正旧票吗？
候选 answerable：True；候选 relevant_doc_ids：['invoice-correct']
分类：invoice / hard / near_duplicate_policy
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 invoice-correct：本合成商城已开具发票的抬头或税号有误时，需要先申请作废原票，再按审核流程重新开票。直接修改账号资料不会自动更正旧发票。

## rag-dev.q031

Query：所谓客服让我发短信验证码，给吗？
候选 answerable：True；候选 relevant_doc_ids：['security-otp']
分类：security / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 security-otp：本合成商城客服不会索要短信验证码、登录密码或支付密码。遇到自称客服索要验证码的人，应停止提供信息并通过官方渠道核验。

## rag-dev.q032

Query：陌生设备登录了我账号，应该咋处理？
候选 answerable：True；候选 relevant_doc_ids：['security-lock']
分类：security / medium / colloquial
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 security-lock：本合成商城发现陌生设备登录时，应立即修改登录密码，退出其他设备，并联系官方客服核查账户风险。不要把验证码交给陌生人。

## rag-dev.q033

Query：出现陌生设备后，修改登录密码需要什么验证？
候选 answerable：True；候选 relevant_doc_ids：['security-lock', 'account-password']
分类：security / hard / multi_fact
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

候选证据 security-lock：本合成商城发现陌生设备登录时，应立即修改登录密码，退出其他设备，并联系官方客服核查账户风险。不要把验证码交给陌生人。
候选证据 account-password：本合成商城修改登录密码需要验证绑定手机收到的短信验证码。忘记密码时可以通过登录页的找回密码入口操作。此密码不等同于支付密码。

## rag-dev.q034

Query：这家商城支持比特币提现吗？
候选 answerable：False；候选 relevant_doc_ids：[]
分类：out_of_scope / hard / unanswerable
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理


## rag-dev.q035

Query：我的真实订单现在到底退了多少钱？
候选 answerable：False；候选 relevant_doc_ids：[]
分类：out_of_scope / hard / unanswerable
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理


## rag-dev.q036

Query：明天某只股票会涨多少？
候选 answerable：False；候选 relevant_doc_ids：[]
分类：out_of_scope / hard / unanswerable
审核状态：pending；reviewer_note：待人工填写

- [ ] answerable 正确
- [ ] relevant_doc_ids 完整
- [ ] 已检查 hard negative
- [ ] query 没有超出 corpus 支持范围
- [ ] category / difficulty / query_type 合理

