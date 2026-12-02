"""The dictionary and the document-word matrix, by hand and against scikit-learn."""

import unittest

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer

from newstopics.dictionary import build_dictionary, count_matrix
from newstopics.documents import Document
from newstopics.synthetic import two_subjects


def documents(*texts: str) -> list[Document]:
    return [
        Document(i, "2031-01-06T09:30", ((), tuple(text.split())))
        for i, text in enumerate(texts)
    ]


class Dictionary(unittest.TestCase):
    DOCUMENTS = documents(
        "duck duck towel say", "duck towel say", "towel say rind", "say steam steam"
    )

    def test_the_limits_count_documents_and_not_occurrences(self) -> None:
        found = build_dictionary(self.DOCUMENTS, min_documents=2, max_share=0.75)
        self.assertEqual(found.words, ["duck", "towel"])
        self.assertEqual(found.document_frequency.tolist(), [2, 3])
        self.assertEqual((found.rare, found.common), (2, [("say", 4)]))

    def test_the_matrix_by_hand(self) -> None:
        found = build_dictionary(self.DOCUMENTS, 2, 0.75)
        self.assertEqual(
            count_matrix(self.DOCUMENTS, found).toarray().tolist(),
            [[2, 1], [1, 1], [0, 1], [0, 0]],
        )

    def test_the_same_matrix_as_scikit_learn(self) -> None:
        sample = two_subjects()[0].documents
        texts = [[w for part in d.parts for w in part] for d in sample]
        vectorizer = CountVectorizer(analyzer=list, min_df=5, max_df=0.5)
        expected = vectorizer.fit_transform(texts)
        found = build_dictionary(sample, 5, 0.5)
        self.assertEqual(found.words, vectorizer.get_feature_names_out().tolist())
        np.testing.assert_array_equal(
            count_matrix(sample, found).toarray(), expected.toarray()
        )

    def test_an_empty_dictionary_says_why(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least 9 documents"):
            build_dictionary(self.DOCUMENTS, 9, 1.0)


if __name__ == "__main__":
    unittest.main()
