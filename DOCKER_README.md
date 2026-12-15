# Docker Configuration for CMS AI Gateway

## Quick Start

```bash
# Build the image
docker build -t cms-backend:latest .

# Run locally with environment variables
docker run --rm -p 8000:8000 \
  -e GEMINI_API_KEY=your_key_here \
  cms-backend:latest

# Test health endpoint
curl http://localhost:8000/health
```

## Image Specifications

| Property | Value |
|----------|-------|
| **Base Image** | `python:3.11-slim` |
| **Final Size** | ~252MB |
| **Build Type** | Multi-stage (builder + runtime) |
| **User** | Non-root (appuser, UID 1000) |
| **Exposed Port** | 8000 (configurable via PORT env) |

## Architecture

### Stage 1: Builder
- Installs build tools (gcc, g++)
- Creates Python virtual environment
- Installs all dependencies from `requirements.txt`
- Discarded in final image

### Stage 2: Runtime
- Minimal Python 3.11 slim base
- Only runtime libraries (libpq5)
- Copies virtual environment from builder
- Copies application code
- Runs as non-root user

## Optimizations

✅ **Multi-stage build** - Separates build and runtime dependencies  
✅ **Layer caching** - Requirements installed before code copy  
✅ **Minimal base** - `slim` variant (vs full Debian)  
✅ **No pip cache** - `--no-cache-dir` saves space  
✅ **Virtual environment** - Isolated dependencies  
✅ **.dockerignore** - Excludes unnecessary files  
✅ **Security** - Non-root user execution  
✅ **Health check** - Built-in `/health` endpoint monitoring  

## Files Created

```
cms-backend/
├── Dockerfile                 # Multi-stage optimized build
├── .dockerignore             # Exclude patterns
├── docker-test.sh            # Build verification script
├── .env.railway.example      # Railway variables template
├── DOCKER_README.md          # This file
└── RAILWAY_DEPLOYMENT.md     # Deployment guide
```

## Environment Variables

Required:
- `GEMINI_API_KEY` - Your Gemini API key

Optional (see `.env.railway.example` for full list):
- `PORT` - Server port (default: 8000, Railway auto-injects)
- `HOST` - Bind address (default: 0.0.0.0)
- `DJANGO_API_BASE_URL` - Backend API URL
- `DATABASE_URL` - Database connection string
- `AWS_*` - S3 storage credentials (optional)

## Development

### Local Build & Test
```bash
# Use test script
./docker-test.sh

# Or manually
docker build -t cms-backend:dev .
docker run --rm -p 8000:8000 \
  -e GEMINI_API_KEY=test123 \
  -v $(pwd)/cms_ai:/app \
  cms-backend:dev
```

### Inspect Image
```bash
# View layers
docker history cms-backend:latest

# Check size
docker images cms-backend

# Inspect container
docker run --rm -it cms-backend:latest /bin/bash
```

## Production (Railway)

1. **Push code to repository**
   ```bash
   git add Dockerfile .dockerignore
   git commit -m "Add Docker configuration"
   git push
   ```

2. **Configure Railway**
   - Connect repository in Railway dashboard
   - Set environment variables from `.env.railway.example`
   - Railway auto-detects and builds Dockerfile

3. **Deploy**
   ```bash
   railway up  # Using Railway CLI
   # or push to connected branch for auto-deploy
   ```

See [RAILWAY_DEPLOYMENT.md](./RAILWAY_DEPLOYMENT.md) for detailed instructions.

## Troubleshooting

### Build fails with "gcc not found"
The builder stage includes gcc/g++. If errors occur:
- Check `requirements.txt` dependencies
- Verify package compatibility with Python 3.11

### Container exits immediately
Check logs:
```bash
docker logs <container_id>
```
Common causes:
- Missing `GEMINI_API_KEY`
- Port already in use
- Database path not writable

### Large image size
Current optimized size: ~252MB

If larger:
- Clear Docker build cache: `docker builder prune`
- Check `.dockerignore` is working
- Remove unused dependencies from `requirements.txt`

### Permission errors
Container runs as non-root user (appuser).
Data directory `/app/data` has correct permissions.

For volume mounts, ensure host permissions match UID 1000.

## Health Check

Built-in health check runs every 30 seconds:
```python
GET /health
{
  "status": "ok",
  "gemini_configured": true,
  "s3_configured": false,
  "django_api": "https://..."
}
```

Configured in Dockerfile:
- Interval: 30s
- Timeout: 10s
- Start period: 40s
- Retries: 3

## Security Features

🔒 **Non-root execution** - Runs as `appuser` (UID 1000)  
🔒 **Minimal attack surface** - Only essential packages  
🔒 **No secrets in image** - Use environment variables  
🔒 **Regular base updates** - Pin to `python:3.11-slim`  

## Comparison

| Image Type | Size | Build Time | Use Case |
|------------|------|------------|----------|
| This (optimized) | ~252MB | ~2min | ✅ Production |
| Standard Python | ~800MB | ~3min | Development |
| Alpine-based | ~150MB | ~4min | Advanced (C deps issues) |

## Next Steps

- ✅ Dockerfile created and tested
- ✅ Build verified (252MB)
- ✅ Security hardened (non-root)
- ✅ Health check configured
- 📋 Add database migrations (if using PostgreSQL)
- 📋 Set up CI/CD pipeline
- 📋 Configure monitoring/logging
- 📋 Add Railway deployment

## References

- [Railway Docs](https://docs.railway.app)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
