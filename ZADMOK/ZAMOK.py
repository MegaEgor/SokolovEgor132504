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


df = pd.read_csv(r"C:\Users\Oksana\SokolovE\zamok.test", encoding='UTF8', sep="\t")
df.head(10)

#Нижний регистр
df['text']  = df['text'].str.lower()
df['text'].head()

#Удаление пунктуации
def remove_punct(text):
    alt = []
    for char in text:
        if char.isalnum() or char.isspace():
            alt.append(char)
        elif char == "`":
            alt.append("д")
    return ''.join(alt)

df['text'] = df['text'].apply(remove_punct)

#Удаление стоп-слов
#Импорт стоп-слов из бибилиотеки nltk
from nltk.corpus import stopwords
STOPWORDS = set(stopwords.words('russian'))
# функция, удаляющая стопслова из текстов
def stopwords(text):
    return " ".join([word for word in str(text).split() if word not in STOPWORDS])
# Применим функцию удаления стоп-слов
df["text"] = df["text"].apply(stopwords)

from pymorphy3 import MorphAnalyzer
from nltk import sent_tokenize, word_tokenize, regexp_tokenize

def tokenization(text):
    text = text.split()
    return text
# Passing the function to 'text_rare' and store into'text_token'
df['text'] = df['text'].apply(lambda x: tokenization(x.lower()))

def tokenize_lemmas(sent, morph=MorphAnalyzer()):
    return [morph.parse(tok)[0].normal_form for tok in sent]
df["text"] = df["text"].map(lambda x: " ".join(tokenize_lemmas(x)))


w2v_model = Word2Vec(
    min_count=10,
    window=4,
    vector_size=300,
    negative=10,
    alpha=0.03,
    min_alpha=0.0007,
    sample=6e-5,
    sg=1)

#Получаем лист слов
from nltk.tokenize import sent_tokenize
from gensim.utils import simple_preprocess

class MySentences(object):
    def __init__(self, docs):
        self.corpus = docs
    def __iter__(self):
        for doc in self.corpus:
            if isinstance(doc, list):
                doc = " ".join([str(item) for item in doc])
            doc_sentences = sent_tokenize(doc)
            for sent in doc_sentences:
                yield simple_preprocess(sent) # yields a tokenized 
                
sentences = MySentences(df['text'].tolist())
w2v_model.build_vocab(sentences)
w2v_model.train(sentences, total_examples=w2v_model.corpus_count, epochs=6, report_delay=1)
w2v_model.wv.most_similar(positive=["задмокнуть"], topn=35)