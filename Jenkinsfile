
pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'vishwaveera24/aws-devops-api'
        EC2_HOST = '52.66.17.133'
    }

    stages {
        stage('Checkout Code') {
            steps {
                checkout scm
            }
        }
        stage('Deploy with Automatic Rollback') {
            steps {
                sshagent(credentials: ['ec2-ssh-key']) {
                    sh '''
                    ssh -o StrictHostKeyChecking=no ubuntu@$EC2_HOST 'bash -s' <<'REMOTE'
                    set -eu
                    IMAGE='vishwaveera24/aws-devops-api:latest'
                    OLD_IMAGE_ID=''

# Save the exact image ID currently running
if sudo docker inspect devops-api >/dev/null 2>&1; then
    OLD_IMAGE_ID=$(sudo docker inspect --format='{{.Image}}' devops-api)
fi

echo "Previous image ID: $OLD_IMAGE_ID"

# Download the new image
sudo docker pull "$IMAGE"

# Replace the running container
sudo docker rm -f devops-api >/dev/null 2>&1 || true
sudo docker run -d --name devops-api -p 80:8000 --restart unless-stopped "$IMAGE"

# Test the new deployment
healthy=0
for attempt in $(seq 1 10); do
    if curl -fsS http://127.0.0.1/health >/dev/null; then
        healthy=1
        break
    fi
    sleep 3
done

if [ "$healthy" -eq 1 ]; then
    echo "New deployment passed HTTP health check."
    exit 0
fi

# Restore the previous image if deployment failed
echo "New deployment failed. Starting rollback..."
sudo docker rm -f devops-api >/dev/null 2>&1 || true

if [ -n "$OLD_IMAGE_ID" ]; then
    sudo docker run -d --name devops-api -p 80:8000 --restart unless-stopped "$OLD_IMAGE_ID"

    rollback_healthy=0
    for attempt in $(seq 1 10); do
        if curl -fsS http://127.0.0.1/health >/dev/null; then
            rollback_healthy=1
            break
        fi
        sleep 3
    done

    if [ "$rollback_healthy" -eq 1 ]; then
        echo "Previous image restored and healthy."
    else
        echo "Rollback started, but its health check failed."
    fi
else
    echo "No previous container image available for rollback."
fi

exit 1
REMOTE
            '''
        }
    }
}
