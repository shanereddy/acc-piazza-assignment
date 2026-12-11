# Piazza API
## Table of Contents
- [Description](#description)
  - [Tech stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Install Dependencies](#install-dependencies)
  - [Secrets](#secrets)
  - [Running locally](#running-locally)
  - [Access API Documentation](#access-api-documentation)
- [Testing](#testing)
- [Deployment](#deployment)
  - [Building the docker image](#building-the-docker-image)
  - [Virtual Machine (VM)](#virtual-machine-vm)
  - [Kubernetes (GKE) and persistent storage](#kubernetes-gke-and-persistent-storage)

## Description
Piazza is a discussion platform API (Application Programming Interface), where registered users publish posts by topic, react and comment. Users may also retrieve posts.

### Tech stack
- Python 3.14
- FastAPI
- SQLAlchemy
- Pydantic
- Uvicorn
- Docker
- Docker Hub
- Kubernetes (Google Kubernetes Engine)

## Getting Started
### Prerequisites
1. Python `3.14` or later is required to run FastAPI on your computer. If you do not have it installed, you can download it [here](https://www.python.org/downloads/).
2. Docker is also required if you wish to build images or run Docker containers. You may install it with: [Install Docker Engine](https://docs.docker.com/engine/install/).
3. Git is required to clone this repository. [Install Git](https://github.com/git-guides/install-git)
4. Clone this repository with:

    `git clone https://github.com/shanereddy/acc-piazza-assignment.git`

### Install Dependencies
```
cd acc-piazza-assignment
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Secrets
#### Required
Set the JWT secret:

`export JWT_SECRET="secret_key_goes_here"`
> You can generate a secret with: `python -c "import secrets; print(secrets.token_urlsafe(48))"`

#### Optional
If you want to save the database file anywhere other than the default (the root project folder), then set it like below:

`export DATABASE_URL=sqlite:///[new_location]/piazza.db`


### Running locally
`uvicorn main:app --reload`

### Access API Documentation
You can view the Piazza API documentation by going to the address `http://localhost:8000/docs` in your browser.

## Testing
Run all tests:

`.venv/bin/python -m pytest`

Run a single test file:

`.venv/bin/python -m pytest tests/test_health.py`

Run all tests in a directory:

`.venv/bin/python -m pytest tests/schemas/`

## Deployment
You may choose to build a docker image from this repository, or pull the latest version from the Docker Hub image repository.

### Building the docker image
1. Set up your `.env` file
Ensure you have your `.env` file. If you don't, you can copy the sample file and modify the variables needed.

    `cp -i .env.example .env`

2. Build the piazza docker image. Specify the version of your new image. In this case, it is `1`.

    `docker build -t piazza-api:1 .`

### Virtual Machine (VM)
#### Pull image from Docker Hub
The image `shane2807/piazza-api:7` is a public image on Docker Hub; you do not need credentials to pull this image.

1. Pull the Docker image. We are using version `7`.

    `docker pull "shane2807/piazza-api:7"`

> Confirm that the image digest is `sha256:913e747a6794fa14361d815a14996bcb3b94805aa300a8cddf77c918a0424505`

#### Running with docker and persistent storage
1. Create a named volume for your storage, and then run your container with the mounted volume for persistent storage of the database.

    `docker volume create piazza-api-data`

2. Start the container

    ```
    docker run -d --name piazza-api -p 80:8080 --env-file .env \
    --mount type=volume,source=piazza-api-data,target=/data \
    "shane2807/piazza-api:7"
    ```

3. Confirm it is up and running. You may substitute `127.0.0.1` with your VM's external public IP address.

    `curl http://127.0.0.1/health`

#### Clean up
1. Stop the container

    `docker stop piazza-api`

2. Remove the container (Cleanup)
    
    `docker rm piazza-api`

3. Delete the volume
    
    `docker volume rm piazza-api-data`

#### Troubleshooting
Check logs of your container if it does not start up.

`docker logs piazza-api`

### Kubernetes (GKE) and persistent storage
This repository has configuration files in the `k8s/` folder for the deployment, service and persistent volume claim (PVC).

> A prerequisite is that you have a working Google Kubernetes Engine (GKE) cluster with 1 node.

1. Connect to your GKE cluster via Cloud Shell.

2. Clone this repository with:

    `git clone https://github.com/shanereddy/acc-piazza-assignment.git`

3. Create the `JWT_SECRET` secret on the kubernetes cluster

    `kubectl create secret generic piazza-api-secrets --from-literal=jwt-secret='<paste_jwt_secret_here>'`

    > You can generate a secret with: `python -c "import secrets; print(secrets.token_urlsafe(48))"`

    Check if it's created
    
    `kubectl get secrets`

4. Apply the deployment, persistent volume claim and service

    `kubectl apply -f k8s/`

5. Wait for the deployment to roll out

    `kubectl rollout status deployment/piazza-api --timeout=10m`
> Confirm the pods are running with `kubectl get pods -l app=piazza-api`

6. Port forward local port 8080 to port 80 of the service

    `kubectl port-forward service/piazza-api 8080:80`

7. In the Cloud Shell toolbar, click Web Preview → Preview on port 8080. This opens a new browser tab through Google's preview proxy.

8. Keep the base URL and change the path to `/health`. You should see:

    `{"message": "This is the Piazza app. Version 7, everything is ok"}`

9. You may now change the path to `/docs` to access the documentation.

> Sending a Bearer Token in a request header does not work with the Web Preview. So any authenticated endpoints will fail with a CORS error. Use the public load balancer approach below instead.

#### Run a public load balancer (Optional)
1. You can use a public load balancer to access the piazza-api instead of port forwarding.

    ```
    kubectl expose deployment piazza-api --name=piazza-api-public \
    --type=LoadBalancer --port=80 --target-port=8080
    kubectl get service piazza-api-public --watch
    ```

2. Wait for a value in `EXTERNAL-IP` and press `Ctrl+C` to stop watching.

3. You may now access the piazza-api with the `EXTERNAL-IP` in your browser.


#### Clean up
1. If you used port forwarding, stop your port forwarding with `Ctrl+C` on your keyboard.
2. If you created a public load balancer, then you will need to delete it.

    ```
    kubectl delete service piazza-api-public --wait=true --timeout=10m
    ```
    > Confirm it is deleted with `kubectl get services`

3. Exit Cloud Shell.
4. Open Kubernetes Engine → Clusters, find your cluster by its exact name, use ⋮ → Delete and confirm. Wait for the cluster to disappear from the list. Deleting the cluster also removes its worker node and the Deployment and Service inside it.
5. Open Compute Engine → Disks, find the disk created for your persistent volume claim (its name starts with `pvc-`) and delete it.