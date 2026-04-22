import random
import re

class WordLibrary:
    def __init__(self, filename='words_school_dict.txt'):
        self.words = []
        self.word_dict = {}  # word -> full line
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    # Remove phonetic brackets [音标] and parentheses (变体)
                    line = re.sub(r'[\[\(].*?[\]\)]', '', line).strip()
                    # Extract the first word before any space or bracket
                    parts = line.split()
                    if parts:
                        word = parts[0].lower()
                        self.word_dict[word] = line
                        # Filter words with length >= 2
                        if len(word) >= 2:
                            self.words.append(word)

    def get_random_word(self):
        if not self.words:
            # Fallback if no words loaded
            return 'test'
        return random.choice(self.words)

    def get_word_info(self, word):
        word = word.lower()
        if word not in self.word_dict:
            return None, None
        line = self.word_dict[word]
        # Parse the line: word [phonetic] part_of_speech. chinese_meaning
        # Find the part of speech (usually after phonetic, like n., a., v., etc.)
        parts = line.split()
        pos_index = -1
        for i, part in enumerate(parts):
            if part in ['n.', 'a.', 'ad.', 'v.', 'vt.', 'vi.', 'prep.', 'conj.', 'pron.', 'num.', 'art.', 'int.']:
                pos_index = i
                break
        if pos_index == -1:
            return None, None
        part_of_speech = parts[pos_index]
        chinese_meaning = ' '.join(parts[pos_index + 1:])
        return part_of_speech, chinese_meaning