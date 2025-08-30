from http.client import responses

from fastapi import (
    FastAPI,
    Query,
    Path,
    Body,
    Cookie,
    Header,
    status,
    Form,
    File,
    UploadFile,
    HTTPException
)
from jwt import InvalidTokenError
from pydantic import  AfterValidator, Field
from typing import Annotated, Any, Optional, Sequence
import random
import jwt
from fastapi.responses import HTMLResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy import create_engine

from watchfiles.run import start_process

from datetime import datetime, time, timedelta, timezone
from uuid import  UUID
import os
from schemas import (
    ModelName,
    Users,
    UserOut,
    FilterParams,
    ItemData,
    Tags,
    Token,
    TokenData
)
from helpers import uploadFile
from passlib.context import CryptContext

app = FastAPI()

@app.get("/")
def read_root():
    return {"msg": "Initial message"}

@app.get("/items/{item_id}", tags=[Tags.items])
async def read_item(item_id: int):
    return {"item Id" : item_id}

@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    if model_name is ModelName.alexnet:
        return {"model name": model_name, "message" : "Deep Learning FTW!"}
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}

    return {"model_name": model_name, "message": "Have some residuals"}


db_fake_users = [ { "name" : "Ashish", "age": 35 } , { "name": "Durga" , "age": 21 }, {"name": "Rohan" , "age": 32} ]

@app.get("/users" , tags=[Tags.users])
async def get_cuser(skip:int = 0, limit: int = 10):
    return db_fake_users[skip:skip+limit]

@app.post("/add-users", tags=[Tags.users])
async def add_items(items: Users):
    return items

@app.get("/items/" , tags=[Tags.items])
async def read_item(q:Annotated[str | None, Query(
    alias="item-query",
    title="Query string",
    description="Query string for the items to search in the database that have a good match",
    min_length=3,
    max_length=50,
    deprecated=True,
)] = None ):
    results = { "items" : [ {"name" : "tv"}, {"name" : "radio"}, {"name" : "news paper"}]}
    if q:
        results.update( {"q": q})
    return results


# Custom Validation

def check_valid_id(id: str):
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError('Invalid ID format, it must start with "isbn-" or "imdb-"')
    return id

data = {
    "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
    "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
    "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2",
}


@app.get("/items-1/" , tags=[Tags.items])
async def read_new_items(
    id: Annotated[str | None, AfterValidator(check_valid_id)] = None,
):
    if id:
        item = data.get(id)
    else:
        id, item = random.choice(list(data.items()))
    return {"id": id, "name": item}


# path parameters and numeric validations

@app.get("/users/{user_id}" , tags=[Tags.users])
async def get_cvuser(
        user_id: Annotated[int, Path(title= "The Id of user to get", description="Provide id of that user which you want to get", le = 1000, gt = 0)],
        size: Annotated[float | None, Query(gt=0, lt=10.5)],
        q: Annotated[str | None , Query(alias="user-query")] = None
):
    results = {"user_id" : user_id}
    if q:
        results.update({"q":q})
    return  results

# body parameters

@app.put("/update_items/{item_id}" , tags=[Tags.items])
async def update_item(
        item_id: Annotated[int, Path(title= "item_id", description="Id of item that you want to fatch", ge = 0, lt = 300)],
        item: Annotated[ItemData, Body(embed=True)],
        user:Users,
        importance: Annotated[int, Body(gt=0)],
        q: str| None = None,

):
    result = {"item_id" : item_id, "importance" : importance}
    if q:
        result.update({"q":q})
    if item:
        result.update({"item": item})
    if user:
        result.update({"user": user})
    return result

# extra datatypes
''' Note: FastAPI automatically assumes that a BaseModel passed as a function parameter should come from the request body. if we not use basemodel we can tell fastapi data comes from body using Body() fuction'''

@app.put("/read-process")
async def read_process(
        process_id: UUID,
        start_dt: Annotated[datetime, Body(...)],
        end_dt: Annotated[datetime, Body(...)],
        process_after: Annotated[timedelta, Body(...)],
        repeat_at: Annotated[time | None, Body()] = None
):
    start_dt = datetime.fromisoformat(str(start_dt))
    end_dt = datetime.fromisoformat(str(end_dt))
    process_after = timedelta(seconds=float(process_after))

    repeat_at_parsed = time.fromisoformat(str(repeat_at)) if repeat_at else None

    start_process = start_dt + process_after
    duration = end_dt - start_process

    return {
        "process_id": process_id,
        "start_datetime": start_dt,
        "end_datetime": end_dt,
        "process_after_seconds": process_after.total_seconds(),
        "repeat_at": repeat_at_parsed,
        "start_process": start_process,
        "duration": duration,
    }

# Cookie Parameters

@app.get("/get_cookie")
async def get_cookie(
        cookie_value: Annotated[str| None, Cookie()] = None,
        user_agent: Annotated[str| None, Header()] = None,
        x_token: Annotated[list[str] | None, Header()] = None
):
    return { "cookie_value": cookie_value, "user_agent": user_agent, "x_token" : x_token }

# Response Model - Return Type

@app.post("/items/create", response_model=ItemData , tags=[Tags.items])
async def create_items(item: ItemData)-> Any:
    return item

@app.post("/items/list", response_model= list[ItemData] , tags=[Tags.items])
async def read_items() -> Any:
    return [
        {"name" : "mobile", "price": 23345.43 },
        {"name" : "laptop", "price" : 34.234}
    ]

@app.post("/users/create", response_model=UserOut, status_code=status.HTTP_201_CREATED, tags=[Tags.users])
async def create_user(user: Users)-> UserOut :
    return user


#Form Data

@app.post("/login-test" , tags=[Tags.users])
async def login_test(
        username: Annotated[str, Form(min_length=3, max_length=30)],
        password: Annotated[str, Form(min_length=3, max_length=30)]
) -> dict:
    return {"username": username}

# upload files

# for small file like 50 K use File
@app.post("/files" , tags=[Tags.file_handling])
async def create_file(
        file: Annotated[bytes, File()],
        fileb: Annotated[UploadFile, File()],
        token: Annotated[str, Form()],
) -> dict:
    return {
        "file_size": len(file),
        "token": token,
        "fileb_content_type": fileb.content_type,
    }

# for images and big files use UploadFile
@app.post("/uploadfile", tags=[Tags.file_handling])
async def upload_file(
        file: Annotated[UploadFile, File(description="A file read as UploadFile")]
) -> dict:
    res = await uploadFile(file)
    print(res["message"])
    return {
        "filename": file.filename,
        "size": file.size
    }

# for multiple files
@app.post("/uploadfiles", status_code=status.HTTP_201_CREATED, tags=[Tags.file_handling])
async def upload_files(
        files: list[UploadFile]
) -> dict[str, list]:
    res = []
    for file in files:
        res.append(file.filename)
        result = await uploadFile(file)
        print("filename: " + result["filename"])
        print("content-type" + result["content-type"])

    return { "filenames" : res }

@app.get("/form", tags=[Tags.file_handling])
async def form() -> HTMLResponse :
    content = """
    <body>
    <form action="/uploadfile/" enctype="multipart/form-data" method="post">
    <h1>single file:</h1>
    <input name="file" type="file">
    <input type="submit">
    </form>
    <form action="/uploadfiles/" enctype="multipart/form-data" method="post">
    <h1>multiple files: </h1>
    <input name="files" type="file" multiple>
    <input type="submit">
    </form>
    </body>
    """
    return HTMLResponse(content)


# Path Operation Configuration

products = {
    0 : { "name": "watch", "description": "this is watch", "price": 10.34, "tax": 12, "tags": [ "watch", "rolex" ], "images": [ { "url": "https://watch.com/", "name": "watch.png" } ] },
    1 : { "name": "mouse", "description": "Dell Mouse", "price": 120.34, "tax": 0, "tags": [ "mouse", "Dell" ], "images": [ { "url": "https://dell.com/", "name": "dell_mouse.jpeg" } ] },
    2 : { "name": "mobile", "description": "Realme", "price": 10000.34, "tax": 0.3, "tags": [], "images": [ { "url": "https://realme.com/", "name": "realme_mob.jpg" } ] }
}

@app.get(
    "/products" ,
    response_model= list[ItemData],
    tags=[Tags.products],
    summary="Get the list of products",
    description="get the items with all information",
    status_code= status.HTTP_200_OK
)
async def product(
        filter_query: Annotated[FilterParams,
        Query(title="queries", alias="queries", description="queries")]
) -> list[dict]:
    items = list(products.values())
    if filter_query.offset <= len(items):
        return items[filter_query.offset: filter_query.offset+filter_query.limit]
    else:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="skip should be less then total no of products "
        )

@app.post(
    "/products/create",
    response_model = ItemData,
    status_code=status.HTTP_201_CREATED,
    tags = [Tags.products],
    summary="create a product"
)
async def create_product(
        product : ItemData
) -> ItemData:
    """
    Create a Product

    params:

     - **name**: each item must have a name
    - **description**: a long description
    - **price**: required
    - **tax**: if the item doesn't have tax, you can omit this
    - **tags**: a set of unique tag strings for this item

    return: same as params

    """
    return product

@app.get(
    "/products/{product_id}",
    response_model=ItemData,
    tags= [Tags.products]
)
async def get_product(product_id: int)-> Any:
    if( product_id in products):
        return products[product_id]
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found!",
            headers = {"X-Error": "There goes my error"}
        )

@app.put("/products/update", tags= [Tags.products])
async def update_product(
        id: Annotated[int | None, Query(
            gt=0,
            lt=300,
            title="product id which product need to update",
            description="product id need to update products"
        )] ,
        product : ItemData
) -> dict:
    if (id in products):
        json_compatible_product_data = jsonable_encoder(product)
        products[id] = json_compatible_product_data
        return products
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found!",
            headers={"X-Error": "There goes my error"}
        )

@app.patch(
    "/products/update_price",
    tags=[Tags.products],
    response_model=ItemData
)
async def update_price(product_id:int, prod : ItemData) -> Any:
    if product_id not in products:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product id " +str(product_id) + " not found",
            headers={"X-Error": "Product id " + str(product_id) + " not found"}
        )
    else:
        stored_item_data = products[product_id]
        stored_prod_model = ItemData(**stored_item_data)
        update_data = prod.dict(exclude_unset=True)
        updated_product = stored_prod_model.copy(update=update_data)
        products[product_id] =  jsonable_encoder(updated_product)
        return updated_product

# Dependencies
from fastapi import Depends
async def common_params( # dep as dict
        q: str | None = None,
        skip:int = 0,
        limit: int  = 100
) -> dict:
    return { "q" : q, "skip" : skip, "limit" : limit}

commonDep = Annotated[dict, Depends(common_params)]

@app.get("/friends", tags=["Dependencies"])
async def get_friends(
        commons: commonDep
) -> dict:
    return commons

@app.get("/photos", tags=["Dependencies"])
async def get_friends(
        commons: commonDep
) -> dict:
    return commons

class CommonQueryParams:
    def __init__(
            self,
            q:str | None = None,
            skip: int | None = 0,
            limit: int | None = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit

chat_list = [{"Ashish", "Good Morning"}, {"Rohit": "Hello"}]

@app.get("/chats", tags=["Dependencies"])
async def chats(
        commons: Annotated[CommonQueryParams, Depends()]
) -> dict:
    res = {}
    if commons.q:
        res.update({"q" : commons.q})

    chat_res = chat_list[commons.skip: commons.skip+ commons.limit]
    res.update({"chats": chat_res})
    return res

# Dependencies in path operation decorators
async def verify_token(x_token: Annotated[str, Header()]):
    if(x_token != "asdfg;lkjh"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="token expired or invalid!"
        )

async def verify_key(key: Annotated[str, Header()]):
    if key != "qwertpoiuy":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="key expired or invalid!"
        )

@app.get(
    "/myauthlist",
    dependencies=[Depends(verify_token), Depends(verify_key)],
    tags=["Dependencies"]
)
async def  my_auth_list() -> list:
    return [ {"name" : "Ashish", "email": "ash@gmail.com"} ]

#+++++++++++++++++++++++++++++++++++++++++++++++++++
# Security - OAuth2
#+++++++++++++++++++++++++++++++++++++++++++++++++++

from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
# python -c "import secrets; print(secrets.token_hex(32))"

SECRET_KEY = "da7775a14810f7f329c7cec99dabd98fccfbd8e668f520dbb20a7ac2559b99b2"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

fake_users = {
    "wtit786" : {
        "name": "Ashish",
        "age": 25,
        "email": "ashishkb@ehostinguk.com",
        "username": "wtit786",
        "disabled": False,
        "created_at": "2025-08-17T17:45:21.052855",
        "hashed_password": "$2b$12$lEBAMeAU7/hHP4C2a2.G6.ZiVd/tbx/CspHS0XFczLeaDtQZz4nhO"
    },
    "Braham786" : {
        "name": "Braham",
        "age": 32,
        "email": "braham321@ehostinguk.com",
        "username": "Braham786",
        "disabled": True,
        "created_at": "2025-08-17T17:45:21.052855",
        "hashed_password": "$2b$12$tBYgPV3iJPqI8Rgg/p7GR.5IjZbCDN84AE3PTsJMdik3Pq2rpl63S"
    }
}
def fake_hash_password(password: str) -> str:
    return "fakehashed" + password

oauth2_schema = OAuth2PasswordBearer(tokenUrl="token")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")

class UserInDB(UserOut):
    hashed_password: str

def verify_password(plain_password, hashed_password) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password)->str:
    return pwd_context.hash(password)

def get_user(db, username:str) -> Optional[UserInDB]:
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)
    return None

# def fake_decode_token(token) -> UserInDB:
#     user = get_user(fake_users, token)
#     return user

def authenticate_user(fake_db, username: str, password: str) -> Any:
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data:dict, expires_delta:timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_schema)]) -> UserOut:
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credential_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credential_exception
    user = get_user(fake_users, username=token_data.username)
    if user is None:
        raise  credential_exception
    return user

async def get_current_active_user(
        current_user: Annotated[UserOut, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user"
        )
    return current_user

@app.post("/token")
async def login(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> Token:
    user = authenticate_user(fake_users, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect username or password",
            headers = {"WWW-Authenticate": "Bearer"}
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username },
        expires_delta = access_token_expires
    )
    return Token(access_token = access_token, token_type="bearer")

@app.get("/logged_in_user", tags=["Authentication"])
async def read_user_me(current_user: Annotated[UserOut, Depends(get_current_active_user)]):
    return current_user

@app.get("/fb-user", tags=["Authentication"])
async def get_fb_users( token: Annotated[str, Depends(oauth2_schema)]) -> dict:
    return { "token": token, "name" : "ashish", "email": "test@gmail.com"}

@app.get("/current_user_info", tags=["Authentication"])
async def current_user_info(
        current_user: Annotated[UserOut, Depends(get_current_active_user)]
) -> list[dict]:
    return [{ "itemId" : 123, "owner" : current_user.username }]

#Use CORSMiddleware
from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins= origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# databases SQL (Relational) Databases - SQLite

from sqlmodel import Session, create_engine, select, SQLModel
from SqliteModel import Hero

sqlite_file_name = "database.db"

sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = { "check_same_thread" : False }

engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@app.post("/heros/create", tags=["SQLiteDB"])
def create_hero( hero: Hero , session: SessionDep) -> Hero:
    session.add(hero)
    session.commit()
    session.refresh(hero)
    return hero

@app.get("/heros", tags=["SQLiteDB"])
def read_heros(
        session: SessionDep,
        offset: int = 0,
        limit: Annotated[int, Query(le=100)] = 100
) -> Sequence[Hero]:
    heros = session.exec(
        select(Hero).offset(offset).limit(limit)
    ).all()
    return heros

@app.get("/heros/{hero_id}", tags=["SQLiteDB"])
def read_hero(
        hero_id: Annotated[int | None, Path(title="hero id", ge=1)],
        session: SessionDep
) -> Hero:
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found for " + str(hero_id) +" id"
        )
    return hero

@app.delete("/heros/{hero_id}" , tags=["SQLiteDB"])
def delete_hero(
        hero_id: Annotated[int | None, Path(title="hero id", ge=1)],
        session: SessionDep
) -> dict:
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found for " + str(hero_id) + " id"
        )
    session.delete(hero)
    session.commit()
    return {"Ok" : True}

# databases SQL (Relational) Databases - MySql

mysql_url = "mysql+pymysql://root:@localhost:3306/mydb"
mysql_engine = create_engine(mysql_url, echo=True)

def get_mysql_session():
    with Session(mysql_engine) as session:
        yield session

MysqlSessionDep = Annotated[Session, Depends(get_mysql_session)]

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    SQLModel.metadata.create_all(mysql_engine)
    #create_db_and_tables()

@app.post("/mysql/heros/create", tags=["MySql DB"])
def create_mysql_hero(
        hero: Hero,
        session: MysqlSessionDep
) -> Hero:
    session.add(hero)
    session.commit()
    session.refresh(hero)
    return hero

@app.get("/mysql/heros", tags=["MySql DB"])
def read_heros(
        session: MysqlSessionDep,
        offset: int = 0,
        limit: Annotated[int, Query(le=100)] = 100
) -> Sequence[Hero]:
    heros = session.exec(
        select(Hero).offset(offset).limit(limit)
    ).all()
    return heros
