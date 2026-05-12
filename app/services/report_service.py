from typing import Dict, List
class ReportService:
    @staticmethod
    def build_summary_report(stats: Dict)->str:
        if stats['total']==0: return '📊 <b>Звіт поки порожній</b>\n\nНадішліть кілька текстів для аналізу.'
        topic_lines='\n'.join(f"• {i['topic']}: {i['count']}" for i in stats['topics']) or '• Немає даних'
        sent_lines='\n'.join(f"• {i['sentiment']}: {i['count']}" for i in stats['sentiments']) or '• Немає даних'
        return f"📊 <b>Загальний звіт аналізу контенту</b>\n\nКількість повідомлень: <b>{stats['total']}</b>\nЗмістових слів: <b>{stats['words']}</b>\nСума унікальних слів: <b>{stats['unique_words']}</b>\nПосилань: <b>{stats['links']}</b>\n\n🧩 <b>Теми:</b>\n{topic_lines}\n\n🙂 <b>Тональність:</b>\n{sent_lines}"
    @staticmethod
    def build_keywords_report(keywords: List[Dict])->str:
        if not keywords: return '🔑 Ключові слова відсутні. Спочатку надішліть текст.'
        return '🔑 <b>Найчастіші ключові слова</b>\n\n'+'\n'.join(f"{n}. <b>{i['word']}</b> — {i['count']}" for n,i in enumerate(keywords,1))
    @staticmethod
    def build_topics_report(topics: List[Dict])->str:
        if not topics: return '🧩 Тематичний розподіл порожній.'
        total=sum(i['count'] for i in topics)
        return '🧩 <b>Розподіл повідомлень за темами</b>\n\n'+'\n'.join(f"• <b>{i['topic']}</b>: {i['count']} ({i['count']/total*100:.1f}%)" for i in topics)
    @staticmethod
    def build_history_report(history: List[Dict])->str:
        if not history: return '🕘 Історія порожня.'
        lines=[]
        for i in history:
            text=i['original_text'][:80]+('...' if len(i['original_text'])>80 else '')
            lines.append(f"#{i['id']} | {i['topic']} | {i['sentiment']}\n«{text}»")
        return '🕘 <b>Останні проаналізовані повідомлення</b>\n\n'+'\n\n'.join(lines)
