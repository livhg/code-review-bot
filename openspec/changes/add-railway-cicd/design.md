# CI/CD and Railway Deployment Design

## Context
The code-review-bot is a Python-based CLI/library tool that needs automated testing and deployment infrastructure. Railway provides a simple platform-as-a-service (PaaS) for deploying backend services without managing infrastructure. GitHub Actions provides free CI/CD for open-source projects.

**Constraints:**
- No frontend interface required - backend API/CLI only
- Must support Python 3.11+ runtime
- Need to handle sensitive API keys (OpenAI, Anthropic) securely
- Railway free tier limitations (500 hours/month, limited resources)
- GitHub Actions free tier for public repositories

**Stakeholders:**
- Developers: Need fast feedback on PRs and easy deployment
- Users: Need reliable service availability
- Maintainers: Need easy rollback and monitoring

## Goals / Non-Goals

**Goals:**
- Automated testing on every pull request
- Automatic deployment to Railway on merge to main
- Secure environment variable management
- Fast deployment cycles (<5 minutes)
- Easy rollback capabilities
- Clear deployment status visibility

**Non-Goals:**
- Multi-environment deployments (staging/production) - start with single production environment
- Advanced monitoring/observability (Railway provides basic metrics)
- Database migrations (not applicable for this stateless service)
- Frontend deployment (no frontend interface)
- Multi-region deployment (single region sufficient initially)

## Decisions

### Decision 1: GitHub Actions for CI/CD
**What:** Use GitHub Actions for both continuous integration and deployment
**Why:**
- Native GitHub integration
- Free for public repositories
- Extensive marketplace of actions
- Good documentation and community support
- Can trigger Railway deployments directly

**Alternatives considered:**
- CircleCI: More complex setup, costs for private repos
- GitLab CI: Would require moving repository
- Jenkins: Requires self-hosting and maintenance

### Decision 2: Railway for Backend Deployment
**What:** Deploy backend service to Railway platform
**Why:**
- Simple deployment from GitHub
- Built-in environment variable management
- Automatic HTTPS and domain provisioning
- Good Python support
- Reasonable free tier for initial usage
- Easy scaling when needed

**Alternatives considered:**
- Heroku: More expensive, less generous free tier
- AWS/GCP: Too complex for initial deployment needs
- Vercel: Optimized for frontend, less suitable for Python backend
- DigitalOcean App Platform: Similar to Railway but less Python-focused

### Decision 3: Separate CI and CD Workflows
**What:** Create two separate GitHub Actions workflows - one for CI (on PRs) and one for CD (on main)
**Why:**
- Clear separation of concerns
- CI runs on every PR without deployment
- CD only runs on main branch
- Easier to debug and maintain
- Can have different permissions/secrets

**Alternatives considered:**
- Single workflow with conditional steps: More complex, harder to read
- Manual deployment: Slower, error-prone

### Decision 4: Railway CLI for Deployment
**What:** Use Railway CLI in GitHub Actions for deployment
**Why:**
- Official Railway deployment method
- Supports environment variables
- Can trigger deployments programmatically
- Good error reporting

**Alternatives considered:**
- Railway GitHub integration: Less control over deployment process
- Docker-based deployment: More complex, unnecessary for Python app

### Decision 5: Environment Variables via GitHub Secrets
**What:** Store sensitive API keys in GitHub Secrets, inject into Railway during deployment
**Why:**
- Secure storage in GitHub
- Not exposed in logs or code
- Can be rotated without code changes
- Railway supports environment variable injection

## Technical Architecture

### CI Pipeline Flow
```
PR Created/Updated
  ↓
GitHub Actions Triggered
  ↓
1. Checkout code
2. Set up Python 3.11
3. Install dependencies (poetry/pip)
4. Run linters (ruff, black --check, mypy)
5. Run tests (pytest with coverage)
6. Upload coverage report
  ↓
Success → PR can be merged
Failure → PR blocked until fixed
```

### CD Pipeline Flow
```
Merge to main
  ↓
GitHub Actions Triggered
  ↓
1. Checkout code
2. Install Railway CLI
3. Authenticate with Railway token
4. Deploy to Railway
5. Wait for deployment success
6. Run health check
  ↓
Success → Deployment complete, notify
Failure → Rollback, notify, fail workflow
```

### Railway Configuration
```
railway.json:
{
  "build": {
    "builder": "NIXPACKS",
    "buildCommand": "pip install -r requirements.txt"
  },
  "deploy": {
    "startCommand": "python -m code_review_bot.server",
    "healthcheckPath": "/health",
    "healthcheckTimeout": 100,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 3
  }
}
```

### Environment Variables
Required variables:
- `OPENAI_API_KEY`: OpenAI API authentication
- `ANTHROPIC_API_KEY`: Anthropic API authentication
- `RAILWAY_TOKEN`: Railway CLI authentication (for GitHub Actions)
- `LOG_LEVEL`: Application logging level (default: INFO)

## Risks / Trade-offs

### Risk 1: Railway Free Tier Limitations
**Risk:** Free tier provides 500 hours/month, may not be sufficient for 24/7 service
**Mitigation:** 
- Monitor usage in Railway dashboard
- Implement auto-sleep for inactive periods
- Plan to upgrade to paid tier if needed (~$5/month)

### Risk 2: API Key Exposure
**Risk:** API keys could be exposed in logs or deployment artifacts
**Mitigation:**
- Use GitHub Secrets for all sensitive data
- Configure Railway to not log environment variables
- Add .env to .gitignore
- Use Railway's built-in secret management

### Risk 3: Deployment Failures
**Risk:** Deployment could fail due to Railway issues or configuration errors
**Mitigation:**
- Implement health check endpoint
- Configure automatic rollback on failure
- Add deployment status notifications
- Keep previous deployment available for quick rollback

### Risk 4: Build Time
**Risk:** Installing dependencies on every deployment could be slow
**Mitigation:**
- Railway caches dependencies between builds
- Use requirements.txt for faster installs
- Consider using Railway's build cache

### Trade-off 1: Single Environment
**Trade-off:** Starting with only production environment (no staging)
**Rationale:** 
- Simpler initial setup
- Lower costs
- Can add staging later if needed
- Good test coverage provides confidence

### Trade-off 2: Basic Monitoring
**Trade-off:** Relying on Railway's built-in monitoring instead of advanced tools
**Rationale:**
- Railway provides basic metrics (CPU, memory, requests)
- Sufficient for initial launch
- Can add DataDog/Sentry later if needed
- Keeps costs low

## Migration Plan

### Phase 1: CI Setup (Week 1)
1. Create GitHub Actions CI workflow
2. Test on feature branch
3. Enable branch protection rules requiring CI to pass
4. Document CI process in README

### Phase 2: Railway Setup (Week 1)
1. Create Railway project
2. Link to GitHub repository
3. Configure environment variables in Railway dashboard
4. Test manual deployment from Railway UI

### Phase 3: CD Setup (Week 2)
1. Create GitHub Actions CD workflow
2. Configure Railway token in GitHub Secrets
3. Test deployment on a test branch
4. Enable automatic deployment on main

### Phase 4: Documentation and Testing (Week 2)
1. Complete deployment documentation
2. Test full workflow (PR → merge → deploy)
3. Verify health checks and monitoring
4. Test rollback procedure

### Rollback Plan
If deployment fails or causes issues:
1. Railway UI: Click "Rollback" to previous deployment
2. GitHub Actions: Revert merge commit and trigger new deployment
3. Manual: Use Railway CLI to deploy previous version
4. Emergency: Disable service in Railway dashboard while fixing

## Open Questions

1. **Q:** Should we implement a staging environment?
   **A:** Not initially. Start with production only, add staging if needed based on usage.

2. **Q:** What should be the health check endpoint implementation?
   **A:** Simple `/health` endpoint returning 200 OK with basic service status.

3. **Q:** How to handle database migrations if we add a database later?
   **A:** Will address in a separate proposal when database is added. Railway supports PostgreSQL/Redis.

4. **Q:** Should we use Docker for deployment?
   **A:** No, Railway's Nixpacks builder handles Python apps well without Docker complexity.

5. **Q:** How to handle deployment notifications?
   **A:** Use GitHub Actions built-in notifications. Can add Slack/Discord later if needed.

