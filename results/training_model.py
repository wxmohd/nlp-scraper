import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import learning_curve
from sklearn.pipeline import Pipeline
import matplotlib.pyplot as plt
import pickle
import numpy as np

train_df = pd.read_csv('data/bbc_news_train.csv')
test_df = pd.read_csv('data/bbc_news_tests.csv')

pipeline = Pipeline([
    ('vectorizer', CountVectorizer(max_features=5000)),
    ('clf', MultinomialNB())
])

X_train = train_df['Text']
y_train = train_df['Category']

X_test = test_df['Text']
y_test = test_df['Category']
pipeline.fit(X_train, y_train)

accuracy = pipeline.score(X_test, y_test)
print(f"Test accuracy: {accuracy * 100:.2f}%")

train_sizes, train_scores, val_scores = learning_curve(
    pipeline, X_train, y_train, cv=5, n_jobs=-1,
    train_sizes=np.linspace(0.1, 1.0, 10)
)

train_mean = np.mean(train_scores, axis=1)
val_mean = np.mean(val_scores, axis=1)
plt.figure(figsize=(10, 6))
plt.plot(train_sizes, train_mean, label='Training score')
plt.plot(train_sizes, val_mean, label='Validation score')
plt.xlabel('Training examples')
plt.ylabel('Score')
plt.title('Learning Curves')
plt.legend()
plt.grid()
plt.savefig('results/learning_curves.png')
print("Image saved")

with open('results/topic_classifier.pkl', 'wb') as f:
    pickle.dump(pipeline, f)
print("Model Saved")