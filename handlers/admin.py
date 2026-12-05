from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
import os
from dotenv import load_dotenv

load_dotenv()

from database  import get_open_requests, close_request, save_ADMIN_reply
# Импортируем клавиатуру
from keyboards.inline import reply_admin_keyboard


ADMIN_ID = int(os.getenv("ADMIN_ID"))

router = Router()

class AdminReply(StatesGroup):
    admin_reply = State()


@router.message(Command('requests'))
async def requests_list(message: Message):
    if message.from_user.id !=ADMIN_ID:
        return

    rows = await get_open_requests()

    if not rows:
        await message.answer("No open requests.")
        return

    text = "📋 Open requests:\n\n"
    for req_id, name, user_id, problem, created_at in rows:
        text+= (
            f"#{req_id} - {name}\n"
            f"👤{user_id}\n"
            f"📝{problem[:50]}\n"
            f"🕐{created_at}\n\n"
        )

    await message.answer(text)


@router.message(Command("close"))
async def close(message: Message):
    if message.from_user.id !=ADMIN_ID:
        return

    parts=message.text.split()
    if len(parts) !=2:
        await message.answer("Usage /close <request_id>")
        return

    try:
        request_id = int(parts[1])
    except ValueError:
        await message.answer("Request ID must be a number.")
        return

    success = await close_request(request_id)
    if success:
        await message.answer(f"✅Request #{request_id} closed.")
    else:
        await message.answer(f"❌Request #{request_id} not found.")


@router.callback_query(F.data.startswith('reply:'))
async def reply_callback(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer('You are not authorized!', show_alert=True)
        return
    parts = callback.data.split(":")
    user_id = int(parts[1])
    request_id = int(parts[2])
    await state.update_data(user_id=user_id,request_id=request_id)
    await state.set_state(AdminReply.admin_reply)
    await callback.message.answer("Write your reply:")
    await callback.answer()



@router.callback_query(F.data.startswith('close_req'))
async def close_request_callback(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return

    request_id =int(callback.data.split(":")[1])
    user_id = await close_request(request_id)

    if user_id is not None:
    # Меняем сообщение (убираем кнопки и ставим печать CLOSED)
        if callback.message.photo:
            caption = callback.message.caption or ""
            new_text = caption + "\n\n✅ CLOSED"
            await callback.message.edit_caption(caption = new_text, reply_markup=None)
        else:
            new_text = callback.message.text + "\n\n✅ CLOSED"
            await callback.message.edit_text(text=new_text, reply_markup=None)
        await callback.answer("Request closed successfully")

    # Отправляем уведомление пользователю
        try:
            await callback.bot.send_message(
                chat_id=user_id,
                text=f"Your request #{request_id} has been closed by support!"
            )
        except Exception as e:
            print(f"Cloud not notify user: {e}")
    else:
        await callback.answer("Already closed or not found!", show_alert=True)



@router.message(AdminReply.admin_reply)
async def admin_reply(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    data = await state.get_data()
    user_id = data['user_id']
    request_id = data["request_id"]
    await save_ADMIN_reply(request_id,message.text)

    await message.bot.send_message(
        chat_id=user_id,
        text=message.text
    )

    await message.answer('Reply sent!')
    await state.clear()