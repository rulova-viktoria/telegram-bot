import re
from collections import Counter
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple

UKRAINIAN_STOPWORDS = {
    'і','й','та','але','або','що','це','цей','ця','ці','до','у','в','на','з','із','за','для','про','як','не','є','від','по','при','також','був','була','було','були','буде','вони','він','вона','ми','ви','ти','я','їх','його','її','свій','свої','може','можуть','після','перед','над','під','без','ще','вже','лише','тільки','дуже','більш','менш','через','коли','де','хто','який','яка','яке','які','тому','якщо','то','таким','чином','бути','має','мають'
}

TOPIC_DICTIONARIES: Dict[str, List[str]] = {
    'Політика': ['уряд','рада','президент','вибори','партія','депутат','закон','політика','міністр','посол','держав','рішення'],
    'Економіка': ['ціна','ціни','ринок','курс','гривня','долар','євро','податок','бюджет','інфляція','економіка','банк','зарплата','витрати'],
    'Технології': ['технологія','штучний','інтелект','ai','алгоритм','дані','бот','сервер','api','програма','додаток','цифровий','кібер'],
    'Освіта': ['освіта','студент','університет','навчання','викладач','курс','диплом','іспит','лекція','школа','академ'],
    'Суспільство': ['люди','громада','суспільство','волонтер','допомога','місто','мешканці','подія','соціальний','спільнота'],
    'Безпека': ['безпека','загроза','атака','захист','ризик','шахрайство','дані','пароль','токен','кібербезпека','вразливість'],
    'Здоров’я': ['здоров','лікар','медицина','лікування','лікарня','хвороба','пацієнт','психолог','аптека','вакцина'],
    'Реклама': ['знижка','акція','купити','продаж','реклама','замовити','пропозиція','товар','послуга','бренд'],
    'Розваги': ['фільм','музика','гра','концерт','серіал','спорт','матч','турнір','шоу','розваги'],
}
POSITIVE_WORDS = {'добре','покращення','успіх','успішно','позитив','зростання','підтримка','перемога','ефективний','корисний','стабільний','зручно','якісний'}
NEGATIVE_WORDS = {'погано','проблема','ризик','помилка','загроза','атака','криза','падіння','негатив','складно','небезпека','шахрайство','збій'}

@dataclass
class AnalysisResult:
    original_text: str
    clean_text: str
    word_count: int
    unique_words: int
    links_count: int
    exclamation_count: int
    question_count: int
    keywords: List[Tuple[str, int]]
    topic: str
    topic_scores: Dict[str, int]
    sentiment: str
    sentiment_score: int
    def to_dict(self) -> dict:
        data = asdict(self)
        data['keywords'] = [{'word': w, 'count': c} for w, c in self.keywords]
        return data

class ContentAnalyzer:
    url_pattern = re.compile(r'https?://\S+|www\.\S+', re.IGNORECASE)
    non_word_pattern = re.compile(r"[^a-zA-Zа-яА-ЯіїєґІЇЄҐ0-9\s'-]", re.UNICODE)
    def __init__(self, top_keywords_limit: int = 10):
        self.top_keywords_limit = top_keywords_limit
    def clean_text(self, text: str) -> str:
        text = text.strip()
        text = self.url_pattern.sub(' ', text)
        text = text.replace('’', "'").replace('`', "'")
        text = self.non_word_pattern.sub(' ', text)
        return re.sub(r'\s+', ' ', text).lower().strip()
    def tokenize(self, clean_text: str) -> List[str]:
        result=[]
        for token in clean_text.split():
            token=token.strip("-' ")
            if len(token)<3 or token in UKRAINIAN_STOPWORDS or token.isdigit():
                continue
            result.append(token)
        return result
    def extract_keywords(self, tokens: List[str]) -> List[Tuple[str,int]]:
        return Counter(tokens).most_common(self.top_keywords_limit)
    def classify_topic(self, tokens: List[str]) -> Tuple[str, Dict[str,int]]:
        token_text=' '.join(tokens)
        scores={}
        for topic, markers in TOPIC_DICTIONARIES.items():
            scores[topic]=sum(token_text.count(m.lower()) for m in markers if m.lower() in token_text)
        best=max(scores, key=scores.get) if scores else 'Інше'
        return ('Інше' if scores.get(best,0)==0 else best), scores
    def analyze_sentiment(self, tokens: List[str]) -> Tuple[str,int]:
        score=sum(1 for t in tokens if t in POSITIVE_WORDS)-sum(1 for t in tokens if t in NEGATIVE_WORDS)
        if score>0: return 'позитивна', score
        if score<0: return 'негативна', score
        return 'нейтральна', score
    def analyze(self, text: str) -> AnalysisResult:
        original=text.strip(); clean=self.clean_text(original); tokens=self.tokenize(clean)
        keywords=self.extract_keywords(tokens); topic,scores=self.classify_topic(tokens); sentiment,sent_score=self.analyze_sentiment(tokens)
        return AnalysisResult(original, clean, len(tokens), len(set(tokens)), len(self.url_pattern.findall(original)), original.count('!'), original.count('?'), keywords, topic, scores, sentiment, sent_score)
