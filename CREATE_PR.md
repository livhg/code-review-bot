# 如何創建 Pull Request

## 📋 當前狀態

✅ 所有代碼已提交到本地 `main` 分支
✅ 提交訊息: "feat: implement CI/CD with Railway deployment"
✅ 80 個文件已創建，10,000+ 行代碼

## 🚀 創建 PR 的步驟

### 選項 1: 如果還沒有 GitHub 儲存庫

#### 1. 在 GitHub 上創建新儲存庫

1. 前往 https://github.com/new
2. 儲存庫名稱: `code-review-bot`
3. 描述: `AI-powered code review tool using LLM APIs`
4. 選擇 Public 或 Private
5. **不要**初始化 README、.gitignore 或 license（我們已經有了）
6. 點擊 "Create repository"

#### 2. 連結本地儲存庫到 GitHub

```bash
cd /home/liv/code-review-bot

# 添加遠端儲存庫（替換 YOUR_USERNAME）
git remote add origin https://github.com/YOUR_USERNAME/code-review-bot.git

# 推送到 main 分支
git push -u origin main
```

#### 3. 創建功能分支並推送

```bash
# 創建新分支用於 PR
git checkout -b feature/cicd-railway-deployment

# 推送分支到 GitHub
git push -u origin feature/cicd-railway-deployment
```

#### 4. 在 GitHub 上創建 Pull Request

1. 前往你的 GitHub 儲存庫頁面
2. 點擊 "Pull requests" 標籤
3. 點擊 "New pull request"
4. Base: `main` ← Compare: `feature/cicd-railway-deployment`
5. 標題: `🚀 CI/CD Pipeline with Railway Deployment`
6. 描述: 複製 `PR_DESCRIPTION.md` 的內容
7. 點擊 "Create pull request"

### 選項 2: 如果已有 GitHub 儲存庫

#### 1. 確認遠端儲存庫

```bash
cd /home/liv/code-review-bot
git remote -v
```

如果沒有遠端，添加它：
```bash
git remote add origin https://github.com/YOUR_USERNAME/code-review-bot.git
```

#### 2. 推送 main 分支

```bash
git push -u origin main
```

#### 3. 創建功能分支

```bash
# 創建並切換到新分支
git checkout -b feature/cicd-railway-deployment

# 推送到 GitHub
git push -u origin feature/cicd-railway-deployment
```

#### 4. 創建 Pull Request

在 GitHub 上：
1. 前往儲存庫頁面
2. 會看到 "Compare & pull request" 按鈕（黃色提示）
3. 點擊它
4. 或者：Pull requests → New pull request
5. 選擇分支: `main` ← `feature/cicd-railway-deployment`
6. 填寫 PR 資訊（使用 `PR_DESCRIPTION.md`）
7. 創建 PR

### 選項 3: 使用 GitHub CLI (gh)

如果你有安裝 GitHub CLI：

```bash
cd /home/liv/code-review-bot

# 認證（如果還沒有）
gh auth login

# 創建儲存庫（如果需要）
gh repo create code-review-bot --public --source=. --remote=origin

# 推送代碼
git push -u origin main

# 創建功能分支
git checkout -b feature/cicd-railway-deployment
git push -u origin feature/cicd-railway-deployment

# 創建 PR
gh pr create \
  --title "🚀 CI/CD Pipeline with Railway Deployment" \
  --body-file PR_DESCRIPTION.md \
  --base main \
  --head feature/cicd-railway-deployment
```

## 📝 PR 資訊模板

### 標題
```
🚀 CI/CD Pipeline with Railway Deployment
```

### 描述
使用 `PR_DESCRIPTION.md` 文件的完整內容

### 標籤（建議）
- `enhancement`
- `infrastructure`
- `documentation`
- `ci/cd`

### 審查者
- 指定團隊成員審查

### 里程碑
- 如果有的話，關聯到相關里程碑

## ✅ PR 創建後的檢查清單

- [ ] PR 已創建並可見
- [ ] CI workflow 自動觸發
- [ ] 所有檢查通過（或正在運行）
- [ ] PR 描述完整清晰
- [ ] 相關文檔已包含
- [ ] 審查者已指定

## 🔍 驗證 CI 運行

PR 創建後，GitHub Actions 會自動運行：

1. 前往 PR 頁面
2. 查看 "Checks" 標籤
3. 應該看到 "CI" workflow 運行
4. 等待所有檢查完成（約 3-5 分鐘）

預期的檢查：
- ✅ Ruff linting
- ✅ Black formatting
- ✅ MyPy type checking
- ✅ Pytest tests (Python 3.11 & 3.12)

## 🚨 如果 CI 失敗

如果某些檢查失敗：

```bash
# 在本地修復問題
ruff check --fix .
black .
pytest

# 提交修復
git add .
git commit -m "fix: resolve CI issues"
git push
```

CI 會自動重新運行。

## 📞 需要幫助？

- 查看 `DEPLOYMENT.md` 了解詳細設置
- 查看 `QUICKSTART.md` 快速開始
- 查看 `README.md` 完整文檔

## 🎉 成功指標

PR 創建成功後，你應該看到：

1. ✅ PR 在 GitHub 上可見
2. ✅ CI workflow 開始運行
3. ✅ 所有文件變更顯示正確
4. ✅ PR 描述完整
5. ✅ 準備好審查和合併

---

**下一步**: 合併 PR 後，CD workflow 會自動部署到 Railway！
