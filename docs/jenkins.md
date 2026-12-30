# Jenkins 部署後回歸

| 入口 | 觸發與執行範圍 | 結果用途 |
|---|---|---|
| GitHub Actions | push / PR，模板檢查與瀏覽器矩陣 | 驗證模板可移植 |
| [Jenkinsfile](../Jenkinsfile) | 手動或由 Jenkins 排程，本機 API、Protocol 與 Chromium 並行 | 示範回歸與失敗附件，不連產品 |
| [部署後 job](../ci/Jenkinsfile.deploy) | 私有環境，上游部署成功後傳入應用程式 SHA | 目前只讀 GET /health 驗 200；無業務覆蓋承諾 |

### 第一次設定

1. 在受控的私有副本設定 Pipeline from SCM，使用受保護的 QA 分支、專用 workspace、Python 3.11+、Git、JUnit、Pipeline Build Step 和可連測試環境的 `qa-stage` agent。限制 job 觸發權，禁止 PR 任意程式使用該 agent。
2. 與服務 owner 核對健康檢查契約及執行授權。由管理員在專用 agent 設定固定 `QA_BASE_URL`。需認證時只在測試步驟以 Jenkins Credentials 綁定 `QA_API_TOKEN`，使用 HTTPS。URL、shell、任意 pytest 參數都不由上游輸入。先對隔離測試環境手動初始化參數。
3. 在上游部署成功、readiness 通過且已核對線上 revision 後加入以下 stage。`APP_SHA` 由部署產物提供，替換 job 名。持有同一環境的部署鎖到回歸結束，避免下一版蓋過本輪。

```groovy
stage('QA smoke') {
    steps {
        build job: 'qa-stage-smoke', wait: true, propagate: true,
              parameters: [string(name: 'DEPLOY_SHA', value: env.APP_SHA)]
    }
}
```

4. 檢查下游保存的 requested-revision、qa-revision、JUnit 及 results.json。傳入 SHA 只代表上游聲明，若未核對實際版本，停止放行。必跑 ID 缺少、略過、失敗、無證據或空結果均擋下。先在隔離環境演練 200、503、缺設定、缺案例與逾時，觀察上游結果。
5. 通過後再接產品專屬 API / UI / protocol suite。複製現有並行結構，按資料依賴分組，獨立帳號、測資、輸出目錄。共享裝置或交易資料循序跑。每組分別檢查必跑 ID，所有組別通過才進人工放行。夜間全量與部署後 smoke 分別保存分母。
6. 在 post/always 留存各組 JUnit、摘要與受控附件。通知可接 Teams 等已核准管道，只送 build 連結、環境、版次、失敗階段、結果分布與 owner。Webhook 存 Credentials，範例不發訊息。附件先遮罩，設定讀取權及保留天數。

### 排查與恢復

沒有 JUnit 先查 checkout、agent、網路、環境與 pytest 收集。紅燈先區分產品、腳本、資料、環境或需求待確認。將首次結果及新 run 分開，標出清理與殘留資源，阻止未判定的重大差異進入下一環境。由部署負責人按已演練的流程回退，QA 重跑相同基準。
