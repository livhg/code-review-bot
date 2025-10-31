# Deployment Guide

Complete guide for deploying code-review-bot to Railway with CI/CD.

## Prerequisites

- GitHub account with repository access
- Railway account ([Sign up here](https://railway.app))
- API keys for OpenAI and/or Anthropic

## Step 1: Railway Setup

### 1.1 Create Railway Project

1. Go to [railway.app](https://railway.app) and sign in
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your `code-review-bot` repository
5. Railway will automatically detect it's a Python project

### 1.2 Configure Environment Variables

In Railway dashboard, go to your project → Variables tab and add:

```
OPENAI_API_KEY=sk-your-actual-openai-key
ANTHROPIC_API_KEY=sk-ant-your-actual-anthropic-key
DEFAULT_LLM_PROVIDER=openai
LOG_LEVEL=INFO
MAX_TOKENS=4096
TEMPERATURE=0.7
```

**Important**: Never commit these values to git!

### 1.3 Get Railway Credentials

You'll need these for GitHub Actions:

```bash
# Install Railway CLI
curl -fsSL https://railway.app/install.sh | sh

# Login
railway login

# Link to your project
railway link

# Get your project ID (save this)
railway status

# Get your token (save this)
railway whoami
```

## Step 2: GitHub Secrets Configuration

### 2.1 Add Required Secrets

Go to your GitHub repository:
1. Settings → Secrets and variables → Actions
2. Click "New repository secret"
3. Add these secrets:

| Secret Name | Description | How to Get |
|-------------|-------------|------------|
| `RAILWAY_TOKEN` | Railway authentication token | Run `railway login` then check `~/.railway/config.json` |
| `RAILWAY_PROJECT_ID` | Your Railway project ID | Run `railway status` or check Railway dashboard URL |
| `RAILWAY_SERVICE_URL` | Your service URL (optional) | From Railway dashboard after first deployment |
| `CODECOV_TOKEN` | Code coverage token (optional) | From [codecov.io](https://codecov.io) |

### 2.2 Verify Secrets

After adding secrets, you should see:
- ✅ RAILWAY_TOKEN
- ✅ RAILWAY_PROJECT_ID
- ✅ RAILWAY_SERVICE_URL (optional)
- ✅ CODECOV_TOKEN (optional)

## Step 3: Enable GitHub Actions

### 3.1 Verify Workflow Files

Check that these files exist:
- `.github/workflows/ci.yml` - CI pipeline
- `.github/workflows/deploy.yml` - CD pipeline

### 3.2 Enable Actions

1. Go to repository → Actions tab
2. If prompted, click "I understand my workflows, go ahead and enable them"
3. You should see two workflows:
   - "CI" - Runs on PRs
   - "Deploy to Railway" - Runs on main branch

### 3.3 Branch Protection (Recommended)

1. Go to Settings → Branches
2. Add rule for `main` branch:
   - ✅ Require a pull request before merging
   - ✅ Require status checks to pass before merging
   - Select: `lint-and-test` (CI check)
   - ✅ Require branches to be up to date before merging

## Step 4: Test the Pipeline

### 4.1 Test CI Pipeline

Create a test branch and PR:

```bash
# Create test branch
git checkout -b test-ci-pipeline

# Make a small change
echo "# Test" >> README.md

# Commit and push
git add README.md
git commit -m "test: verify CI pipeline"
git push origin test-ci-pipeline
```

Create a PR on GitHub and verify:
- ✅ CI workflow runs automatically
- ✅ All checks pass (lint, format, type check, tests)
- ✅ PR shows green checkmark

### 4.2 Test CD Pipeline

Merge the PR to main:

```bash
# After PR is approved and merged
git checkout main
git pull origin main
```

Verify deployment:
- ✅ "Deploy to Railway" workflow runs automatically
- ✅ Railway shows new deployment
- ✅ Service is accessible

### 4.3 Verify Deployment

Check Railway dashboard:
1. Go to your project
2. Click on "Deployments"
3. Latest deployment should show "Success"
4. Check logs for any errors

Test the deployed service:
```bash
# If you have a public URL
curl https://your-service.railway.app/health

# Should return: OK
```

## Step 5: Daily Workflow

### Making Changes

```bash
# 1. Create feature branch
git checkout -b feature/my-feature

# 2. Make changes
# ... edit files ...

# 3. Run local checks
ruff check .
black .
mypy code_review_bot
pytest

# 4. Commit and push
git add .
git commit -m "feat: add my feature"
git push origin feature/my-feature

# 5. Create PR on GitHub
# CI will run automatically

# 6. After approval, merge PR
# CD will deploy automatically
```

### Monitoring Deployments

**Railway Dashboard:**
- View real-time logs
- Monitor resource usage (CPU, memory)
- Check deployment history

**GitHub Actions:**
- View workflow runs
- Check CI/CD status
- Download test artifacts

## Troubleshooting

### CI Fails

**Problem**: Linting errors
```bash
# Fix locally
ruff check --fix .
black .
git add .
git commit -m "fix: resolve linting issues"
```

**Problem**: Tests fail
```bash
# Run tests locally
pytest -v

# Fix failing tests
# ... edit test files ...

# Verify fix
pytest
```

**Problem**: Type errors
```bash
# Check types locally
mypy code_review_bot

# Fix type hints
# ... edit files ...
```

### Deployment Fails

**Problem**: Railway authentication fails
- Verify `RAILWAY_TOKEN` secret is correct
- Token might have expired - regenerate in Railway dashboard
- Check Railway CLI: `railway whoami`

**Problem**: Deployment times out
- Check Railway logs for errors
- Verify `requirements.txt` is correct
- Check Python version compatibility

**Problem**: Environment variables missing
- Verify all required variables are set in Railway dashboard
- Check variable names match exactly (case-sensitive)
- Restart deployment after adding variables

**Problem**: Health check fails
- Verify the health command works: `code-review-bot health`
- Check Railway logs for startup errors
- Ensure all dependencies are installed

### Rollback Procedure

**Option 1: Railway Dashboard (Fastest)**
1. Go to Railway dashboard → Deployments
2. Find last working deployment
3. Click "Redeploy"
4. Service will rollback in ~1 minute

**Option 2: Git Revert**
```bash
# Find the bad commit
git log --oneline

# Revert it
git revert <commit-hash>

# Push to trigger new deployment
git push origin main
```

**Option 3: Railway CLI**
```bash
# List deployments
railway status

# Redeploy specific version
railway redeploy <deployment-id>
```

## Best Practices

### Security

- ✅ Never commit API keys or secrets
- ✅ Use GitHub Secrets for sensitive data
- ✅ Rotate API keys regularly
- ✅ Use Railway environment variables for production secrets
- ✅ Review Railway logs for exposed credentials

### Development

- ✅ Always create feature branches
- ✅ Run tests locally before pushing
- ✅ Write meaningful commit messages
- ✅ Keep PRs small and focused
- ✅ Review CI results before merging

### Deployment

- ✅ Monitor Railway dashboard after deployment
- ✅ Check logs for errors or warnings
- ✅ Test deployed service after updates
- ✅ Keep deployment history for rollbacks
- ✅ Document breaking changes

### Cost Management

Railway free tier includes:
- 500 hours/month execution time
- $5 free credit

To optimize:
- ✅ Use sleep mode for inactive periods
- ✅ Monitor usage in Railway dashboard
- ✅ Upgrade to paid plan if needed (~$5/month)

## Advanced Configuration

### Custom Domain

1. Go to Railway dashboard → Settings
2. Click "Generate Domain" or "Custom Domain"
3. Follow DNS configuration instructions
4. Update `RAILWAY_SERVICE_URL` secret

### Monitoring and Alerts

**Railway Built-in:**
- CPU and memory metrics
- Request logs
- Error tracking

**External Tools (Optional):**
- [Sentry](https://sentry.io) for error tracking
- [DataDog](https://www.datadoghq.com) for APM
- [Grafana](https://grafana.com) for metrics

### Scaling

Railway auto-scales based on:
- CPU usage
- Memory usage
- Request volume

Configure in Railway dashboard → Settings → Scaling

## Support Resources

- **Railway Docs**: https://docs.railway.app
- **GitHub Actions Docs**: https://docs.github.com/en/actions
- **Project Issues**: https://github.com/YOUR_USERNAME/code-review-bot/issues
- **Railway Discord**: https://discord.gg/railway

## Checklist

Before going to production:

- [ ] Railway project created and configured
- [ ] Environment variables set in Railway
- [ ] GitHub Secrets configured
- [ ] CI/CD workflows tested
- [ ] Branch protection enabled
- [ ] Deployment successful
- [ ] Health check passing
- [ ] Logs reviewed for errors
- [ ] Rollback procedure tested
- [ ] Documentation updated
- [ ] Team notified

---

**Last Updated**: 2024-10-31
**Version**: 1.0.0

