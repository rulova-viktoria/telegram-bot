from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import FSInputFile, Message
from app.config import settings
from app.database.db import Database
from app.keyboards.main_keyboard import main_keyboard
from app.services.analyzer import ContentAnalyzer
from app.services.report_service import ReportService
from app.utils.formatters import format_single_analysis, help_text

router=Router()
analyzer=ContentAnalyzer(settings.top_keywords_limit)

async def register_user(message: Message, db: Database)->None:
    if message.from_user:
        await db.upsert_user(message.from_user.id, message.from_user.username, message.from_user.first_name)

@router.message(Command('start'))
async def cmd_start(message: Message, db: Database)->None:
    await register_user(message, db)
    await message.answer('👋 <b>Вітаю!</b>\n\nЯ Telegram-бот для дослідження контенту соціальних мереж. Надішліть текст, і я визначу тему, ключові слова та тональність.', reply_markup=main_keyboard())

@router.message(Command('help'))
async def cmd_help(message: Message, db: Database)->None:
    await register_user(message, db); await message.answer(help_text(), reply_markup=main_keyboard())

@router.message(Command('analyze'))
async def cmd_analyze(message: Message, command: CommandObject, db: Database)->None:
    await register_user(message, db)
    text=command.args or ''
    if not text.strip():
        await message.answer('Надішліть текст після команди, наприклад:\n<code>/analyze У соцмережах обговорюють цифрову безпеку...</code>'); return
    await analyze_and_save(message, db, text)

@router.message(Command('report'))
async def cmd_report(message: Message, db: Database)->None:
    await register_user(message, db); await message.answer(ReportService.build_summary_report(await db.get_user_stats(message.from_user.id)))

@router.message(Command('keywords'))
async def cmd_keywords(message: Message, db: Database)->None:
    await register_user(message, db); await message.answer(ReportService.build_keywords_report(await db.get_keywords(message.from_user.id, settings.top_keywords_limit)))

@router.message(Command('topics'))
async def cmd_topics(message: Message, db: Database)->None:
    await register_user(message, db); await message.answer(ReportService.build_topics_report(await db.get_topic_distribution(message.from_user.id)))

@router.message(Command('history'))
async def cmd_history(message: Message, db: Database)->None:
    await register_user(message, db); await message.answer(ReportService.build_history_report(await db.get_history(message.from_user.id, 5)))

@router.message(Command('export'))
async def cmd_export(message: Message, db: Database)->None:
    await register_user(message, db); path=await db.export_user_csv(message.from_user.id)
    if not path: await message.answer('📤 Немає даних для експорту.'); return
    await message.answer_document(document=FSInputFile(path), caption='📤 Експорт історії аналізу у CSV.')

@router.message(Command('clear'))
async def cmd_clear(message: Message, db: Database)->None:
    await register_user(message, db); deleted=await db.clear_user_data(message.from_user.id); await message.answer(f'🧹 Видалено записів: <b>{deleted}</b>.')

@router.message(F.text == '📊 Звіт')
async def button_report(message: Message, db: Database)->None: await cmd_report(message, db)
@router.message(F.text == '🔑 Ключові слова')
async def button_keywords(message: Message, db: Database)->None: await cmd_keywords(message, db)
@router.message(F.text == '🧩 Теми')
async def button_topics(message: Message, db: Database)->None: await cmd_topics(message, db)
@router.message(F.text == '🕘 Історія')
async def button_history(message: Message, db: Database)->None: await cmd_history(message, db)
@router.message(F.text == '📤 Експорт CSV')
async def button_export(message: Message, db: Database)->None: await cmd_export(message, db)
@router.message(F.text == '🧹 Очистити дані')
async def button_clear(message: Message, db: Database)->None: await cmd_clear(message, db)
@router.message(F.text == 'ℹ️ Допомога')
async def button_help(message: Message, db: Database)->None: await cmd_help(message, db)

@router.message(F.text)
async def any_text(message: Message, db: Database)->None:
    await register_user(message, db); await analyze_and_save(message, db, message.text or '')

async def analyze_and_save(message: Message, db: Database, text: str)->None:
    text=text.strip()
    if len(text)<5: await message.answer('Текст занадто короткий для аналізу.'); return
    if len(text)>settings.max_text_length: await message.answer(f'Текст занадто довгий. Максимум: {settings.max_text_length} символів.'); return
    result=analyzer.analyze(text)
    if result.word_count==0: await message.answer('Після очищення тексту не залишилося змістових слів.'); return
    await db.save_message(message.from_user.id, result.to_dict())
    await message.answer(format_single_analysis(result), reply_markup=main_keyboard())

@router.message()
async def fallback(message: Message)->None:
    await message.answer('Я працюю з текстовими повідомленнями. Надішліть текст або /help.')
