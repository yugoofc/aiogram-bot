from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile

router3 = Router()

# ------

import aiohttp

async def get_product(product_id):
    url = f"https://fakestoreapi.com/products/{product_id}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 404:
                return None
            
            data = await resp.json()
            return data

# ------

@router3.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привет! Я простой бот-магазин.\nВведите команду: /product ID\n\nПример: <b>/product 1</b>",
        parse_mode="HTML"
    )

@router3.message(Command("product"))
async def get_product_cmd(message: Message):
    parts = message.text.strip().split()

    # /product 23 some - example
    if len(parts) != 2:
        await message.answer("Используйте: /product 1")
        return
    
    product_id = parts[1]
    if not product_id.isdigit():
        await message.answer("ID товара должно быть числом")
        return
    
    await message.answer(f'Ишу товар с id: {product_id}')

    try:
        product = await get_product(int(product_id))
    except Exception:
        await message.answer("Не удалось обратиться к серверу")
        return
    
    if product is None:
        await message.answer("Такого товара нет")
        return
    
    title = product.get("title", "Без названия")
    price = product.get("price", "-")
    desc = product.get("description", "Без description")
    category = product.get("category", "Без category")
    image = product.get("image")

    text = (
        f"<b>{title}</b>\n\n"
        f"Категория: <i>{category}</i>\n"
        f"Цена: <b>{price}</b>\n"
        f"{desc}"
    )
    #название изображения
    photo = FSInputFile("no-image.png")
    await message.answer_photo(photo=photo, caption=text, parse_mode="HTML")





