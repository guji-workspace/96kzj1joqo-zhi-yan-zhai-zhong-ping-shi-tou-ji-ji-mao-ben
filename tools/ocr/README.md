# 识别与校对（第 1 册，2026-12-16）

实验代码原样归档。脚本按相对路径读工作目录里的列图、参校本和中间结果（`run/`、`cols_*`、`nlc_pages/`、`ref/`、`gold/`），
这些含书稿正文或图片，没有入库，所以**现在不能开箱即跑**。

顺序：

1. 切分用 CV 管线 `layout: plain`（不在本目录）。
2. `ex_nlc.py` 从国图扫描 PDF 取页图；`match_nlc*.py` 对页；`warp_nlc*.py` 按现图的列切清晰版。
3. `ft_vl_nlc.py` 微调；`full_read.py` 全册逐列认字（训练页分两折，不让模型读自己训过的页）。
4. `side3.py` 训练旁改检测器；`full_side.py` 全册检出。
5. `vote.py` 三路图像＋参校本投票分流；`side_cands.py` 旁改候选。
6. `build_review.py <输出目录>`（配 `review_tpl.html`、`pos_dp.py`）生成离线校对页。

结果和数字见 `经验/实验记录/2026-12-16-识别与校对.md`。
