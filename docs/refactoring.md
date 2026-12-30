# 重構如何規劃

先問「改寫後哪個結果絕不能變」。挑一條能單獨部署和回退的路徑，依序經過下列檢查。可用在註冊、訂單、結帳等流程，各自指定規則 owner。

| 階段 | 實際操作與交付 | 推進條件 |
|---|---|---|
| 盤點 | 凍結舊版 SHA、規格版本與去識別輸入。比對文件、程式、實測與事故。記錄外部依賴、寫入點、事件和權限 | 程式推論、實測與決議分開，有衝突列明誰裁決 |
| ATDD | QA 起草 [Plan](../qa/templates/atdd-plan.md)，PM 確認業務規則，RD 補模組、資料流及可測邊界 | 逐例決定保持、批准變更或待決。PARTIAL 只推進已確認切片 |
| TDD | 按 [TDD 案例](../qa/templates/tdd-case.md) 分派測試層，RD 先寫會失敗的例子、最小實作、再整理 | 保存紅燈及綠燈證據。既有行為保護測試先在舊版取得基線 |
| 比對 | 在兩個隔離環境重放同一組輸入，檢查回應、資料、事件數與 UI。外部寫入以替身隔離 | 差異逐項連到批准變更、缺陷或待澄清，保留原值與正規化規則 |
| 切換 | 先小範圍切換，監測錯誤、延遲、業務不變條件。先演練停寫、回退與資料核對 | 未解重大差異或回退不可行時停止，決策者簽核後才擴大 |

交給 RD 時可將 Plan 放在產品私有 repo 的 `qa/features/<feature>/README.md`，同層放 `TestCase_TDD.md` 和 E2E Readable 工作簿。記錄唯一正本、來源 SHA 和同步 PR，避免兩邊同時編輯。TDD 用於實作，Readable 用於跨層驗收，兩者共享規則 ID。

## Demo Catalog｜名稱驗證器替換

- 基準為 [DEMO-REQ-003 v1](../qa/examples/catalog-requirements.md#demo-req-003)，守住合法名稱可建立且回傳正規化名稱。先拆純函式，再換 API 接線，最後以 UI 建立並讀回。
- RD 確認 trim 的實作位置與持久化欄位。產品確認 Unicode 算法前，該子範圍維持 PARTIAL。禁止將舊版未定義行為直接升格為規格。
- C-TRIM-01 對應 K-CAT-01，優先級 P0。Given editor 與兩端各一個空格的 20 個 x，When 建立，Then 回 201、name 恰為 20 個 x。讀回同值，刪除本輪 ID 後查詢 404。若先驗長度會回 422，此差異應阻擋該切片。
- 舊版及新版 ID 可不同，需各自驗證唯一性與讀回關聯，不能整欄忽略。記錄 `Case | old SHA/result | new SHA/result | diff | decision | evidence | owner`。以上是設計示例，尚無新舊版實測。
- 演練指令 `python -m pytest automation/tests/api -k name_length_boundary -q` 只跑 CAT-005～008。另為 C-TRIM-01 排入開發，不計入既有通過數。
