# Development Log
## Milestone 1: Initial setup
### 25/10/2026
I have created the repository in Github, with a skeleton folder structure and initial python packages and files used in class 3 as a foundation for this application.

Empty placeholder files are created in the folders as empty folders are ignored by `git`. These will be removed once the application files are created.

Sources: [CC Lab (class 3)](https://github.com/warestack/cc/tree/main/class-3/lab)
```
Commit Links: None
```
## Milestone 2: Application Development
### 01/11/2026
I've added the health check as a router to keep the routes tidy.

I have added an `active` column on the User table so that a user may be deactivated. This will influence login, as we won't allow a deactivated user to be logged in. I was careful not to add this to registration as we want to check all rows in our database for an already registered user.

Sources: [CC Lab (class 4)](https://github.com/warestack/cc/tree/main/class-4)

### 03/11/2026
After drawing my database models on a piece of paper, I think I am ready to create the models for my new tables.
I had to learn how to create related tables with SQLAlchemy.

A few decisions I made:
- Convert all models to use the Declarative Base Class because all documentation now uses this. It is difficult to read and understand the SQLAlchemy docs otherwise.
- Post.body will be `Text` as it may be content of a large size
- Use `func.now()` to get the current UTC time as the default for this function is naive of timezone

Sources:
- [Declarative Base](https://docs.sqlalchemy.org/en/21/orm/declarative_styles.html#orm-explicit-declarative-base)
- [Declare Models](https://docs.sqlalchemy.org/en/21/orm/quickstart.html#declare-models)
- [SQLAlchemy Datatypes](https://docs.sqlalchemy.org/en/21/core/type_basics.html)
- [datetime usage](https://docs.python.org/3/library/datetime.html#examples-of-usage-datetime)

### 03/11/2026
I've added all the other models, and all associations. I did all of the code by looking at the documentation for relationships. I still had errors as I couldn't get the back_populates correct for some reason. I used Claude to help me debug the errors and help with the back_populates settings on the models with associations.

Sources:
- [Association Object](https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html#association-object)

### 06/11/2026
- After some time of trial, error and research, I realise that the validation should occur on the type, so my topics now uses a `Literal` list of topics and I check that the list is not empty.
- I will be using the `FutureDatetime` type from `datetime` for expires_at in my schema as per Pydantic docs.
- I've moved `created_at` to the `Base` class of my model so every table will get this field created.
- Added a seed function to seed topics into the db if they don't exist

Sources:
- [datetime Type docs](https://pydantic.dev/docs/validation/2.0/usage/types/datetime/)

### 07/11/2026
- Returning the topics in a post response returns a Topic object. This needs to change to just the topic names.
- Removed status from Post as this will be calculated on demand and not saved to the database
- Looked at the FastAPI docs to see how optional parameters are declared
- Implemented the get posts endpoint, I want to refactor and create helper methods with the expired posts check

Sources:
- [Optional Parameters](https://fastapi.tiangolo.com/tutorial/query-params/#optional-parameters)

### 08/11/2026
- Added reactions endpoint. It looks complex but I will refactor it
- I'm trying to figur eout how I reflect likes and dislikes in my PostResponse. Still undecided.

### 09/11/2026
- The likes and dislikes are derived from the `UserPostReaction` class and I have added a column_property to count the likes and dislikes and store it as a derived column
- I have also added a reactions_count column property for use in the Most-active post query.

Sources:
- [Using Column Property](https://docs.sqlalchemy.org/en/14/orm/mapped_sql_expr.html#using-column-property)

### 10/11/2026
- I did deep research so I could execute the SQL query for the most-active posts based on topic. I researched joins, order_by (for descending as well) and joins using relationships.
- I also set `echo=True` on my database connection so I could view the SQL executed, so I can verify it manually.
- Using Enums for List of String validations as per FastAPI tutorial

Sources:
- [Joined Load](https://docs.sqlalchemy.org/en/14/tutorial/orm_related_objects.html#joined-load)
- [Stackoverflow - Using order_by desc in SqlAlchemy](https://stackoverflow.com/questions/4186062/sqlalchemy-order-by-descending)
- [Predefined Values](https://fastapi.tiangolo.com/tutorial/path-params/?h=enum#predefined-values)

### 11/11/2026
- Added computed field for Post status in the Pydantic model
- Converting business logic to rules in a dedicated file

Sources:
- [The computed_field decorator](https://pydantic.dev/docs/validation/latest/concepts/fields/#the-computed_field-decorator)

### 17/11/2026
- I used `@pytest.mark.usefixtures` to run fixtures that seed my database with posts, taken from the pytest documentation

Sources:
- [usefixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#usefixtures)

### 18/11/2026
- I was trying to figure out a way to progressively build on my fixtures through each test. Without duplicating the requests. I settled on chaining the fixtures and calling the latest fixture for a given test. This seems to be working, although I may refactor once I finish all of the test cases.

### 21/11/2026
- Getting a fake clock set up was challenging. I used the same model of `dependency_overrides` in the client fixture to accomplish this.
I made the production code rely on an imported `utc_now()` function that returned the current UTC datetime. Then used dependency injection to inject a `FakeClock` class that has a change_now function to change the current time.
- I had to learn Python class creation syntax
- I eventualy had to use AI to debug it as my function calls were not written properly. This was a monir fix and it worked after that.
- Used model serializers to deserialize my topic model from `Topic.name` to a `str` so that I can return a `list` of topics instead of a `dict`.

Sources:
- [Python OOP](https://www.w3schools.com/python/python_oop.asp)
- [Testing Dependencies](https://fastapi.tiangolo.com/advanced/testing-dependencies/#use-the-app-dependency-overrides-attribute)
- [Model Serializers](https://pydantic.dev/docs/validation/dev/concepts/serialization/#model-serializers)

### 23/11/2026
- Strip all whitespace from fields with model_config in schemas. Used for `PostCreate` and `CommentCreate`.

Sources:
- [pydantic.config](https://pydantic.dev/docs/validation/latest/api/pydantic/config/#pydantic.config.ConfigDict.str_strip_whitespace)

### 25/11/2026
- Added cascade delete to parent tables and indexes to foreign keys.

Sources:
- [Cascades](https://docs.sqlalchemy.org/en/21/orm/cascades.html#cascades)

## Milestone 3: Automated testing
### 03/12/2026
I have completed my tests and all 133 tests are passing

### 05/12/2026
- After re-reading the requirements, I see that I missing the requirement that expires_at has to be timezone aware and then I have to convert it to a UTC time once received. There is also a requirement for it to be in the future.
- I came across `AwareDatetime` in the pydantic docs, but I need to find a way to also validate whether the date is in the future.
- Based on 2 articles I have read, I can convert the timezone aware expires_at to UTC and then use a `field_validator` to check if expires_at is in the future. I need to use an `after validator` so expires_at is validated after the initial validation of `AwareDatetime`, convert to `UTC`, then return the new value.

Sources:
- [pydantic.types.AwareDatetime](https://pydantic.dev/docs/validation/latest/api/pydantic/types/#pydantic.types.AwareDatetime)
- [Field Validators](https://pydantic.dev/docs/validation/dev/concepts/validators/#field-validators)
- [Converting a time to UTC in Python](https://www.pythonmorsels.com/converting-to-utc-time/#converting-a-time-to-utc-in-python)

## Milestone 4: Containerisation
### 06/12/2026
- I've had to make changes to the `Dockerfile` used in the week 6 labs to also copy the additional files in the piazza-api.
- I discovered this when I built the image locally and tried to run it. The error was missing files on startup which I debugged with `docker logs piazza-api`.

## Milestone 5: Kubernetes deployment
### 06/12/2026
- Using the week 7 lab as a template for the deployment and service yaml files.
- Researched the `Recreate` deployment strategy for k8s.
- I followed the tutorial on "Configure a Pod to Use a PersistentVolume for Storage" on the kubernetes documentation, link in sources.
- According to the sqlite website, concurrent writes to the sqlite database will result in corruption, so I will only allow one pod at a time to read/write to the database with `ReadWriteOnce`.
- I've set the environment variables in the `deployment.yaml`. I've also setup a kubernetes secret for the `JWT_TOKEN` using their documentation on secrets.

Sources:
- [Week 7 Lab](https://github.com/warestack/cc/blob/main/class-7/lab)
- [Recreate Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#recreate-deployment)
- [Many concurrent writers? → choose client/server](https://www.sqlite.org/whentouse.html)
- [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/)
- [Using environment variables inside of your config](https://kubernetes.io/docs/tasks/inject-data-application/define-environment-variable-container/#using-environment-variables-inside-of-your-config)
- [Managing secrets using kubectl](https://kubernetes.io/docs/tasks/configmap-secret/managing-secret-using-kubectl/)

### 07/12/2026
- Added access control `gid` to my PV and changed `Dockerfile` so the container runs as the user as per labs
- After some research, I see that the persistent storage on a node may get removed because `GKE` may cycle nodes. I looked at persistent storage on `GKE` and found a guide for GKE persistent volumes and provisioning 

Sources:
- [Access Control](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/#access-control)
- [GKE persistent volumes and provisioning](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/persistent-volumes)

### 08/12/2026
I encountered a bug with the secure web browser on cloudshell which does not let me pass my Bearer token in the header of a request. It redirects me.
After consultation wth Stelios, I am now using a public load balancer for my demeonstration. I will have more information in my report.

## TODO
- [x] Update README with tech stack
- [x] Remove placeholder files
- [x] Return topic names instead of topic objects in the PostResponse
- [ ] Add commit IDs to all entries in this file