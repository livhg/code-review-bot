# Quick Start Guide

Get code-review-bot up and running in 10 minutes.

## 🚀 Quick Setup (Railway + GitHub Actions)

### 1. Fork & Clone (1 min)

```bash
# Fork the repository on GitHub, then:
git clone https://github.com/YOUR_USERNAME/code-review-bot.git
cd code-review-bot
```

### 2. Railway Setup (3 min)

```bash
# Install Railway CLI
curl -fsSL https://railway.app/install.sh | sh

# Login to Railway
railway login

# Create new project
railway init

# Deploy
railway up
```

**Add environment variables in Railway dashboard:**
- `OPENAI_API_KEY` - Your OpenAI key
- `ANTHROPIC_API_KEY` - Your Anthropic key

### 3. GitHub Secrets (2 min)

Go to: `Settings → Secrets → Actions → New secret`

Add:
- `RAILWAY_TOKEN` - From `railway whoami`
- `RAILWAY_PROJECT_ID` - From `railway status`

### 4. Test It (1 min)

```bash
# Create test branch
git checkout -b test-deployment

# Make a change
echo "# Test" >> README.md

# Push
git add .
git commit -m "test: verify CI/CD"
git push origin test-deployment
```

Create PR on GitHub → Watch CI run → Merge → Watch deployment! 🎉

## 🏃 Local Development

### Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install
pip install -r requirements.txt
pip install -e .
```

### Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env with your API keys
nano .env  # or use your favorite editor
```

### Run Tests

```bash
# Run all tests
pytest

# With coverage
pytest --cov=code_review_bot
```

### Run CLI

```bash
# Health check
code-review-bot health

# Review (coming soon)
code-review-bot review path/to/diff.txt
```

## 📝 Development Workflow

```bash
# 1. Create feature branch
git checkout -b feature/my-feature

# 2. Make changes
# ... code ...

# 3. Test locally
pytest && ruff check . && black .

# 4. Commit
git add .
git commit -m "feat: add my feature"

# 5. Push and create PR
git push origin feature/my-feature
```

## 🔧 Common Commands

```bash
# Format code
black .

# Lint
ruff check .

# Type check
mypy code_review_bot

# Test
pytest

# Deploy to Railway
railway up

# View logs
railway logs

# Open Railway dashboard
railway open
```

## 📚 Next Steps

- Read [DEPLOYMENT.md](DEPLOYMENT.md) for detailed setup
- Check [README.md](README.md) for full documentation
- Review [openspec/](openspec/) for project specifications

## 🆘 Quick Troubleshooting

**CI fails?**
```bash
ruff check --fix .
black .
pytest
```

**Deployment fails?**
- Check Railway logs: `railway logs`
- Verify secrets in GitHub
- Ensure environment variables in Railway

**Need help?**
- Open an issue on GitHub
- Check Railway documentation
- Review error logs

---

That's it! You're ready to go! 🚀

