# Code Review Bot

AI-powered code review tool using LLM APIs (OpenAI, Anthropic).

[![CI](https://github.com/YOUR_USERNAME/code-review-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/code-review-bot/actions/workflows/ci.yml)
[![Deploy](https://github.com/YOUR_USERNAME/code-review-bot/actions/workflows/deploy.yml/badge.svg)](https://github.com/YOUR_USERNAME/code-review-bot/actions/workflows/deploy.yml)

## Features

- 🤖 AI-powered code review using GPT-4, Claude, and other LLMs
- 📝 Analyzes git diffs and provides constructive feedback
- 🔧 CLI tool for easy integration into your workflow
- 🚀 Deployed on Railway for easy access
- ⚡ Fast and efficient with async API calls

## Installation

### From PyPI (coming soon)

```bash
pip install code-review-bot
```

### From Source

```bash
git clone https://github.com/YOUR_USERNAME/code-review-bot.git
cd code-review-bot
pip install -r requirements.txt
pip install -e .
```

## Configuration

### Environment Variables

Create a `.env` file in the project root (use `.env.example` as template):

```bash
# Required: At least one API key
OPENAI_API_KEY=sk-your-openai-api-key-here
ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# Optional: Configuration
DEFAULT_LLM_PROVIDER=openai  # or anthropic
DEFAULT_MODEL=gpt-4-turbo-preview
LOG_LEVEL=INFO
MAX_TOKENS=4096
TEMPERATURE=0.7
```

### Getting API Keys

- **OpenAI**: Get your API key from [OpenAI Platform](https://platform.openai.com/api-keys)
- **Anthropic**: Get your API key from [Anthropic Console](https://console.anthropic.com/settings/keys)

## Usage

### CLI Commands

```bash
# Check if the service is healthy
code-review-bot health

# Review code changes (coming soon)
code-review-bot review path/to/diff.txt

# Review with specific provider and model
code-review-bot review diff.txt --provider anthropic --model claude-3-5-sonnet-20241022
```

### As a Library (coming soon)

```python
from code_review_bot import CodeReviewer

reviewer = CodeReviewer(provider="openai", model="gpt-4-turbo-preview")
review = await reviewer.review_diff(diff_content)
print(review)
```

## Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/code-review-bot.git
cd code-review-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in editable mode
pip install -e .
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=code_review_bot --cov-report=html

# Run specific test file
pytest tests/test_cli.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Run linter
ruff check .

# Run formatter
black .

# Run type checker
mypy code_review_bot

# Run all checks
ruff check . && black --check . && mypy code_review_bot && pytest
```

### Pre-commit Checks

Before committing, make sure all checks pass:

```bash
# Format code
black .

# Fix linting issues
ruff check --fix .

# Run tests
pytest

# Type check
mypy code_review_bot
```

## CI/CD Pipeline

### Continuous Integration

The project uses GitHub Actions for CI. On every pull request:

1. ✅ Code is checked out
2. ✅ Python 3.11 and 3.12 environments are set up
3. ✅ Dependencies are installed
4. ✅ Linting checks run (ruff)
5. ✅ Code formatting is verified (black)
6. ✅ Type checking runs (mypy)
7. ✅ Tests execute with coverage report

**Branch Protection**: PRs must pass all CI checks before merging.

### Continuous Deployment

Automatic deployment to Railway happens when:

- Code is merged to the `main` branch
- Manual trigger via GitHub Actions UI

**Deployment Process**:

1. 🚀 Railway CLI is installed
2. 🔐 Authentication with Railway token
3. 📦 Application is deployed
4. ✅ Health check verification
5. 📢 Deployment status notification

## Railway Deployment

### Initial Setup

1. **Create Railway Account**: Sign up at [railway.app](https://railway.app)

2. **Create New Project**:
   ```bash
   # Install Railway CLI
   curl -fsSL https://railway.app/install.sh | sh
   
   # Login to Railway
   railway login
   
   # Initialize project
   railway init
   ```

3. **Configure Environment Variables** in Railway Dashboard:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `ANTHROPIC_API_KEY`: Your Anthropic API key
   - `DEFAULT_LLM_PROVIDER`: `openai` or `anthropic`
   - `LOG_LEVEL`: `INFO` (or `DEBUG` for troubleshooting)

4. **Get Railway Credentials** for GitHub Actions:
   ```bash
   # Get your Railway token
   railway whoami
   
   # Get project ID
   railway status
   ```

5. **Configure GitHub Secrets**:
   - Go to your GitHub repository → Settings → Secrets and variables → Actions
   - Add these secrets:
     - `RAILWAY_TOKEN`: Your Railway authentication token
     - `RAILWAY_PROJECT_ID`: Your Railway project ID
     - `RAILWAY_SERVICE_URL`: Your Railway service URL (optional)

### Manual Deployment

```bash
# Deploy to Railway
railway up

# View logs
railway logs

# Open in browser
railway open
```

### Rollback

If a deployment fails or causes issues:

**Option 1: Railway Dashboard**
1. Go to Railway dashboard
2. Navigate to your project
3. Click on "Deployments"
4. Click "Rollback" on a previous successful deployment

**Option 2: Git Revert**
```bash
# Revert the problematic commit
git revert <commit-hash>
git push origin main

# This will trigger automatic redeployment
```

**Option 3: Railway CLI**
```bash
# Redeploy a specific deployment
railway redeploy <deployment-id>
```

## Troubleshooting

### CI/CD Issues

**Problem**: CI checks failing with linting errors
```bash
# Fix locally
ruff check --fix .
black .
git add .
git commit -m "fix: resolve linting issues"
git push
```

**Problem**: Tests failing
```bash
# Run tests locally to debug
pytest -v
pytest tests/test_specific.py -v
```

**Problem**: Type checking errors
```bash
# Run mypy locally
mypy code_review_bot
# Fix type hints in the reported files
```

### Deployment Issues

**Problem**: Railway deployment fails
- Check Railway logs: `railway logs`
- Verify environment variables are set in Railway dashboard
- Ensure `requirements.txt` is up to date
- Check that Python version matches (3.11+)

**Problem**: Health check fails
- Verify the health command works locally: `code-review-bot health`
- Check Railway logs for startup errors
- Ensure all dependencies are installed

**Problem**: API keys not working
- Verify API keys are correctly set in Railway environment variables
- Check that keys are not expired or rate-limited
- Test keys locally with a simple API call

### Getting Help

- **GitHub Issues**: [Report bugs or request features](https://github.com/YOUR_USERNAME/code-review-bot/issues)
- **Railway Docs**: [Railway Documentation](https://docs.railway.app)
- **OpenAI Docs**: [OpenAI API Documentation](https://platform.openai.com/docs)
- **Anthropic Docs**: [Anthropic API Documentation](https://docs.anthropic.com)

## Project Structure

```
code-review-bot/
├── .github/
│   └── workflows/
│       ├── ci.yml          # CI pipeline
│       └── deploy.yml      # CD pipeline
├── code_review_bot/
│   ├── __init__.py
│   ├── cli/               # CLI interface
│   ├── llm/               # LLM provider clients
│   ├── prompts/           # Prompt templates
│   ├── core/              # Core review logic
│   ├── utils/             # Utilities
│   └── config/            # Configuration
├── tests/                 # Test files
├── openspec/              # OpenSpec documentation
├── .env.example           # Environment template
├── .gitignore
├── pyproject.toml         # Project configuration
├── requirements.txt       # Dependencies
├── railway.json           # Railway configuration
├── railway.toml           # Alternative Railway config
├── Procfile               # Process configuration
├── runtime.txt            # Python version
└── README.md              # This file
```

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting (`pytest && ruff check . && black .`)
5. Commit your changes (`git commit -m 'feat: add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Test additions or changes
- `chore:` Build process or auxiliary tool changes

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- OpenAI for GPT models
- Anthropic for Claude models
- Railway for hosting platform
- All contributors and users of this project

## Roadmap

- [x] Basic CLI structure
- [x] Configuration management
- [x] CI/CD pipeline with GitHub Actions
- [x] Railway deployment
- [ ] OpenAI integration
- [ ] Anthropic integration
- [ ] Prompt engineering and templates
- [ ] Git diff parsing
- [ ] Code review logic
- [ ] Support for more LLM providers
- [ ] Web API interface
- [ ] GitHub App integration
- [ ] GitLab integration
- [ ] Slack/Discord notifications

---

Made with ❤️ by the Code Review Bot Team
