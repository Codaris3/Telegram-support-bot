from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup




def support_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💬 Submit a request", callback_data='talk')],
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
            [InlineKeyboardButton(text="🔙 Back to Support Center", callback_data='back:support')]
        ]
    )

def faq_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='❓ How do I get started?', callback_data='get_started')],
            [InlineKeyboardButton(text='❓ How can I contact support?', callback_data='contact_support')],
            [InlineKeyboardButton(text='🔙 Back to Support Center', callback_data='back:support')]
        ]
    )


def main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='🛠 Support Center', callback_data='support')]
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