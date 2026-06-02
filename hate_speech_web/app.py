from flask import Flask, render_template, request
import re
import nltk
from nltk.tokenize import word_tokenize
from datetime import datetime

nltk.download('punkt')

app = Flask(__name__)

# Hate words
hate_words = {
    "english": ["hate", "kill", "stupid", "terrorist", "idiot", "dumb"],
    "hinglish": ["madarchod", "bhenchod", "gandu", "bhak", "chutiya", "teri", "maa", "ka"]
}

# Preprocessing
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    return word_tokenize(text)

# Detect
def detect_hate_speech(text):
    tokens = preprocess_text(text)
    detected = []

    for word in tokens:
        for lang in hate_words:
            if word in hate_words[lang]:
                detected.append((word, lang))
    return detected

# Censor
def censor_text(original_text):
    words = word_tokenize(original_text)
    censored_words = []

    for word in words:
        word_clean = re.sub(r'[^\w\s]', '', word).lower()
        is_hate = any(word_clean in hate_words[lang] for lang in hate_words)
        if is_hate:
            censored = "*" * len(word)
            censored_words.append(censored)
        else:
            censored_words.append(word)

    return " ".join(censored_words)

# Save to file
def save_to_file(username, original, censored, detected):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = "-" * 30

    with open("hate_logs.txt", "a", encoding="utf-8") as file:
        file.write(f"{line}\n")
        file.write(f"Date: {timestamp}\n")
        file.write(f"User: {username}\n")
        file.write(f"Original: {original}\n")
        file.write(f"Censored: {censored}\n")

        if detected:
            detected_str = ", ".join([f"{word} ({lang})" for word, lang in detected])
        else:
            detected_str = "None"

        file.write(f"Hate Words: {detected_str}\n")
        file.write(f"{line}\n\n")

# Flask route
@app.route('/', methods=['GET', 'POST'])
def index():
    result = {}
    if request.method == 'POST':
        username = request.form['username']
        comment = request.form['comment']

        detected = detect_hate_speech(comment)
        censored = censor_text(comment)

        # Save everything to file
        save_to_file(username, comment, censored, detected)

        result = {
            "username": username,
            "original": comment,
            "censored": censored,
            "detected": detected
        }

    return render_template('index.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)
