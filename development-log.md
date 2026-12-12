# Development Log
## Milestone 1: Initial setup
### 25/10/2026
I have created the repository in Github, with a skeleton folder structure and initial python packages and files used in class 3 as a foundation for this application.

Empty placeholder files are created in the folders as empty folders are ignored by `git`. These will be removed once the application files are created.

#### Sources
- [CC Lab (class 3)](https://github.com/warestack/cc/tree/main/class-3/lab)

#### Commit Links
- [Milestone 1: Added project structure, initial packages, gitignore, development log and project README](https://github.com/shanereddy/acc-piazza-assignment/commit/df455555803e27ba9da4b56a663ccac0381cc282)

## Milestone 2: Application Development
### 01/11/2026
I've added the health check as a router to keep the routes tidy.

I have added an `active` column on the User table so that a user may be deactivated. This will influence login, as we won't allow a deactivated user to be logged in. I was careful not to add this to registration as we want to check all rows in our database for an already registered user.

#### Sources
- [CC Lab (class 4)](https://github.com/warestack/cc/tree/main/class-4)

#### Commit Links
- [Setup db, and testing. Added health check route and test.](https://github.com/shanereddy/acc-piazza-assignment/commit/22860e83c6248dc388bec6b86b5e54788d416f30)
- [Moved models to its own file and not a folder](https://github.com/shanereddy/acc-piazza-assignment/commit/e37b3ba1e2830a58b7d25c2fb7024e8015f6d5f6)
- [Schema tests added for User](https://github.com/shanereddy/acc-piazza-assignment/commit/25d56f3f91d66c6adad27e3f352abccde5b08849)
- [JWT Token creation and associated tests. I have also added schema tests for user.](https://github.com/shanereddy/acc-piazza-assignment/commit/3b17db0b17a6bab040f784f31782f0f0f16b8fc7)

### 03/11/2026
After drawing my database models on a piece of paper, I think I am ready to create the models for my new tables.
I had to learn how to create related tables with SQLAlchemy.

A few decisions I made:
- Convert all models to use the Declarative Base Class because all documentation now uses this. It is difficult to read and understand the SQLAlchemy docs otherwise.
- Post.body will be `Text` as it may be content of a large size
- Use `func.now()` to get the current UTC time as the default for this function is naive of timezone

#### Sources
- [Declarative Base](https://docs.sqlalchemy.org/en/21/orm/declarative_styles.html#orm-explicit-declarative-base)
- [Declare Models](https://docs.sqlalchemy.org/en/21/orm/quickstart.html#declare-models)
- [SQLAlchemy Datatypes](https://docs.sqlalchemy.org/en/21/core/type_basics.html)
- [datetime usage](https://docs.python.org/3/library/datetime.html#examples-of-usage-datetime)

#### Commit Links
- [Now using Declarative Base class for models](https://github.com/shanereddy/acc-piazza-assignment/commit/3dc6462e87d2ad8716ee99b07553ecaf5be0d45b)

### 03/11/2026
I've added all the other models, and all associations. I did all of the code by looking at the documentation for relationships. I still had errors as I couldn't get the back_populates correct for some reason. I used Claude to help me debug the errors and help with the back_populates settings on the models with associations.

#### Sources
- [Association Object](https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html#association-object)

#### Commit Links
- [Added post and comments with associations to user](https://github.com/shanereddy/acc-piazza-assignment/commit/c099734574c8836994403b9afb21e1cb2bf68a4a)
- [Working models and associations](https://github.com/shanereddy/acc-piazza-assignment/commit/b23739852302f844ab917086ed3409891a9524cf)
- [Changed string length to match schema](https://github.com/shanereddy/acc-piazza-assignment/commit/1ed421673d4323a9c2ee35d44e2b5c0072ecf5bb)

### 06/11/2026
- After some time of trial, error and research, I realise that the validation should occur on the type, so my topics now uses a `Literal` list of topics and I check that the list is not empty.
- I will be using the `FutureDatetime` type from `datetime` for expires_at in my schema as per Pydantic docs.
- I've moved `created_at` to the `Base` class of my model so every table will get this field created.
- Added a seed function to seed topics into the db if they don't exist

#### Sources
- [datetime Type docs](https://pydantic.dev/docs/validation/2.0/usage/types/datetime/)

#### Commit Links
- [Added schema for Post Creation](https://github.com/shanereddy/acc-piazza-assignment/commit/8f9a6da88d19ff8c04ac9531c0c48227560ca766)
- [Moved created_at to Base model so all tables get this field created.](https://github.com/shanereddy/acc-piazza-assignment/commit/4a4b242ca759c6a0f2ef71e8fe150a66cc4ae485)
- [create topics when app starts up](https://github.com/shanereddy/acc-piazza-assignment/commit/63ad9993a0fb8075202d75a8d431c80af53cd6fe)

### 07/11/2026
- Returning the topics in a post response returns a Topic object. This needs to change to just the topic names.
- Removed status from Post as this will be calculated on demand and not saved to the database
- Looked at the FastAPI docs to see how optional parameters are declared
- Implemented the get posts endpoint, I want to refactor and create helper methods with the expired posts check

#### Sources
- [Optional Parameters](https://fastapi.tiangolo.com/tutorial/query-params/#optional-parameters)

#### Commit Links
- [Added topic to the response and removed status from post](https://github.com/shanereddy/acc-piazza-assignment/commit/48cd051d9ef6876007ee0edc5793aad02f96c561)
- [Added get posts and checks for expired posts](https://github.com/shanereddy/acc-piazza-assignment/commit/c9c0a20be2cca43175c0b63a0bd16154252f7ce8)

### 08/11/2026
- Added reactions endpoint. It looks complex but I will refactor it
- I'm trying to figur eout how I reflect likes and dislikes in my PostResponse. Still undecided.

#### Commit Links
- [Added get post by ID route](https://github.com/shanereddy/acc-piazza-assignment/commit/9035bf5e17b29c2d7ff9ccbcaa8dbc3c4a4a2ce4)
- [Added post reaction](https://github.com/shanereddy/acc-piazza-assignment/commit/e3bbf1d0cf3867feee79968b592bccf8372650fb)

### 09/11/2026
- The likes and dislikes are derived from the `UserPostReaction` class and I have added a column_property to count the likes and dislikes and store it as a derived column
- I have also added a reactions_count column property for use in the Most-active post query.

#### Sources
- [Using Column Property](https://docs.sqlalchemy.org/en/14/orm/mapped_sql_expr.html#using-column-property)

#### Commit Links
- [Added derived columns for like, dislikes and reaction_count](https://github.com/shanereddy/acc-piazza-assignment/commit/f8f8f12267b1ad93f30f2ef71fc0179d1a721ff8)
- [Added POST comments endpoint](https://github.com/shanereddy/acc-piazza-assignment/commit/ede3b6cc6a82b02a0d316352866b995713e3fbe1)

### 10/11/2026
- I did deep research so I could execute the SQL query for the most-active posts based on topic. I researched joins, order_by (for descending as well) and joins using relationships.
- I also set `echo=True` on my database connection so I could view the SQL executed, so I can verify it manually.
- Using Enums for List of String validations as per FastAPI tutorial

#### Sources
- [Joined Load](https://docs.sqlalchemy.org/en/14/tutorial/orm_related_objects.html#joined-load)
- [Stackoverflow - Using order_by desc in SqlAlchemy](https://stackoverflow.com/questions/4186062/sqlalchemy-order-by-descending)
- [Predefined Values](https://fastapi.tiangolo.com/tutorial/path-params/?h=enum#predefined-values)

#### Commit Links
- [Added most-active endpoint](https://github.com/shanereddy/acc-piazza-assignment/commit/4f0be1717da8e0ec4eea1587f5b32da39e0e137a)
- [Converted Literal Type checks to Enums](https://github.com/shanereddy/acc-piazza-assignment/commit/853687e718549b165613cab58c12d992cbd99dbc)

### 11/11/2026
- Added computed field for Post status in the Pydantic model
- Converting business logic to rules in a dedicated file

#### Sources
- [The computed_field decorator](https://pydantic.dev/docs/validation/latest/concepts/fields/#the-computed_field-decorator)

#### Commit Links
- [Added computed_field in schema](https://github.com/shanereddy/acc-piazza-assignment/commit/7249b74300409a7436c0d6d8b71180a84d18fbb9)

### 17/11/2026
- I used `@pytest.mark.usefixtures` to run fixtures that seed my database with posts, taken from the pytest documentation

#### Sources
- [usefixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#usefixtures)

#### Commit Links
- [Added tests up to TC09 and used more fixtures](https://github.com/shanereddy/acc-piazza-assignment/commit/65f3785832aa7cf12f72a8155ed04d2ac0d094c3)

### 18/11/2026
- I was trying to figure out a way to progressively build on my fixtures through each test. Without duplicating the requests. I settled on chaining the fixtures and calling the latest fixture for a given test. This seems to be working, although I may refactor once I finish all of the test cases.

#### Commit Links
- [Started chaining fixtures and finished up to TC12](https://github.com/shanereddy/acc-piazza-assignment/commit/6c0512e53da5cd7743c82677862831576979c587)

### 21/11/2026
- Getting a fake clock set up was challenging. I used the same model of `dependency_overrides` in the client fixture to accomplish this.
I made the production code rely on an imported `utc_now()` function that returned the current UTC datetime. Then used dependency injection to inject a `FakeClock` class that has a change_now function to change the current time.
- I had to learn Python class creation syntax
- I eventualy had to use AI to debug it as my function calls were not written properly. This was a monir fix and it worked after that.
- Used model serializers to deserialize my topic model from `Topic.name` to a `str` so that I can return a `list` of topics instead of a `dict`.

#### Sources
- [Python OOP](https://www.w3schools.com/python/python_oop.asp)
- [Testing Dependencies](https://fastapi.tiangolo.com/advanced/testing-dependencies/#use-the-app-dependency-overrides-attribute)
- [Model Serializers](https://pydantic.dev/docs/validation/dev/concepts/serialization/#model-serializers)

#### Commit Links
- [Added up to TC15](https://github.com/shanereddy/acc-piazza-assignment/commit/c553886703c563f9c00fc359af084a0932ef1def)
- [Added usage of timezone unaware datetime to compare agaist database timezone naive datetime](https://github.com/shanereddy/acc-piazza-assignment/commit/74d6df175ac82f1a7449e07ef248212d89c41686)
- [Added TC16](https://github.com/shanereddy/acc-piazza-assignment/commit/a8a34446a460df779f58144dd4b2cf8cc620da01)
- [Added FakeClock for testing expiry datetimes](https://github.com/shanereddy/acc-piazza-assignment/commit/f6754fe5d4b646dcc4d32e3568e1954e74abad7c)
- [Added TC18 and TC19](https://github.com/shanereddy/acc-piazza-assignment/commit/86a6aae076e5b31dc34e9e5c301b09a3c3f8ae3f)
- [Added model serializer for the Topic Response schema](https://github.com/shanereddy/acc-piazza-assignment/commit/a3dc395103184b1ed545f7ec1379f7b79068e214)

### 23/11/2026
- Strip all whitespace from fields with model_config in schemas. Used for `PostCreate` and `CommentCreate`.

#### Sources
- [pydantic.config](https://pydantic.dev/docs/validation/latest/api/pydantic/config/#pydantic.config.ConfigDict.str_strip_whitespace)

#### Commit Links
- [Added tests and str_strip_whitespace for create schemas](https://github.com/shanereddy/acc-piazza-assignment/commit/2bd5cc9363a662d6dfae97e58199ecaca9b96bac)

### 25/11/2026
- Added cascade delete to parent tables and indexes to foreign keys.

#### Sources
- [Cascades](https://docs.sqlalchemy.org/en/21/orm/cascades.html#cascades)

#### Commit Links
- [Added cascade delete to parent tables](https://github.com/shanereddy/acc-piazza-assignment/commit/8ae09e966715d9dfd9426a74ec4c16c1d8751ce9)

## Milestone 3: Automated testing
### 03/12/2026
I have completed my tests and all 133 tests are passing

#### Commit Links
- [Added tests for create_comment](https://github.com/shanereddy/acc-piazza-assignment/commit/ca9a9b834ef64d5f0e410bffdf8d3ae28618d701)
- [Added tests for most_active_post](https://github.com/shanereddy/acc-piazza-assignment/commit/3ce85fd556c2a01276e6b34e3faabfad39eacb85)
- [Added tests for rules](https://github.com/shanereddy/acc-piazza-assignment/commit/e9e0cb12ef62b13c1c2868ce6749896f6308b28c)
- [Milestone 3: 133 passing tests completed](https://github.com/shanereddy/acc-piazza-assignment/commit/d36d13bfebbb0c03ecc75ebd00a3d4a0a851a8d5)

### 05/12/2026
- After re-reading the requirements, I see that I missing the requirement that expires_at has to be timezone aware and then I have to convert it to a UTC time once received. There is also a requirement for it to be in the future.
- I came across `AwareDatetime` in the pydantic docs, but I need to find a way to also validate whether the date is in the future.
- Based on 2 articles I have read, I can convert the timezone aware expires_at to UTC and then use a `field_validator` to check if expires_at is in the future. I need to use an `after validator` so expires_at is validated after the initial validation of `AwareDatetime`, convert to `UTC`, then return the new value.

#### Sources
- [pydantic.types.AwareDatetime](https://pydantic.dev/docs/validation/latest/api/pydantic/types/#pydantic.types.AwareDatetime)
- [Field Validators](https://pydantic.dev/docs/validation/dev/concepts/validators/#field-validators)
- [Converting a time to UTC in Python](https://www.pythonmorsels.com/converting-to-utc-time/#converting-a-time-to-utc-in-python)

#### Commit Links
- [Now accepting timezone aware expires_at and converting to UTC. Fixed tests and modified code for adjustments.](https://github.com/shanereddy/acc-piazza-assignment/commit/13037247059a084e0356d172098f5cb53597dd87)
- [Added test for specifying the timezone in expires_at](https://github.com/shanereddy/acc-piazza-assignment/commit/f9e3830839e5f878fc38c6cc3fdec939be114233)

## Milestone 4: Containerisation
### 06/12/2026
- I've had to make changes to the `Dockerfile` used in the week 6 labs to also copy the additional files in the piazza-api.
- I discovered this when I built the image locally and tried to run it. The error was missing files on startup which I debugged with `docker logs piazza-api`.

#### Commit Links
- [Added files for docker build and updated README partially](https://github.com/shanereddy/acc-piazza-assignment/commit/aeef9574341480bb2897abc1af299df03b36ea7a)
- [Updated database path to be read from environment variable](https://github.com/shanereddy/acc-piazza-assignment/commit/50a258d5e5c7e704cf4be607b30652eb966d2986)
- [Updated to python 3.14 base image and included all other files needed for the docker image](https://github.com/shanereddy/acc-piazza-assignment/commit/43b3945312aa2043d6490449dd15a3d503e93753)
- [Milestone 4: Setup Dockerfile, dockerignore file and modified the README.](https://github.com/shanereddy/acc-piazza-assignment/commit/dac6f468bf7670b929e1529156535301879d37ae)

## Milestone 5: Kubernetes deployment
### 06/12/2026
- Using the week 7 lab as a template for the deployment and service yaml files.
- Researched the `Recreate` deployment strategy for k8s.
- I followed the tutorial on "Configure a Pod to Use a PersistentVolume for Storage" on the kubernetes documentation, link in sources.
- According to the sqlite website, concurrent writes to the sqlite database will result in corruption, so I will only allow one pod at a time to read/write to the database with `ReadWriteOnce`.
- I've set the environment variables in the `deployment.yaml`. I've also setup a kubernetes secret for the `JWT_TOKEN` using their documentation on secrets.

#### Sources
- [Week 7 Lab](https://github.com/warestack/cc/blob/main/class-7/lab)
- [Recreate Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#recreate-deployment)
- [Many concurrent writers? → choose client/server](https://www.sqlite.org/whentouse.html)
- [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/)
- [Using environment variables inside of your config](https://kubernetes.io/docs/tasks/inject-data-application/define-environment-variable-container/#using-environment-variables-inside-of-your-config)
- [Managing secrets using kubectl](https://kubernetes.io/docs/tasks/configmap-secret/managing-secret-using-kubectl/)

#### Commit Links
- [Added kubernetes deployment and service files. Also added Recreate strategy.](https://github.com/shanereddy/acc-piazza-assignment/commit/b9bf67823790e0975f935c081b1f942f246f688b)
- [Added PV and PVC deployment files](https://github.com/shanereddy/acc-piazza-assignment/commit/f1ea7626ffa2c0a815503723ae90c737b63e6ddb)
- [Configured container for PVC and env secrets](https://github.com/shanereddy/acc-piazza-assignment/commit/3bcaf861a62d0aee927bd43add632b528cbad0c5)

### 07/12/2026
- Added access control `gid` to my PV and changed `Dockerfile` so the container runs as the user as per labs
- After some research, I see that the persistent storage on a node may get removed because `GKE` may cycle nodes. I looked at persistent storage on `GKE` and found a guide for GKE persistent volumes and provisioning 

#### Sources
- [Access Control](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/#access-control)
- [GKE persistent volumes and provisioning](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/persistent-volumes)

#### Commit Links
- [Added access control changes to deployment files and Dockerfile for k8s PV access](https://github.com/shanereddy/acc-piazza-assignment/commit/eaf4f02345a4a68d1c4bd20e67af77791d9c0a4d)
- [Using GKE dynamic persistent storage](https://github.com/shanereddy/acc-piazza-assignment/commit/01e1317b053b18f4b8637a2bcf881ff9b3e935b8)

### 08/12/2026
I encountered a bug with the secure web browser on cloudshell which does not let me pass my Bearer token in the header of a request. It redirects me.
After consultation wth Stelios, I am now using a public load balancer for my demeonstration. I will have more information in my report.

#### Commit Links
- [Issue picked up with '/' in my root routes, seeing if this fixes my endpoints for posts](https://github.com/shanereddy/acc-piazza-assignment/commit/1b63df810ac66a32108bc69722c8df90a78b13b7)
- [Changed to port 8080](https://github.com/shanereddy/acc-piazza-assignment/commit/90c11ac7f5f79c44b79f0059415c012318784681)
- [Changed to version 6](https://github.com/shanereddy/acc-piazza-assignment/commit/ed16548930ef692bdcf84ef51883ca7d879cbc7d)
- [Changed health check text and changed deployment image to version 7](https://github.com/shanereddy/acc-piazza-assignment/commit/1798f6b0e33fb4bb43f350f469e0fa7f1cbd03f5)

### 12/12/2026
I realized that I did not create the k8s service as type `LoadBalancer`, but I did in fact create a Load Balancer manually according to the lab work for my demonstration of data persistence. I am now changing my service file and testing that my deployment stil works as expected. I've used the lecture slides from week 7 as a guide of the config.

#### Sources
- Week 7 Lecture Slides - "Inspecting a service manifest file"

#### Commit links
- [Changed ClusterIP service to LoadBalancer](https://github.com/shanereddy/acc-piazza-assignment/commit/ceab5972dc1a9a69e24b5dcea6eea4e3c2e4b63c)