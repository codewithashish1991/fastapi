import json
from datetime import datetime
from pydantic import BaseModel, field_validator


def get_name_with_age(name : str, age : int):
    return "Your name is " + name +  " and your age is " + str(age) + "."

def process_list(items: list):
    for i in items:
        print(i)

def process_tuples(items_t: tuple[int, int, str], items_s:set[bytes]):
    print("tuple items are:")
    for i in items_t:
        print(i)

    print("set items are:")
    for i in items_s:
        print(i)

def process_dict(items: dict[str, float]):
    for k, v in items.items():
        print( k + "'s price: " + str(v))

class Person:
    def __init__(self, name: str):
        self.name = name

def get_person_name(person : Person):
    return person.name

class Address(BaseModel):
    city: str
    state: str
    country: str

class User(BaseModel):
    id:int
    name: str = "John Doe"
    signup_ts: datetime | None
    friends: list[int] = []
    address: Address

    @field_validator('id')
    def check_id(cls, value):
        if(value > 20):
            raise ValueError("id should be less then 20")
        return value


''' +++++++++++++++++++++++++++++++++++++++++++++++++++ '''

# full_name = get_name_with_age("ashish", 32)
# print(full_name)

# process_list([34, 56, "Ashish", [345, 345], {34, 25, 34} ,(23, 56, "df"), {"name": "ashish", "age": 9}])
# process_tuples((34, 54, "ashish"), {bytes("0101","utf8"), bytes("0sd","utf8")})

#process_dict({"apple": 34.23, "mango" : 36.78})

# per = Person("Ashish")
# print("Hello " + get_person_name(per))

address = Address(city="Saharanpur", state = "UP", country = "India")
external_data = {
    "id": "12",
    "signup_ts": "2017-06-01 12:22",
    "friends": [1, "2"],
    "address": address.model_dump()
}
json_data = json.dumps(external_data)

# user = User(**external_data)
user = User.model_validate_json(json_data)

print("user_id:" + str(user.id))
print("signup_ts:" + str(user.signup_ts.date()))
print("friends:" + str(user.friends))
print("address:" + user.address.city + ", " + user.address.state + ", " + user.address.country)