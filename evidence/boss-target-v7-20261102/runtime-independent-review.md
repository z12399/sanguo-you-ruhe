# 13 目標 runtime 接入：獨審結案

**active004 有界 code 審通過，P2 已解除；本次未見其他阻擋。** 本稿接續並保留 review001／checks001，004 只換一份測試，另外 19 份可採納檔逐 bytes 等於已審 003。來源、執行與結算是否被 server 接受仍未知，正式 0／14、條件 3／14 不變。

先前 46 項窄核、0 失敗仍依 checks001；本次後繼 42 項、0 失敗依 checks002，包含 20 檔 pin、19 檔未變、單項真實測試及寫入／gate 邊界核對。兩批不冒充作者 35 項測試或先前 394 項來源審核的新重跑。

P2 修正已直接讀窄 patch 與完整新測試。測試先把 22 份真實輸入拷至 TemporaryDirectory，只轉向 context／IO 的資料根；來源 ref、load_sources、hash gate 均未 mock。完整副本先通過，再只篡改副本中的 dependency index，真正來源 gate 拒絕，最後驗根目錄與原始來源還原。我另外獨立執行這一項測試，禁止本審目錄外的所有寫入，結果 PASS；23 次記錄寫入全部留在本審目錄，無 forbidden event 或 native constructor。這直接消除 003 採納後測試會暫改正式 pinned JSON 的問題。

003 已核的雙 exact epoch 白名單、依賴 index 自身 pin、來源 attribution、不換序的 1003／1013 primary index 1、13 目標共表、scoring／report 共用 tuple、唯一 stable primary 的 metrics，以及三份 legacy request 完整 canonical 相同，因生產碼未變而延續。正常舊 v6 gate 拒絕的事實也不因這次測試修正改變；新 epoch／default／OWNED／正常 check 的整合仍交 root。

保留非阻擋缺口：尚無 enemy-index 實檔 bytes 篡改負例，及新目標 route／producer／mode 的逐欄負例。已讀實碼有對應嚴格驗證，本審未發現繞過；不以缺少這些額外測試阻擋本批，也不宣稱它們已跑過。

最終採納身份是作者 handoff002 的 file-map004，SHA-256 `2f456ea4ba31cd241fdea565391df608ce146ebbe4c0ee427a54ae736e7cd7cf`；新測試 SHA-256 `06c2dc579660434dfdaaa16114d0f33d668eb7a02c735cf5b36c5b259005ed6f`。本次 0 VM／ELF／native／live／網路／正式檔／Git 寫入，只保存本審收據與可重現 pure probe。完成後停止。
