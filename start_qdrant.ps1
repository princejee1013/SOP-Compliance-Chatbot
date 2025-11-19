# Start Qdrant Vector Database (self-hosted)
# Run this before using the chatbot

Write-Host "🚀 Starting Qdrant Vector Database..." -ForegroundColor Green

# Check if Docker is running
$dockerRunning = docker info 2>$null
if (-not $dockerRunning) {
    Write-Host "❌ Docker is not running!" -ForegroundColor Red
    Write-Host "Please start Docker Desktop first." -ForegroundColor Yellow
    exit 1
}

# Check if Qdrant container already exists
$containerExists = docker ps -a --filter "name=qdrant" --format "{{.Names}}"

if ($containerExists) {
    Write-Host "📦 Qdrant container exists. Starting..." -ForegroundColor Yellow
    docker start qdrant
} else {
    Write-Host "📦 Creating new Qdrant container..." -ForegroundColor Cyan
    docker run -d `
        --name qdrant `
        -p 6333:6333 `
        -p 6334:6334 `
        -v ${PWD}/data/qdrant_storage:/qdrant/storage `
        qdrant/qdrant
}

# Wait a moment for Qdrant to start
Start-Sleep -Seconds 3

# Check if Qdrant is responding
try {
    $response = Invoke-WebRequest -Uri "http://localhost:6333/collections" -UseBasicParsing -ErrorAction Stop
    Write-Host "✅ Qdrant is running!" -ForegroundColor Green
    Write-Host "   Dashboard: http://localhost:6333/dashboard" -ForegroundColor Cyan
    Write-Host "   API: http://localhost:6333" -ForegroundColor Cyan
} catch {
    Write-Host "⚠️  Qdrant may still be starting up..." -ForegroundColor Yellow
    Write-Host "   Check status: docker logs qdrant" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "🎯 Next steps:" -ForegroundColor Green
Write-Host "   1. Add PDFs to: data/sop_documents/" -ForegroundColor White
Write-Host "   2. Run: python load_sops.py" -ForegroundColor White
Write-Host "   3. Run: streamlit run app.py" -ForegroundColor White
