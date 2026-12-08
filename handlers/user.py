from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State,StatesGroup
import os
from database import save_request, get_user_requests
from keyboards.inline import (
    support_keyboard, back_to_faq_keyboard, back_to_support_keyboard,
    faq_keyboard, main_keyboard, cancel_keyboard, reply_admin_keyboard
)
from services.ai_service import get_ai_reply
from services.weather_service import get_weather
from services.sheets_service import log_requests_to_sheet
from services.email_service import send_email
from dotenv import load_dotenv

load_dotenv()

router = Router()
ADMIN_ID = int(os.getenv("ADMIN_ID"))


class SupportForm(StatesGroup):
    name = State()
    problem = State()

class AIChat(StatesGroup):
    waiting_for_question = State()

class WeatherForm(StatesGroup):
    waiting_for_city = State()



@router.message(Command('cancel'))
async def process_clear(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('You can start again')


@router.message(Command('start'))
async def start(message: Message):
    await message.answer(
        'Hi,I am your bot and how can I help you?',
        reply_markup=main_keyboard()
    )


@router.message(Command('support'))
async def support(message: Message):
    await message.answer(
        '🛠 Support Center: How can I help you today?',
        reply_markup=support_keyboard()
    )


@router.callback_query(F.data == 'talk')
async def talk_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SupportForm.name)
    await callback.message.edit_text(
        "What is your name?",
        reply_markup=cancel_keyboard()
    )

    await callback.answer()


@router.callback_query(F.data == 'faq')
async def faq_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'Frequently Asked Questions:',
        reply_markup=faq_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == 'get_started')
async def get_started_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'To get started, simply open the bot and type /start',
        reply_markup=back_to_faq_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == 'contact_support')
async def contact_support_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'To contact support just type /support',
        reply_markup=back_to_faq_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith('back:'))
async def back_callback(callback: CallbackQuery):
    target = callback.data.split(':')[1]

    if target == 'main':
        await callback.message.edit_text(
            'Main menu',
            reply_markup=main_keyboard()
        )

    elif target == 'support':
        await callback.message.edit_text(
            '🛠 Support Center: How can I help you today?',
            reply_markup=support_keyboard()
        )
    await callback.answer()


@router.callback_query(F.data == 'support')
async def support_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        '🛠 Support Center: How can I help you today?',
        reply_markup=support_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == 'cancel')
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text('You can start again')
    await callback.answer()


@router.message(Command('id'))
async def get_id(message: Message):
    await message.answer(f"Your ID: {message.from_user.id}")


@router.message(SupportForm.name)
async def process_name(message: Message, state: FSMContext):
    if not message.text or not message.text.isalpha():
        await message.answer('Please enter valid name:')
        return

    await state.update_data(name=message.text)
    await state.set_state(SupportForm.problem)
    await message.answer('Please describe your problem:',
                         reply_markup=cancel_keyboard()
                         )


@router.message(SupportForm.problem)
async def process_problem(message: Message, state: FSMContext):
    if message.photo:
        problem = message.caption.strip() if message.caption else "Photo attached!"
        photo_id = message.photo[-1].file_id

    elif message.text:
        problem = message.text.strip()
        if len(problem)<10:
            await message.answer(
            'Please describe the problem in at least 10 characters,'
            "or send a photo.")
            return
        photo_id = None
    else:
        await message.answer("Please send a text description or photo.")
        return

    await state.update_data(problem = problem, photo_id = photo_id, user_id=message.from_user.id)
    data = await state.get_data()
    user_id = message.from_user.id
    request_id = await save_request(
        user_id=user_id,
        name=data['name'],
        problem=problem,
        photo_id=photo_id,
    )
    if request_id is None:
        await message.answer("Sorry, we have a temporary database problems. Please try again later. /cancel  " )
        await state.clear() #clear the state, to let user start again
        return #RETURN, to do not send it to ADMIN

    await log_requests_to_sheet(
        user_id=user_id,
        name=data['name'],
        problem=problem,
        request_id=request_id
    )

    await send_email(
        to_email=os.getenv("ADMIN_EMAIL"),
        subject=f"New Support Request #{request_id}",
        body=(
            f"New Support Request from {data['name']}!\n\n"
            f"User ID: {user_id}\n"
            f"Problem: {problem}\n"
            f"Please check bot to reply."
        )
    )

    ai_response = await get_ai_reply(problem)
    try:
        if photo_id:
            await message.bot.send_photo(
            chat_id = ADMIN_ID,
            photo = data['photo_id'],
            caption=f'New support request!'
            f"\nName: {data['name']}"
            f"\nProblem: {data['problem']}"
            f"\nUser ID: {user_id}"
            f"\nRequest #{request_id}"
            f"\n\n🤖 AI suggestion: \n{ai_response}",
            reply_markup = reply_admin_keyboard(user_id, request_id),
            )
        else:
            await message.bot.send_message(
            chat_id=ADMIN_ID,
            text=f'New support request!'
            f"\nName: {data['name']}"
            f"\nProblem: {data['problem']}"
            f"\nUser ID: {user_id}"
            f"\nRequest #{request_id}"
            f"\n\n🤖 AI suggestion: \n{ai_response}",
            reply_markup = reply_admin_keyboard(user_id,request_id)
            )

    #If there is no mistake, send the confirmation to user
        await message.answer(
        f"Your name is {data['name']}\nYour problem is {data['problem']}\nOur person will talk to you as soon as possible")
    except Exception as e:
        #we will get here if Telegram API fell
        print(f"Mistake send to admin: {e}")
        await message.answer("Sorry, there was a technical error. We save yuor request, but can't notify the admin yet.")
    await state.clear()


@router.callback_query(F.data == "my_requests")
async def my_requests_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    rows = await get_user_requests(user_id)
    if not rows:
        try:
            await callback.message.edit_text("You have no requests yet.", reply_markup=support_keyboard())
        except TelegramBadRequest:
            pass
        await callback.answer()
        return

    text="📋Your requests:\n\n"
    for req_id, problem, status, created_at, reply in rows:
        if status == 'open': emoji="🟢"
        if status == 'closed': emoji="🔴"
        text += f"#{req_id} {emoji} {status.capitalize()}\n 📝 {problem[:50]}\n🕐 {created_at}\n"
        if reply:
            text += f"💬 Support reply: {reply}\n"
        text += "\n"
    try:
        await callback.message.edit_text(text, reply_markup=back_to_support_keyboard())
    except TelegramBadRequest:
        pass
    await callback.answer()


@router.callback_query(F.data == "ai_chat")
async def ai_chat_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AIChat.waiting_for_question)
    await callback.message.edit_text("🤖You are now chatting with AI. Ask me anything!\n\n To exit just type /cancel",
                            reply_markup=cancel_keyboard())
    await callback.answer()


@router.message(AIChat.waiting_for_question)
async def ai_chat_message(message: Message):
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
    ai_response = await get_ai_reply(message.text)
    await message.answer(ai_response)

    if not ai_response or not ai_response.strip():
        ai_response= "🤖 Sorry, I couldn't generate a response. Please try  again."
    await message.answer(ai_response)


@router.callback_query(F.data == "weather")
async def weather_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(WeatherForm.waiting_for_city)
    await callback.message.edit_text("🌤️ Please enter the name of the city(for example Toronto, New York):",
                                    reply_markup=cancel_keyboard()
                                     )
    await callback.answer()


@router.message(WeatherForm.waiting_for_city)
async def process_weather_city(message: Message, state: FSMContext):
    city=message.text.strip()
    await message.bot.send_chat_action(chat_id=message.chat.id,action="typing")
    weather_info = await get_weather(city)
    await message.answer(weather_info, reply_markup=main_keyboard())
    await state.clear()


@router.message()
async def echo(message: Message):
    if message.text:
        await message.answer(message.text)
