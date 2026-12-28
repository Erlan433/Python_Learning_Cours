from io import BytesIO
from itertools import count
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from PIL import Image
from pydantic import BaseModel, FiniteFloat

app = FastAPI(title="Первое приложение на FastAPI")
base_dir = Path(__file__).resolve().parent
uploads_dir = base_dir / "uploads"
templates = Jinja2Templates(directory=base_dir / "templates")
app.mount("/static", StaticFiles(directory=base_dir / "static"), name="static")

MAX_IMAGE_SIZE = 5 * 1024 * 1024
IMAGE_EXTENSIONS = {"PNG": ".png", "JPEG": ".jpg"}


class Item(BaseModel):
    name: str
    price: FiniteFloat


class User(BaseModel):
    name: str
    items: list[Item]


class StoredItem(Item):
    id: int


items: dict[int, StoredItem] = {}
next_item_id = count(1)


def find_item(item_id: int) -> StoredItem:
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Элемент не найден.")
    return items[item_id]


@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/user", response_class=HTMLResponse)
def user_page(request: Request):
    user = User(
        name="Анна",
        items=[
            Item(name="Блокнот", price=249.90),
            Item(name="Карандаш", price=45.00),
            Item(name="Пенал", price=399.50),
        ],
    )
    return templates.TemplateResponse(
        request=request, name="user.html", context={"user": user}
    )


@app.get("/items/")
async def list_items() -> list[StoredItem]:
    return list(items.values())


@app.get("/items/{item_id}")
async def read_item(item_id: int) -> StoredItem:
    return find_item(item_id)


@app.post("/items/")
async def create_item(item: Item, response: Response) -> Item:
    item_id = next(next_item_id)
    items[item_id] = StoredItem(id=item_id, name=item.name, price=item.price)
    response.headers["Location"] = app.url_path_for("read_item", item_id=item_id)
    return item


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item) -> StoredItem:
    find_item(item_id)
    updated_item = StoredItem(id=item_id, name=item.name, price=item.price)
    items[item_id] = updated_item
    return updated_item


@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int):
    find_item(item_id)
    del items[item_id]


@app.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html")


def save_image(file: UploadFile) -> str:
    data = file.file.read(MAX_IMAGE_SIZE + 1)
    if len(data) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=413, detail="Размер файла превышает 5 МБ.")

    try:
        with Image.open(BytesIO(data), formats=list(IMAGE_EXTENSIONS)) as image:
            extension = IMAGE_EXTENSIONS[image.format]
            image.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise HTTPException(status_code=415, detail="Выберите корректное изображение PNG или JPG.") from None

    # Имя от клиента не используется при сохранении.
    filename = f"{uuid4().hex}{extension}"
    uploads_dir.mkdir(exist_ok=True)
    with (uploads_dir / filename).open("xb") as destination:
        destination.write(data)
    return filename


@app.post("/upload", response_class=HTMLResponse)
def upload_image(request: Request, file: UploadFile):
    try:
        filename = save_image(file)
    except HTTPException as error:
        return templates.TemplateResponse(
            request=request,
            name="upload.html",
            context={"error": error.detail},
            status_code=error.status_code,
        )
    return templates.TemplateResponse(
        request=request, name="upload.html", context={"filename": filename}
    )
