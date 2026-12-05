# Piazza
## Description
Piazza is a discussion platform where registered users publish posts by topic, react and comment. 

### Tech stack
- Python 3.14
- FastAPI
- SQLAlchemy
- Pydantic
- Uvicorn

## Getting Started
### Prerequisites

### Installation

### Secrets

## Running
`uvicorn main:app --reload`

### Live API Docmentation

## Testing

## Deployment
### Building the docker image
1. Setup your .env file
Ensure you have your `.env` file. If you don't, you can copy the sample file and modify the variables needed.

    `cp -i .env.example .env`

2. Build the piazza docker image. Specify the version of your new image. In this case, it is `1`.

    `docker build -t piazza-api:1 .`

### Vitual Machine (VM)
#### Pushing image to DockerHub
1. Create a repository if you are pushing for the first time. We use he repository name `piazza-api`.
2. Sign in from the VM using a token
    
    ```
    cd ~/piazza-api
    DOCKERHUB_USERNAME=your-docker-id
    PUBLISHED_IMAGE="${DOCKERHUB_USERNAME}/piazza-api:1"
    docker login --username "$DOCKERHUB_USERNAME"
    ```
3. Tag and push the existing image
    
    `docker tag piazza-api:1 "$PUBLISHED_IMAGE"`

4. Upload the tagged image

    `docker push "$PUBLISHED_IMAGE"`

#### Running with docker with persistent storage
The piazza-api as a docker container. You will pull you image version from Dockerhub, create a named volume for your storage, and then run your container with the mounted volume.
1. Pull your image, in this case we pull version `1`.

2. Create a named volume

    `docker volume create piazza-api-data`

3. Start the container

    ```
    docker run -d --name piazza-api -p 80:8000 --env-file .env \
    --mount type=volume,source=piazza-api-data,target=/data \
    piazza-api:1
    ```

4. Confirm it is up and running

    `curl http://127.0.0.1/health`

5. Setup load balancer
6. Stop the container

    `docker stop piazza-api`

##### Troubleshooting
Check logs for your container

`docker logs piazza-api`