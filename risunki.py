import numpy as np
import pandas as pd
import re
import nltk
import pymorphy3
nltk.download('stopwords')
nltk.download('punkt_tab')
import string
from nltk import FreqDist
import matplotlib.pyplot as plt
from pymorphy3 import MorphAnalyzer
from nltk import sent_tokenize, word_tokenize, regexp_tokenize
from gensim.models import Word2Vec
from gensim.models.word2vec import LineSentence
import re
from razdel import sentenize
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from matplotlib import pyplot as plt
from scipy.signal import savgol_filter
import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv(r"C:\proga\inf_prog\ObshLemAst.csv", encoding='UTF8', sep=",")

#Нижний регистр
df['body_list']  = df['body_list'].str.lower()

#Удаление пунктуации
def remove_punct(text):
    return ''.join(char for char in text if char.isalnum() or char.isspace())
df[["body_list", "dates"]] = df[["body_list", "dates"]].fillna("")
df[['body_list', 'dates']] = df[['body_list', 'dates']].map(remove_punct)
df["dates"] = (
    df["dates"]
    .astype(str)
    .str.replace(" ", ".")
    .str.replace("январь", "01")
    .str.replace("февраль", "02")
    .str.replace("март", "03")
    .str.replace("апрель", "04")
    .str.replace("май", "05")
    .str.replace("июнь", "06")
    .str.replace("июль", "07")
    .str.replace("август", "08")
    .str.replace("сентябрь", "09")
    .str.replace("октябрь", "10")
    .str.replace("ноябрь", "11")
    .str.replace("декабрь", "12")
) 
df["dates"] = df["dates"].astype(str).str[:13] + ":" + df["dates"].astype(str).str[13:]
df["dates"] = df["dates"].astype(str).str[:10] + " " + df["dates"].astype(str).str[11:]
def clean_text(text: str) -> str:

    # Заменяем переносы строк на пробелы
    text = text.replace('\n', ' ')
    # Убираем лишние пробелы
    cleaned_text = re.sub(r'\s+', ' ', text).strip()

    return cleaned_text

df['sentences'] = df['body_list'].astype(str).apply(lambda text:[s.text for s in sentenize(text)])
model_checkpoint = 'cointegrated/rubert-tiny-sentiment-balanced'
tokenizer = AutoTokenizer.from_pretrained(model_checkpoint)
model = AutoModelForSequenceClassification.from_pretrained(model_checkpoint)
if torch.cuda.is_available():
    model.cuda()
    
def estimate_sentiment(messages: list) -> list:
    sentiment_out = []
    for text in messages:
        with torch.no_grad():
            inputs = tokenizer(text, return_tensors='pt', truncation=True, padding=True).to(model.device)
            proba = torch.sigmoid(model(**inputs).logits).cpu().numpy()[0]
            sentiment_out.append(proba.dot([-1, 0, 1]))
    return sentiment_out

sentiments = estimate_sentiment(df["sentences"])
filtered_sentiments = savgol_filter(sentiments, window_length=len(sentiments)//15, polyorder=0)

plt.figure(dpi=150)
plt.plot(filtered_sentiments)
plt.xlabel('Номер предложения')
plt.ylabel('Тональность')
plt.grid()

def ensemble_filter(data: list, n_filters=100, polyorder=0, **savgol_args) -> list:
    """
    Применяет ансамблевый фильтр к вхожным данным

    Parameters:
    data (list): входной массив данных
    n_filters (int, optional): число фильтров участвующих в сглаживании
    """
    filt = 0
    start = len(data)//10
    stop = len(data)//4
    step = (stop-start)//n_filters
    if step == 0:
        step = 1
    # Варьируем размер окна и усредняем результат
    for window_size in range(start, stop, step):
        res = savgol_filter(data, window_length=window_size, polyorder=polyorder, **savgol_args)
        filt += res
    return filt/n_filters

# Произведем фильтрацию сигнала ансамблевым фильтром
filtered_sentiments = ensemble_filter(sentiments, polyorder=0)

# Построим график кривой эмоциональной тональности
plt.figure(dpi=150)
plt.plot(filtered_sentiments)
plt.xlabel('Номер предложения')
plt.ylabel('Тональность')
plt.grid()

df['sentiments'] = sentiments


plt.figure(figsize=(25, 20))
plt.subplot(3, 2, 6)
# Создаем числовую колонку для правильной сортировки дней недели
df['dates'] = pd.to_datetime(df['dates'], dayfirst=True, errors='coerce')
df['day_of_week_ordered'] = df['dates'].dt.dayofweek
df['hour'] = df['dates'].dt.hour
heatmap_data = df.pivot_table(values='sentiments', index='day_of_week_ordered',
                             columns='hour', aggfunc='mean')

# Заполняем пропущенные значения и преобразуем к float
heatmap_data = heatmap_data.reindex(range(7)).fillna(0).astype(float)

# Переименовываем индексы для читаемости
day_names = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
heatmap_data.index = day_names

# Создаем маску для скрытия нулевых значений (если хотим скрыть пустые ячейки)
mask = heatmap_data == 0

sns.heatmap(heatmap_data, cmap='YlOrRd', annot=True, fmt='.1f',
            cbar_kws={'label': 'Средний рейтинг'}, linewidths=0.5,
            mask=mask)  # опционально: скрыть нулевые значения
plt.title('Средний рейтинг: дни недели vs часы', fontsize=14, fontweight='bold')
plt.xlabel('Час дня')
plt.ylabel('День недели')

plt.tight_layout()
plt.show()
# =============================================================================
# #Удаление стоп-слов
# #Импорт стоп-слов из бибилиотеки nltk
# from nltk.corpus import stopwords
# STOPWORDS = set(stopwords.words('russian'))
# # функция, удаляющая стопслова из текстов
# def stopwords(text):
#     return " ".join([word for word in str(text).split() if word not in STOPWORDS])
# # Применим функцию удаления стоп-слов
# df["body_list"] = df["body_list"].apply(stopwords)
# 
# #Удаление высокочастотных слов
# from collections import Counter
# cnt = Counter()
# for text in df["text"].values:
#     for word in text.split():
#         cnt[word] += 1
# =============================================================================
