import csv
import os
import re
import tarfile

from dictionary import VOCAB_ENTRY, Sentence


def extract(archive, directory):
    with tarfile.open(archive, "r:bz2") as tar:
        # The "data" filter rejects absolute paths, links out of the
        # directory and other unsafe members.
        tar.extractall(directory, filter="data")


class ExampleSentences:
    def __init__(self, indices_tar, sentences_tar, entries, extract_dir="."):
        extract(indices_tar, extract_dir)
        extract(sentences_tar, extract_dir)
        with open(
            os.path.join(extract_dir, "jpn_indices.csv"), encoding="utf-8"
        ) as csv_file:
            self.__jpn_indices = list(csv.reader(csv_file, delimiter="\t"))

        # Keep only the sentences that the indices refer to: the whole file
        # has millions, in all languages.
        ids = set()
        for jpn_index in self.__jpn_indices:
            ids.add(int(jpn_index[0]))
            ids.add(int(jpn_index[1]))
        self.__sentences = {}
        with open(
            os.path.join(extract_dir, "sentences.csv"), encoding="utf-8"
        ) as sentences_file:
            for line in sentences_file:
                columns = line.split("\t")
                id = int(columns[0])
                if id in ids:
                    self.__sentences[id] = columns[2].replace("\n", "")

        self.__entry_dictionary = {}
        for entry in entries:
            if entry.entry_type == VOCAB_ENTRY:
                for ortho in entry.orthos:
                    if ortho.value in self.__entry_dictionary:
                        self.__entry_dictionary[ortho.value].append(entry)
                    else:
                        self.__entry_dictionary[ortho.value] = [entry]

    def __findSentence(self, id):
        return self.__sentences.get(id)

    def addExamples(self, good_only, max_sentences):

        added_sentences = 0

        for jpn_index in self.__jpn_indices:
            keywords = []

            if good_only:
                sections = jpn_index[2].split("~")  # good keywords are marked with an ~
                del sections[-1]  # remove the last section since it did not contain a ~

                for section in sections:
                    split = section.split(" ")
                    keyword = split[-1]
                    match_group = re.match(r".+?(?=\W|$|~)", keyword)
                    if match_group:
                        keywords.append([match_group.group(0), True])
            else:
                for keyword in jpn_index[2].split(" "):
                    if len(keyword) > 0:
                        if keyword[-1] == "~":  # good keywords are marked with an ~
                            good_keyword = True
                        else:
                            good_keyword = False
                        # only take the word after the word there can be ()[]{}~|
                        match_group = re.match(r".+?(?=\W|$|~)", keyword)
                        if match_group:
                            keywords.append([match_group.group(0), good_keyword])

            if len(keywords) > 0:
                ja_id = int(jpn_index[0])
                eng_id = int(jpn_index[1])

                if ja_id > 0 and eng_id > 0:
                    japanese_sentence = self.__findSentence(ja_id)
                    english_sentence = self.__findSentence(eng_id)

                    if japanese_sentence != None and english_sentence != None:
                        for keyword in keywords:
                            if keyword[0] in self.__entry_dictionary:
                                for entry in self.__entry_dictionary[keyword[0]]:
                                    if len(entry.sentences) < max_sentences:
                                        added_sentences += 1
                                        entry.sentences.append(
                                            Sentence(
                                                english_sentence,
                                                japanese_sentence,
                                                keyword[1],
                                            )
                                        )
                                    elif keyword[1] == True:
                                        for i in range(len(entry.sentences)):
                                            if not entry.sentences[i].good_sentence:
                                                entry.sentences[i] = Sentence(
                                                    english_sentence,
                                                    japanese_sentence,
                                                    keyword[1],
                                                )
                                                break

        return added_sentences
