# End-to-End Python DevOps CI/CD Project

Flask app deployed with GitHub, Jenkins, Docker Hub, Amazon EKS Kubernetes and Nginx.

## Repository structure
```text
python-devops-cicd/
├── app/app.py
├── app/templates/index.html
├── tests/test_app.py
├── k8s/configmap.yaml
├── k8s/deployment.yaml
├── k8s/service.yaml
├── Dockerfile
├── Jenkinsfile
├── requirements.txt
└── README.md
```

## 1. Update Docker Hub username
Replace `YOUR_DOCKERHUB_USERNAME` in `Jenkinsfile` and `k8s/deployment.yaml`.

## 2. Test on Amazon Linux
```bash
sudo dnf install -y python3 python3-pip
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
python app/app.py
```
The app listens on port 5000.

## 3. Test Docker
```bash
docker build -t YOUR_DOCKERHUB_USERNAME/python-devops-app:latest .
docker run -d --name python-demo -p 5000:5000 YOUR_DOCKERHUB_USERNAME/python-devops-app:latest
curl http://localhost:5000/health
docker stop python-demo
docker rm python-demo
```

## 4. Upload to GitHub
Create an empty GitHub repository, then:
```bash
git init
git add .
git commit -m "Initial Python DevOps project"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/python-devops-cicd.git
git push -u origin main
```

## 5. Kubernetes / EKS prerequisites
This sample assumes an Amazon EKS cluster with a managed node group. The Jenkins EC2 instance needs AWS CLI, kubectl, Docker, Git, Python 3 and network access to GitHub, Docker Hub and the EKS API.

Configure Jenkins EC2 AWS access using an IAM instance role, then:
```bash
aws eks update-kubeconfig --region YOUR_AWS_REGION --name YOUR_EKS_CLUSTER
kubectl get nodes
```
The IAM role must be authorized in the EKS cluster access configuration and have Kubernetes RBAC permissions to manage Deployments, Services and ConfigMaps. Updating kubeconfig alone does not grant those permissions.

## 6. Jenkins credentials and job
Install Jenkins Pipeline, Git and Credentials plugins. Ensure the Jenkins build agent has `python3`, `pip`, `git`, `docker`, `aws` and `kubectl`.

Create Jenkins credentials:
- `dockerhub-creds`: Username with password. Use Docker Hub username and an access token as password.
- `eks-kubeconfig`: Secret file containing a kubeconfig for the EKS cluster. The identity must have permission to deploy into the target namespace.

Create a Pipeline job:
- Definition: Pipeline script from SCM
- SCM: Git
- Repository URL: your GitHub repository URL
- Branch: `*/main`
- Script Path: `Jenkinsfile`

For automatic builds on push, configure a GitHub webhook pointing to your reachable Jenkins URL ending in `/github-webhook/`, and enable the GitHub hook trigger in the job. Secure Jenkins with HTTPS before exposing it publicly.

## 7. Pipeline stages
1. Checkout source from GitHub.
2. Install Python dependencies and run pytest.
3. Build Docker image with the Jenkins build number as tag.
4. Push image to Docker Hub.
5. Apply Kubernetes YAML and update the Python Deployment image.
6. Wait for Kubernetes rollout.

## 8. Verify deployment
```bash
kubectl get pods
kubectl get deployments
kubectl get services
kubectl logs deployment/python-app
kubectl get service nginx
```
Wait for the Nginx Service `EXTERNAL-IP` to show the AWS load balancer hostname, then open `http://LOAD_BALANCER_HOSTNAME`.

Test:
- `/` — web page
- `/health` — health check
- `/api` — JSON response

## Notes
- EC2 alone is not a Kubernetes cluster; this example deploys to EKS.
- The Nginx LoadBalancer Service requires the AWS load-balancer integration for EKS.
- Never commit passwords, access tokens or kubeconfig files to GitHub.
- For production, add TLS, restrict network access and pin image versions.
# devops_project
