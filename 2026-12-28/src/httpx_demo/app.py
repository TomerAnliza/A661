from __future__ import annotations

from typing import Annotated, Any, Literal

import httpx
from pydantic import BaseModel, Field

base = "https://httpbin.org"


class Args(BaseModel):
    course: str
    name: str


class Headers(BaseModel):
    Accept: str
    Accept_Encoding: Annotated[str, Field(alias="Accept-Encoding")]
    Host: str
    User_Agent: Annotated[str, Field(alias="User-Agent")]


class AnythingResult(BaseModel):
    args: Args
    headers: Headers
    method: Literal["POST", "GET", "DELETE", "PUT", "OPTIONS", "PATCH"]
    origin: str
    url: str
    data: str
    files: dict[str, Any]
    form: dict[str, Any]
    json_: Annotated[None, Field(alias="json")]


def main():
    res = httpx.get(f"{base}/anything?name=Dana&course=ai_for_devs").raise_for_status()

    data = res.json()

    result = AnythingResult.model_validate(data)

    print(result.url)
    print(result.method)


if __name__ == "__main__":
    main()


import httpx
from pydantic import BaseModel


class User(BaseModel):
    name: str
    skills: list[str]


user = User(name="Dana", skills=["python", "sql"])
response = httpx.post(
    "https://httpbin.org/post",
      json=user.model_dump(),
      
      headers={},
      params={}
      )



 
with httpx.Client(
    base_url="https://httpbin.org",
    headers={"User-Agent": "my-app/1.0"},
    params={"api_key": "demo"},
    timeout=10.0,
) as client:
    first = client.get("/get", params={"page": 1})
    second = client.get("/headers")
    print(first.url)
    print(first.json()["args"])
    print(second.json()["headers"]["User-Agent"])