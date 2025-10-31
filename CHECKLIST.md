# 部署檢查清單

使用此檢查清單確保正確設置和部署 code-review-bot。

## 📋 預備檢查

### 帳號準備
- [ ] GitHub 帳號已創建
- [ ] Railway 帳號已創建 ([railway.app](https://railway.app))
- [ ] OpenAI API 金鑰已取得（選用）
- [ ] Anthropic API 金鑰已取得（選用）

### 本地環境
- [ ] Git 已安裝
- [ ] Python 3.11+ 已安裝
- [ ] 程式碼已克隆到本地

## 🔧 本地設置

### 1. 虛擬環境
```bash
- [ ] python3 -m venv venv
- [ ] source venv/bin/activate  # Windows: venv\Scripts\activate
- [ ] pip install -r requirements.txt
- [ ] pip install -e .
```

### 2. 環境變數
```bash
- [ ] cp .env.example .env
- [ ] 編輯 .env 填入 API 金鑰
- [ ] 驗證配置: code-review-bot health
```

### 3. 本地測試
```bash
- [ ] pytest  # 所有測試通過
- [ ] ruff check .  # 無 linting 錯誤
- [ ] black --check .  # 格式正確
- [ ] mypy code_review_bot  # 無型別錯誤
```

## 🚀 Railway 設置

### 1. Railway CLI 安裝
```bash
- [ ] curl -fsSL https://railway.app/install.sh | sh
- [ ] railway login
- [ ] railway whoami  # 驗證登入
```

### 2. Railway 專案創建
- [ ] 在 Railway 儀表板創建新專案
- [ ] 選擇 "Deploy from GitHub repo"
- [ ] 選擇 code-review-bot 儲存庫
- [ ] 等待初始部署完成

### 3. Railway 環境變數配置
在 Railway 儀表板 → Variables 頁面添加：

- [ ] `OPENAI_API_KEY` = `sk-your-actual-key`
- [ ] `ANTHROPIC_API_KEY` = `sk-ant-your-actual-key`
- [ ] `DEFAULT_LLM_PROVIDER` = `openai` 或 `anthropic`
- [ ] `LOG_LEVEL` = `INFO`
- [ ] `MAX_TOKENS` = `4096`
- [ ] `TEMPERATURE` = `0.7`

### 4. Railway 憑證記錄
```bash
- [ ] railway status  # 記錄 Project ID
- [ ] 記錄 Railway Token（從 ~/.railway/config.json）
- [ ] 記錄服務 URL（從 Railway 儀表板）
```

## 🔐 GitHub 設置

### 1. 儲存庫設置
- [ ] 程式碼已推送到 GitHub
- [ ] 儲存庫為 public 或 private（根據需求）
- [ ] README.md 顯示正確

### 2. GitHub Actions 啟用
- [ ] 前往 Actions 頁面
- [ ] 點擊 "I understand my workflows, go ahead and enable them"
- [ ] 確認看到 "CI" 和 "Deploy to Railway" 工作流程

### 3. GitHub Secrets 配置
前往 Settings → Secrets and variables → Actions → New repository secret

必要 Secrets：
- [ ] `RAILWAY_TOKEN` = [從 Railway CLI 取得]
- [ ] `RAILWAY_PROJECT_ID` = [從 railway status 取得]

選用 Secrets：
- [ ] `RAILWAY_SERVICE_URL` = [從 Railway 儀表板取得]
- [ ] `CODECOV_TOKEN` = [從 codecov.io 取得]

### 4. 分支保護規則（建議）
Settings → Branches → Add rule for `main`：

- [ ] ✅ Require a pull request before merging
- [ ] ✅ Require status checks to pass before merging
- [ ] ✅ Select: `lint-and-test` (CI check)
- [ ] ✅ Require branches to be up to date before merging
- [ ] ✅ Do not allow bypassing the above settings

## 🧪 測試部署流程

### 1. 測試 CI Pipeline
```bash
# 創建測試分支
- [ ] git checkout -b test-ci-pipeline
- [ ] echo "# Test CI" >> README.md
- [ ] git add README.md
- [ ] git commit -m "test: verify CI pipeline"
- [ ] git push origin test-ci-pipeline
```

在 GitHub：
- [ ] 創建 Pull Request
- [ ] 等待 CI 工作流程執行
- [ ] 確認所有檢查通過（綠色勾選）
- [ ] 檢查工作流程日誌無錯誤

### 2. 測試 CD Pipeline
```bash
# 合併 PR
- [ ] 在 GitHub 上合併 PR
- [ ] git checkout main
- [ ] git pull origin main
```

驗證部署：
- [ ] GitHub Actions 顯示 "Deploy to Railway" 執行中
- [ ] 工作流程成功完成（綠色勾選）
- [ ] Railway 儀表板顯示新部署
- [ ] 部署狀態為 "Success"

### 3. 驗證部署服務
```bash
# 如果有公開 URL
- [ ] curl https://your-service.railway.app/health
- [ ] 回應應為 "OK"
```

在 Railway 儀表板：
- [ ] 檢查 Deployments 頁面
- [ ] 查看日誌無錯誤
- [ ] 確認服務正在運行
- [ ] 檢查資源使用情況

## 🔄 測試回滾程序

### 選項 1: Railway 儀表板回滾
- [ ] 前往 Railway → Deployments
- [ ] 找到前一個成功的部署
- [ ] 點擊 "Redeploy"
- [ ] 確認回滾成功

### 選項 2: Git 回滾
```bash
- [ ] git log --oneline  # 找到要回滾的 commit
- [ ] git revert <commit-hash>
- [ ] git push origin main
- [ ] 確認 CD 自動觸發
- [ ] 驗證回滾成功
```

## 📊 監控設置

### Railway 監控
- [ ] 查看 Railway 儀表板的 Metrics 頁面
- [ ] 確認可以看到 CPU 使用率
- [ ] 確認可以看到記憶體使用率
- [ ] 設置使用量警報（如需要）

### GitHub Actions 監控
- [ ] 訂閱工作流程失敗通知
- [ ] 檢查 Actions 頁面的執行歷史
- [ ] 確認可以下載測試結果 artifacts

## 📝 文檔檢查

### 必讀文檔
- [ ] 閱讀 [README.md](README.md)
- [ ] 閱讀 [DEPLOYMENT.md](DEPLOYMENT.md)
- [ ] 閱讀 [QUICKSTART.md](QUICKSTART.md)
- [ ] 查看 [EXECUTION_REPORT.md](EXECUTION_REPORT.md)

### 文檔更新
- [ ] 更新 README.md 中的 GitHub 用戶名
- [ ] 更新 README.md 中的儲存庫 URL
- [ ] 更新 badge URLs（如果使用）

## 🔒 安全檢查

### 敏感資訊保護
- [ ] `.env` 已添加到 `.gitignore`
- [ ] 沒有 API 金鑰在程式碼中
- [ ] GitHub Secrets 正確配置
- [ ] Railway 環境變數已設置
- [ ] 日誌中沒有暴露敏感資訊

### 存取控制
- [ ] GitHub 儲存庫權限正確設置
- [ ] Railway 專案權限正確設置
- [ ] 分支保護規則已啟用
- [ ] API 金鑰定期輪換計劃

## 🎯 生產就緒檢查

### 功能驗證
- [ ] 健康檢查端點正常工作
- [ ] CLI 命令可執行
- [ ] 配置驗證正常
- [ ] 錯誤處理正確

### 效能檢查
- [ ] 部署時間 < 5 分鐘
- [ ] 服務啟動時間 < 30 秒
- [ ] 健康檢查回應 < 1 秒
- [ ] Railway 資源使用在限制內

### 可靠性檢查
- [ ] CI 測試全部通過
- [ ] 部署成功率 100%
- [ ] 回滾程序已測試
- [ ] 錯誤日誌可訪問

## 📞 支援準備

### 團隊準備
- [ ] 團隊成員已通知部署
- [ ] 文檔已分享給團隊
- [ ] 緊急聯絡人已確定
- [ ] 值班輪換已安排（如需要）

### 故障排除準備
- [ ] 已知問題列表已創建
- [ ] 常見錯誤解決方案已記錄
- [ ] 支援渠道已建立
- [ ] 升級程序已定義

## ✅ 最終確認

### 部署前最終檢查
- [ ] 所有上述檢查項目已完成
- [ ] 測試環境驗證成功
- [ ] 文檔已審查和更新
- [ ] 團隊已準備就緒
- [ ] 回滾計劃已就位

### 部署批准
- [ ] 技術負責人批准
- [ ] 專案經理批准
- [ ] 安全審查通過（如需要）
- [ ] 合規檢查通過（如需要）

## 🎉 部署完成

### 部署後驗證
- [ ] 服務正常運行
- [ ] 監控正常工作
- [ ] 日誌正常記錄
- [ ] 警報正常配置

### 部署通知
- [ ] 團隊已通知部署完成
- [ ] 文檔已更新部署日期
- [ ] 變更日誌已更新
- [ ] 利益相關者已通知

---

## 📊 檢查清單統計

完成此檢查清單後，您應該有：
- ✅ 完全配置的 CI/CD 管道
- ✅ 運行中的 Railway 部署
- ✅ 安全的環境變數管理
- ✅ 完整的監控和日誌
- ✅ 測試過的回滾程序
- ✅ 完整的文檔

**預計完成時間**: 1-2 小時（首次設置）

## 🆘 需要幫助？

如果遇到問題：
1. 查看 [DEPLOYMENT.md](DEPLOYMENT.md) 故障排除部分
2. 檢查 Railway 日誌
3. 查看 GitHub Actions 工作流程日誌
4. 在 GitHub 開 issue
5. 查閱 Railway 文檔

---

**最後更新**: 2024-10-31  
**版本**: 1.0.0

