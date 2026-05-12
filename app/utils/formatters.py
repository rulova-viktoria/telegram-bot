from app.services.analyzer import AnalysisResult

def format_single_analysis(result: AnalysisResult)->str:
    keywords=', '.join(f'{w} ({c})' for w,c in result.keywords) or 'не визначено'
    return f"✅ <b>Повідомлення проаналізовано</b>\n\n🧩 Тема: <b>{result.topic}</b>\n🙂 Тональність: <b>{result.sentiment}</b>\n📝 Змістових слів: <b>{result.word_count}</b>\n🔠 Унікальних слів: <b>{result.unique_words}</b>\n🔗 Посилань: <b>{result.links_count}</b>\n❗ Знаків оклику: <b>{result.exclamation_count}</b>\n❓ Знаків питання: <b>{result.question_count}</b>\n\n🔑 <b>Ключові слова:</b>\n{keywords}"

def help_text()->str:
    return ('ℹ️ <b>Довідка</b>\n\nЦей бот призначений для дослідження контенту соціальних мереж.\n\n'
            '<b>Команди:</b>\n/start — запуск\n/help — довідка\n/analyze текст — аналіз тексту\n/report — звіт\n/keywords — ключові слова\n/topics — теми\n/history — історія\n/export — експорт CSV\n/clear — очистити власні дані\n\nТакож можна просто надіслати текст.')
