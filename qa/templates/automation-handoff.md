# Automation Handoff

| Case ID | Source / version | Lane / suite | Test node | Status | Blocker / owner |
| --- | --- | --- | --- | --- | --- |

每個 Ready 項目補足：entry command、target profile、env var names、非敏感測資、預期 assertion、等待／timeout、evidence、cleanup。UI 另列 framework、browser、viewport、trace／截圖政策與實際附件路徑。
Status：Ready、Automated、AUTOMATE_LATER、Blocked。未實跑不得把 Automated 當 Passed。
物理設備、人工視覺判斷、OTP 等限制逐項列明；simulator 不能代替明訂實體驗證。

以 `python scripts/export_handoff.py qa/examples/catalog-cases.json artifacts/Handoff.xlsx` 產生七頁工作簿。初始「待評估」，自動帶入來源與步驟，人工確認 Selector Contract、Test Data & Env、Execution Matrix 後再標 Ready。
