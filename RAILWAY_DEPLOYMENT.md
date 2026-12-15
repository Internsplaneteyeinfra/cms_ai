# Railway Deployment Guide

This guide covers deploying the CMS AI Gateway to Railway using the optimized Docker image.

## Image Details

- **Base Image**: `python:3.11-slim`
- **Final Size**: ~252MB
- **Architecture**: Multi-stage build (builder + runtime)
- **Security**: Runs as non-root user (appuser)
- **Optimizations**:
  - Minimal dependencies (only runtime libs)
  - Virtual environment isolation
  - Layer caching for faster rebuilds
  - .dockerignore to exclude unnecessary files

## Prerequisites

1. Railway account ([railway.app](https://railway.app))
2. Git repository connected to Railway
3. Required environment variables configured

## Environment Variables

Configure these in Railway dashboard under **Variables**:

### Required
```
GEMINI_API_KEY=your_gemini_api_key
```

### Optional (with defaults)
```
# API Configuration
DJANGO_API_BASE_URL=https://solar-backend-production-e9a8053f.up.railway.app
GEMINI_MODEL=gemini-3.5-flash-lite

# Server Configuration
HOST=0.0.0.0
PORT=8000  # Railway will inject this automatically

# Database (SQLite by default)
DATABASE_URL=sqlite+aiosqlite:///./data/ai_gateway.db

# Request Limits
MAX_IMAGES=6
MAX_IMAGE_BYTES=10485760
REQUEST_TIMEOUT_SEC=90.0

# AWS S3 (Optional - for image storage)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=
AWS_S3_REGION_NAME=ap-south-1
AWS_S3_PREFIX=ai-evidence/
```

## Deployment Steps

### Method 1: Automatic (GitHub/GitLab)

1. **Connect Repository**
   ```bash
   # Push your code to GitHub/GitLab
   git add Dockerfile .dockerignore
   git commit -m "Add optimized Docker configuration"
   git push origin main
   ```

2. **Create Railway Project**
   - Go to [railway.app/new](https://railway.app/new)
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway will auto-detect the Dockerfile

3. **Configure Environment**
   - Navigate to project → Variables
   - Add `GEMINI_API_KEY` and other required variables
   - Railway automatically sets `PORT`

4. **Deploy**
   - Railway builds and deploys automatically
   - Monitor build logs in the dashboard
   - Access your app at the generated Railway URL

### Method 2: Railway CLI

1. **Install Railway CLI**
   ```bash
   npm install -g @railway/cli
   # or
   brew install railway
   ```

2. **Login and Initialize**
   ```bash
   cd /home/sid/cms-backend
   railway login
   railway init
   ```

3. **Link or Create Project**
   ```bash
   railway link  # Link existing project
   # or
   railway init  # Create new project
   ```

4. **Set Environment Variables**
   ```bash
   railway variables set GEMINI_API_KEY=your_key_here
   railway variables set DJANGO_API_BASE_URL=your_url
   ```

5. **Deploy**
   ```bash
   railway up
   ```

## Dockerfile Features

### Multi-Stage Build
- **Stage 1 (Builder)**: Installs dependencies with build tools
- **Stage 2 (Runtime)**: Copies only necessary files, minimal footprint

### Security
- Runs as non-root user (`appuser`, UID 1000)
- No unnecessary packages in final image
- Read-only where possible

### Health Check
Built-in health check hits `/health` endpoint:
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3
```

## Verifying Deployment

1. **Health Check**
   ```bash
   curl https://your-app.railway.app/health
   ```
   
   Expected response:
   ```json
   {
     "status": "ok",
     "gemini_configured": true,
     "s3_configured": false,
     "django_api": "https://..."
   }
   ```

2. **Check Logs**
   ```bash
   railway logs
   ```

3. **Monitor Metrics**
   - CPU, Memory, Network in Railway dashboard
   - Image size optimized for fast cold starts

## Local Testing

Test the Docker image locally before deploying:

```bash
# Build image
docker build -t cms-backend:local .

# Run with environment variables
docker run --rm -p 8000:8000 \
  -e GEMINI_API_KEY=your_key \
  -e DJANGO_API_BASE_URL=http://localhost:8080 \
  cms-backend:local

# Test health endpoint
curl http://localhost:8000/health

# View logs
docker logs <container_id>
```

## Troubleshooting

### Build Fails
- Check Docker build logs in Railway dashboard
- Verify `requirements.txt` is valid
- Ensure all dependencies are compatible with `python:3.11-slim`

### App Won't Start
- Verify `GEMINI_API_KEY` is set
- Check logs for missing environment variables
- Ensure PORT is not hardcoded (Railway injects it)

### Database Issues
- SQLite default: data persists in `/app/data`
- For production: consider PostgreSQL (Railway provides)
- Update `DATABASE_URL` for PostgreSQL:
  ```
  postgresql+asyncpg://user:pass@host:5432/dbname
  ```

### High Memory Usage
- Current image is optimized at ~252MB
- Monitor in Railway metrics
- Consider using smaller images if needed

## Continuous Deployment

Railway automatically redeploys on:
- Git push to connected branch
- Environment variable changes
- Manual redeploy via dashboard/CLI

## Performance Optimization

The Dockerfile includes:
- ✅ Layer caching for dependencies
- ✅ Multi-stage build to reduce size
- ✅ Minimal base image (`slim` variant)
- ✅ No cache for pip installs
- ✅ Virtual environment isolation
- ✅ Proper .dockerignore configuration

## Cost Optimization

- Slim image = faster deploys = lower costs
- 252MB vs typical 800MB+ Python images
- Faster cold starts on Railway's platform

## Support

- Railway Docs: https://docs.railway.app
- FastAPI Docs: https://fastapi.tiangolo.com
- Project Issues: Create an issue in the repository
