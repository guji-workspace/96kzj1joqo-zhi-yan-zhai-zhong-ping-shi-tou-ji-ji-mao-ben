# 云端（CPU）识别流水：第 2 册用（2026-12-17）

不用 VLM、不用 GPU。脚本里工作目录写死为 `/tmp/w2/`（jp2 解压到 `jp2dir/`、国图陶洙本 PDF `taozhu.pdf`、参校本 `ref/`），不含书稿文字，数据不入库。

顺序：
1. `step1_pdfpages.py`、`step2_pdfpages.py`（即 `tools/layers/` 的 step1_frame/step2_cols，只把页图来源改成 jp2 目录）→ 页框与列折线 `s1/`、`s2/`
2. `cutcols.py` 把每列拉直成 2× 灰度图 `cols/pNNNNcCC.png`
3. `nlc_match.py` 从 `taozhu.pdf` 抽对开页并 SIFT 对页，只在预期页序 ±4 的窗口里找（全量比对太慢）；`warpclear.py` 按折线 + 单应矩阵把清晰图拉成同样的列 `clear/`
4. `rec_cols.py <模型名> <目录> <json>`：列图逆时针转 90° 当横行喂 `PP-OCRv6_medium_rec` / `PP-OCRv5_server_rec`
5. `vote2.py` + `lib.py` 分档（现图 R1、清晰图 R3、同图 v5 R2、参校本）；`build2.py` 出待审清单、正文二稿、账本；`build_review2.py` 出校对页；`sheet2.py` 单字截图拼版（抽检用）
6. `gold_eval.py` 在第 1 册 10 个金标页上回放（要第 1 册的 gold/、run/cols.json、ref/，本目录不含）
