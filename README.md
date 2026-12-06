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
You may choose to build a docker image from this repository, or pull the latest version from the image repository.

### Building the docker image
1. Setup your .env file
Ensure you have your `.env` file. If you don't, you can copy the sample file and modify the variables needed.

    `cp -i .env.example .env`

2. Build the piazza docker image. Specify the version of your new image. In this case, it is `1`.

    `docker build -t piazza-api:1 .`

### Vitual Machine (VM)
#### Pull image from Docker Hub
The image `shane2807/piazza-api:3` is a public image on Docker Hub, you do not need credentials to pull this image.

1. Pull the docker image, we are using version `3`.

    `docker pull "shane2807/piazza-api:3"`

#### Running with docker and persistent storage
1. Create a named volume for your storage, and then run your container with the mounted volume for persistent storage of the database.

    `docker volume create piazza-api-data`

2. Start the container

    ```
    docker run -d --name piazza-api -p 80:8000 --env-file .env \
  --mount type=volume,source=piazza-api-data,target=/data \
  "shane2807/piazza-api:3"
    ```

4. Confirm it is up and running. You may substitute `127.0.0.1` with your VM's external public IP address.

    `curl http://127.0.0.1/health`

6. Stop the container

    `docker stop piazza-api`

7. Remove the container
    `docker rm piazza-api`

##### Troubleshooting
Check logs for your container

    `docker logs piazza-api`