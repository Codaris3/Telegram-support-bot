import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import CallbackQuery
from aiogram import F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from database import init_db, save_request, get_open_requests, close_request, get_user_requests, save_ADMIN_reply
import os
from dotenv import load_dotenv
from ai_service import get_ai_reply
from weather_service import get_weather
from sheets_service import log_requests_to_sheet
from email_service import send_email

load_dotenv()

TOKEN = os.getenv("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

ADMIN_ID = int(os.getenv("ADMIN_ID"))

class SupportForm(StatesGroup):
    name = State()
    problem = State()

class AdminReply(StatesGroup):
    admin_reply = State()

class AIChat(StatesGroup):
    waiting_for_question = State()

class WeatherForm(StatesGroup):
    waiting_for_city = State()

def support_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💬 Talk to me", callback_data='talk')],
            [InlineKeyboardButton(text="🤖 AI assistant", callback_data='ai_chat')],
            [InlineKeyboardButton(text="🌤️ Weather", callback_data="weather")],
            [InlineKeyboardButton(text="❓ FAQ", callback_data='faq')],
            [InlineKeyboardButton(text="📋 My requests", callback_data='my_requests')],
            [InlineKeyboardButton(text="🔙 Back", callback_data='back:main')]

        ]
    )


def back_to_faq_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='🔙 Back to FAQ', callback_data='faq')]
        ]
    )


def back_to_support_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Back to support keyboard", callback_data='back:support')]
        ]
    )

def faq_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='❓ How do I get started?', callback_data='get_started')],
            [InlineKeyboardButton(text='❓ How can I contact support?', callback_data='contact_support')],
            [InlineKeyboardButton(text=' Back', callback_data='back:support')]
        ]
    )


def main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='🆘 Support', callback_data='support')]
        ]
    )


def cancel_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='❌Cancel', callback_data='cancel')]
        ]
    )


def reply_admin_keyboard(user_id, request_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='💬Reply',callback_data=f"reply:{user_id}:{request_id}")],
            [InlineKeyboardButton(text="❌Close request", callback_data = f"close_req:{request_id}")]
            ])




@dp.message(Command('cancel'))
async def process_clear(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('You can start again')


@dp.message(Command('start'))
async def start(message: Message):
    await message.answer(
        'Hi,I am your bot and how can I help u?',
        reply_markup=main_keyboard()
    )


@dp.message(Command('support'))
async def support(message: Message):
    await message.answer(
        'You do not have to go through this alone, and I am here for you whenever you want to talk',
        reply_markup=support_keyboard()
    )


@dp.callback_query(F.data == 'talk')
async def talk_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SupportForm.name)
    await callback.message.edit_text(
        "What is your name?",
        reply_markup=cancel_keyboard()
    )

    await callback.answer()


@dp.callback_query(F.data == 'faq')
async def faq_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'Frequently Asked Questions:',
        reply_markup=faq_keyboard()
    )
    await callback.answer()


@dp.callback_query(F.data == 'get_started')
async def get_started_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'To get started, simply open the bot and type /start',
        reply_markup=back_to_faq_keyboard()
    )
    await callback.answer()


@dp.callback_query(F.data == 'contact_support')
async def contact_support_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'To contact support just type /support',
        reply_markup=back_to_faq_keyboard()
    )
    await callback.answer()


@dp.callback_query(F.data.startswith('back:'))
async def back_callback(callback: CallbackQuery):
    target = callback.data.split(':')[1]

    if target == 'main':
        await callback.message.edit_text(
            'Main menu',
            reply_markup=main_keyboard()
        )

    elif target == 'support':
        await callback.message.edit_text(
            'You do not have to go through this alone, and I am here for you whenever you want to talk',
            reply_markup=support_keyboard()
        )
    await callback.answer()


@dp.callback_query(F.data == 'support')
async def support_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        'You do not have to go through this alone, and I am here for you whenever you want to talk',
        reply_markup=support_keyboard()
    )
    await callback.answer()


@dp.callback_query(F.data == 'cancel')
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text('You can start again')
    await callback.answer()


@dp.message(Command('id'))
async def get_id(message: Message):
    await message.answer(f"Your ID: {message.from_user.id}")


@dp.message(SupportForm.name)
async def process_name(message: Message, state: FSMContext):
    if not message.text or not message.text.isalpha():
        await message.answer('Please enter valid name:')
        return

    await state.update_data(name=message.text)
    await state.set_state(SupportForm.problem)
    await message.answer('Please describe your problem:',
                         reply_markup=cancel_keyboard()
                         )


@dp.message(Command('requests'))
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


@dp.message(Command("close"))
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


@dp.callback_query(F.data.startswith('reply:'))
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


@dp.callback_query(F.data.startswith('close_req'))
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
            await bot.send_message(
                chat_id=user_id,
                text=f"Your request #{request_id} has been closed by support!"
            )
        except Exception as e:
            print(f"Cloud not notify user: {e}")
    else:
        await callback.answer("Already closed or not found!", show_alert=True)



@dp.message(SupportForm.problem)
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
            await bot.send_photo(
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
            await bot.send_message(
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



@dp.message(AdminReply.admin_reply)
async def admin_reply(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    data = await state.get_data()
    user_id = data['user_id']
    request_id = data["request_id"]
    await save_ADMIN_reply(request_id,message.text)

    await bot.send_message(
        chat_id=user_id,
        text=message.text
    )

    await message.answer('Reply sent!')
    await state.clear()


@dp.callback_query(F.data == "my_requests")
async def my_requests_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    rows = await get_user_requests(user_id)
    if not rows:
        await callback.message.edit_text("You have no requests yet.", reply_markup=support_keyboard())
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
    await callback.message.edit_text(text, reply_markup=back_to_support_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "ai_chat")
async def ai_chat_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AIChat.waiting_for_question)
    await callback.message.edit_text("🤖You are now chatting with AI. Ask me anything!\n\n To exit just type /cancel",
                            reply_markup=cancel_keyboard())
    await callback.answer()


@dp.message(AIChat.waiting_for_question)
async def ai_chat_message(message: Message):
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    ai_response = await get_ai_reply(message.text)
    await message.answer(ai_response)


@dp.callback_query(F.data == "weather")
async def weather_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(WeatherForm.waiting_for_city)
    await callback.message.edit_text("🌤️ Please enter the name of the city(for example Toronto, New York):",
                                    reply_markup=cancel_keyboard()
                                     )
    await callback.answer()


@dp.message(WeatherForm.waiting_for_city)
async def process_weather_city(message: Message, state: FSMContext):
    city=message.text.strip()
    await bot.send_chat_action(chat_id=message.chat.id,action="typing")
    weather_info = await get_weather(city)
    await message.answer(weather_info, reply_markup=main_keyboard())
    await state.clear()


@dp.message()
async def echo(message: Message):
    if message.text:
        await message.answer(message.text)


async def main():
    print("Bot is running...")
    await bot.get_me()
    print("Token is working!")
    await init_db()
    print("Database is ready!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())