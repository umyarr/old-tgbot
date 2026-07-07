import json
import os
import re
import zipfile
from datetime import datetime

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS_RAW = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = {
    int(item.strip())
    for item in ADMIN_IDS_RAW.split(",")
    if item.strip().isdigit()
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR = os.path.join(BASE_DIR, "uploads")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
USERS_FILE = os.path.join(BASE_DIR, "users.json")

os.makedirs(SAVE_DIR, exist_ok=True)
os.makedirs(EXPORT_DIR, exist_ok=True)

ASK_NAME = 1


def safe_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r'[\\/*?:"<>|]', "", text)
    text = re.sub(r"\s+", "_", text)
    return text


def build_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def load_users() -> dict:
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return {}


def save_users(data: dict) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def get_saved_name(user_id: int):
    users = load_users()
    return users.get(str(user_id))


def set_saved_name(user_id: int, fio: str) -> None:
    users = load_users()
    users[str(user_id)] = fio
    save_users(users)


def list_uploaded_files() -> list[str]:
    files = []
    for name in os.listdir(SAVE_DIR):
        path = os.path.join(SAVE_DIR, name)
        if os.path.isfile(path):
            files.append(name)
    files.sort()
    return files


def build_zip_archive():
    files = list_uploaded_files()
    if not files:
        return None

    archive_name = f"uploads_{build_timestamp()}.zip"
    archive_path = os.path.join(EXPORT_DIR, archive_name)

    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for filename in files:
            file_path = os.path.join(SAVE_DIR, filename)
            zip_file.write(file_path, arcname=filename)

    return archive_path


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    saved_name = get_saved_name(user_id)

    if saved_name:
        await update.message.reply_text(
            f"Привет! Твоё сохранённое имя: {saved_name}\n\n"
            f"Можешь сразу отправлять фото или файлы.\n"
            f"Если хочешь изменить имя, используй /setname"
        )
    else:
        await update.message.reply_text(
            "Привет! Сначала укажи фамилию и имя.\n\n"
            "Используй команду /setname"
        )


async def setname_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Введи фамилию и имя.\n\n"
        "Например:\n"
        "Иванов Иван"
    )
    return ASK_NAME


async def setname_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fio = update.message.text.strip()

    if len(fio.split()) < 2:
        await update.message.reply_text(
            "Пожалуйста, введи минимум фамилию и имя.\n\n"
            "Например:\n"
            "Иванов Иван"
        )
        return ASK_NAME

    fio_safe = safe_text(fio)
    user_id = update.effective_user.id
    set_saved_name(user_id, fio_safe)

    await update.message.reply_text(
        f"Сохранил имя: {fio_safe} ✅\n\n"
        "Теперь можешь отправлять фото и файлы."
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ок, отменено.")
    return ConversationHandler.END


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    saved_name = get_saved_name(user_id)

    if not saved_name:
        await update.message.reply_text(
            "Сначала укажи фамилию и имя через /setname"
        )
        return

    photo = update.message.photo[-1]
    tg_file = await photo.get_file()

    timestamp = build_timestamp()
    filename = f"{saved_name}_{timestamp}.jpg"
    filepath = os.path.join(SAVE_DIR, filename)

    await tg_file.download_to_drive(filepath)

    await update.message.reply_text(
        f"Фото сохранено ✅\nИмя файла: {filename}"
    )


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    saved_name = get_saved_name(user_id)

    if not saved_name:
        await update.message.reply_text(
            "Сначала укажи фамилию и имя через /setname"
        )
        return

    document = update.message.document
    tg_file = await document.get_file()

    timestamp = build_timestamp()
    original_name = safe_text(document.file_name or "file")
    filename = f"{saved_name}_{timestamp}_{original_name}"
    filepath = os.path.join(SAVE_DIR, filename)

    await tg_file.download_to_drive(filepath)

    await update.message.reply_text(
        f"Файл сохранён ✅\nИмя файла: {filename}"
    )


async def listfiles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("Эта команда только для администратора.")
        return

    files = list_uploaded_files()
    if not files:
        await update.message.reply_text("Папка uploads пока пустая.")
        return

    preview = "\n".join(f"• {name}" for name in files[:20])
    extra = ""
    if len(files) > 20:
        extra = f"\n... и ещё {len(files) - 20} файлов"

    await update.message.reply_text(
        f"Сейчас в uploads: {len(files)} файлов\n\n{preview}{extra}"
    )


async def export_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("Эта команда только для администратора.")
        return

    archive_path = build_zip_archive()
    if not archive_path:
        await update.message.reply_text("Нечего экспортировать: папка uploads пустая.")
        return

    archive_name = os.path.basename(archive_path)
    await update.message.reply_text("Собираю архив и отправляю...")

    with open(archive_path, "rb") as file:
        await context.bot.send_document(
            chat_id=update.effective_chat.id,
            document=file,
            filename=archive_name,
            caption=f"Архив готов: {archive_name}",
        )


async def clear_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("Эта команда только для администратора.")
        return

    files = list_uploaded_files()
    if not files:
        await update.message.reply_text("Папка uploads уже пустая.")
        return

    deleted = 0
    for name in files:
        path = os.path.join(SAVE_DIR, name)
        try:
            os.remove(path)
            deleted += 1
        except OSError:
            pass

    await update.message.reply_text(
        f"Очистка завершена ✅\nУдалено файлов: {deleted}"
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Доступные команды:\n"
        "/start — начать\n"
        "/setname — указать Фамилию и Имя\n\n"
        "Потом можно отправлять фото и файлы."
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is not set")

    app = ApplicationBuilder().token(TOKEN).build()

    name_handler = ConversationHandler(
        entry_points=[CommandHandler("setname", setname_start)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, setname_save)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(name_handler)
    app.add_handler(CommandHandler("listfiles", listfiles))
    app.add_handler(CommandHandler("export", export_files))
    app.add_handler(CommandHandler("clear", clear_files))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    app.run_polling()


if __name__ == "__main__":
    main()
