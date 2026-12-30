# 新團隊導入手冊

先挑一個常改、出錯代價高、可以重置資料的流程。第一次會議請產品、開發、QA、維運各帶一項證據。交接驗收由另一人從乾淨 checkout 重跑。

| 時間建議 | 主責與問題 | 可驗收產物 |
|---|---|---|
| 第一天 | 產品說明最不能發生的結果，RD 指出服務邊界，維運說明可用環境 | 私有 repo、[設定](../config/README.md)、[來源表](../qa/docs/source-registry.example.md)、資料與工具授權範圍 |
| 第一週 | QA Leader 核對需求、設計、契約和現況，找出差異 | 一條核准規則、一條反例、一個有 owner 的未決問題，見[知識庫](../qa/knowledge/README.md) |
| 第二週 | Manual QA 設計與試跑，Automation QA 接手可重複案例 | Reviewed Case → test node → JUnit → 缺陷或驗收證據；清理後再跑一次 |
| 第三週 | 維運和 QA 接上[部署後驗證](jenkins.md) | 故意使用錯誤的合成預期，確認 pipeline 失敗與證據保存，再復原重跑 |
| 第四週 | 第二位工程師接手，產品決定放行條件 | 可獨立重跑、解釋每個 skip、找到回退負責人；保留每週基線 |

## 兩個工具，三種 QA 責任

Claude Code 與 Codex 可以互換。角色是責任分工，工具由組織授權決定。沒有第二個工具可用時，分兩輪執行並保留人工審核。企業資料只放在核准的私有空間，原始 log 不貼入另一個模型。

1. Claude 讀來源，擔任 QA Leader 整理 Gate 和覆蓋缺口。只交付分析，等人確認範圍。
2. Manual QA 寫可觀測的案例，標明是否 Reviewed。Codex 以 Automation QA 身分在自己的分支與 worktree 接手已審案例。不同工作者不共寫同一檔案、工單或測試帳號。
3. Claude 對照原始來源與 diff 獨立複核。QA Leader 整合風險，由人決定是否發單、合併及放行。兩個工具都讀 `.agents/skills/` 正本，入口見 [CLAUDE.md](../CLAUDE.md) 和 [AGENTS.md](../AGENTS.md)。
4. 每輪依 [交接單](../operations/handoff-template.md) 另存進度。忽略的檔案不會跟著 worktree 移動，透過受控共用目錄交換脫敏副本並核對 commit。若基準已變，先比對差異再執行。無背景輪詢。

### 可直接使用的三段練習

**分析者**
> 讀 qa/examples/catalog-requirements.md 和 qa/examples/catalog-cases.json。只分析 DEMO-REQ-003，列出名稱正規化的邊界、已覆蓋 ID、缺口和 Gate。把未確認的字數算法列為問題，勿改程式。

**執行者**
> 讀取已審交接，核對 base SHA。僅在本機跑 automation/tests/api 的 test_name_length_boundary，將 JUnit 存到 artifacts/boundary.xml。列出每個 ID 的結果及未驗範圍。未授權新增案例時只回報缺口。

**複核者**
> 從 JUnit 與來源重新核對四個邊界，判斷是否有測到去空白順序。缺失證據列 PARTIAL，不改原紀錄，提出下一個最小案例與 owner。

## 每週品質檢視

| 指標 | 分子與分母或採樣方式 | 決策 |
|---|---|---|
| 高風險規則覆蓋 | 有已審案例的高風險規則數 / 本版已確認高風險規則數 | 缺口優先排設計 |
| 執行率 | (通過 + 失敗) / 本輪預定唯一 ID 數 | 受阻、略過及未開始另列 |
| 回歸耗時 | 同套件、同 runner 規格的端到端時間，按週比較中位數與 p95，列樣本數 | 檢查長尾與失敗重跑 |
| 缺陷外漏 | 同版本固定觀察期的上線後確認缺陷 / 上線前後確認缺陷總數 | 回填遺漏風險與防回歸案例 |

零分母標 N/A。合併重跑只取同版同環境每案最新有效證據，保留首跑失敗，局部結果不覆蓋全量。每週選一項改善，記錄假設、基線、成本、驗收方式、決策者和複測值。
