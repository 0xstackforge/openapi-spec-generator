# deployer - safer version with build caching
git add -A
git commit
git push
ssh atdevs "\
  echo '🚀 Deploying ATDev Services...' &&  cd ATDev-Services &&  echo '🛑 Stopping old containers...' && \
  docker-compose down && \
  echo '📥 Pulling latest changes...' && \
  git stash &&  git pull && \
  echo '▶️ Starting new server instance with build caching...' && \
  docker-compose up -d --build"


exit

echo '🚀 Deploying ATDev Services...' && \
cd ATDev-Services && \
echo '🛑 Stopping old containers...' && \
docker-compose down && \
echo '📥 Pulling latest changes...' && \
git stash && \
git pull && \
echo '▶️ Starting new server instance with build caching...' && \
docker-compose up -d --build
