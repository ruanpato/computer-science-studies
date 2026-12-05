"""From a question to an answer that shows its passages, and how the answers are judged."""

import unittest

from support import byte_tokens, needs, paths, tiny_model, village

from dense.answers import (
    ClosestSentence,
    LanguageModel,
    ask,
    gives_up,
    is_right,
    plain,
    prompt,
)
from dense.cli import passages
from dense.passages import Passage, gazette
from dense.paths import SAMPLES
from dense.questions import Outcome, Summary, answer_all, questions_of, read_questions


class JudgeTest(unittest.TestCase):
    def test_an_answer_is_right_when_it_has_an_accepted_form_as_whole_words(self):
        self.assertTrue(is_right("Foram 82 decibéis.", ["82"]))
        self.assertTrue(is_right("Na TERÇA!", ["terça"]))
        self.assertTrue(is_right("R$ 12,50", ["12,50"]))
        self.assertFalse(is_right("820 decibéis", ["82"]))
        self.assertFalse(is_right("R$ 112,50", ["12,50"]))
        self.assertTrue(is_right("os 2 dias úteis", ["dois dias", "2 dias"]))

    def test_the_text_is_compared_without_accents_and_punctuation(self):
        self.assertEqual(plain("Não, é às 17h: R$ 1.234,50!"), "nao e as 17 h r 1.234,50")  # fmt: skip

    def test_to_say_that_one_does_not_know_is_recognised(self):
        self.assertTrue(gives_up("Não sei."))
        self.assertFalse(gives_up("Sei que não."))


class QuestionsTest(unittest.TestCase):
    def test_the_passage_of_each_question_has_one_of_its_accepted_answers(self):
        """Of the two invented collections; the passages of the third are in a file that has to be fetched."""
        for collection in (gazette(), village().collection):
            by_key = {p.key: p.text for p in collection.passages}
            for question in questions_of(collection.name):
                with self.subTest(question=question.text):
                    for key in question.keys:
                        self.assertTrue(is_right(by_key[key], question.accepted))
                    if not question.keys:
                        self.assertEqual(question.accepted, ("não sei",))

    def test_every_file_of_questions_can_be_read(self):
        for path in SAMPLES.glob("*-questions.csv"):
            questions = read_questions(path)
            self.assertGreaterEqual(len(questions), 10)
            self.assertEqual(len({q.id for q in questions}), len(questions))


class EndToEndTest(unittest.TestCase):
    def test_a_question_is_answered_from_the_passage_that_is_known_to_have_the_answer(
        self,
    ):
        """The question has no word of the notice, and the answer comes with the notice among the passages used."""
        engine = village()
        reader = ClosestSentence(engine.embedders["idf"])
        question = "Que dia levo o alicate e o parafuso?"
        reply = ask(question, passages(engine, "idf", 3)(question), reader)
        self.assertIn("V-01", [passage.key for passage in reply.passages])
        self.assertEqual(len(reply.passages), 3)
        self.assertTrue(is_right(reply.text, ["terça"]))
        self.assertIn(reply.text, reply.passages[0].text)

    def test_both_searches_together_find_the_passage_of_every_question(self):
        engine = village()
        reader = ClosestSentence(engine.embedders["idf"])
        questions = questions_of("village")
        found = {
            way: Summary.of(
                way, answer_all(questions, passages(engine, way, 3), reader)
            )
            for way in ("terms", "idf", "both")
        }
        self.assertEqual(found["both"].found, len(questions))
        self.assertLess(found["terms"].found, len(questions))
        self.assertLess(found["idf"].found, len(questions))

    def test_the_language_model_reads_the_passages_and_the_reply_keeps_them(self):
        """With a model that was never trained, whose answer means nothing: the parts work together, in seconds."""
        reader = LanguageModel(tiny_model(), byte_tokens())
        some = [Passage("a", "O pato nada."), Passage("b", "O sapo pula.")]
        one, other = (ask("Quem nada?", some, reader) for _ in range(2))
        self.assertEqual(one.passages, some)
        self.assertEqual(one.text, other.text)

    @needs(*paths.LANGUAGE)
    def test_the_real_language_model_needs_the_passage_to_answer(self):
        reader = LanguageModel()
        question = next(q for q in questions_of("gazette") if "decibéis" in q.text)
        passage = next(p for p in gazette().passages if p.key in question.keys)
        with_it, without = (
            Outcome(question, ask(question.text, some, reader))
            for some in ([passage], [])
        )
        self.assertTrue(with_it.found and with_it.right, with_it.reply.text)
        self.assertFalse(without.right, without.reply.text)


class PromptTest(unittest.TestCase):
    def test_the_passages_are_numbered_and_the_question_comes_last(self):
        some = [Passage("a", "Um pato."), Passage("b", "Dois patos.")]
        (_, rules), (_, text) = prompt("Quantos?", some)
        self.assertIn("não sei", rules)
        self.assertEqual(text, "Trechos:\n[1] Um pato.\n[2] Dois patos.\n\nPergunta: Quantos?")  # fmt: skip
        self.assertEqual(prompt("Quantos?", [])[1], ("user", "Quantos?"))


class SummaryTest(unittest.TestCase):
    def test_the_counts_of_questions_with_and_without_answer(self):
        questions = questions_of("gazette")
        known = [q for q in questions if q.keys][:2]
        unknown = [q for q in questions if not q.keys][:1]
        texts = {known[0].text: "às 17h", known[1].text: "não sei", unknown[0].text: "Não sei."}  # fmt: skip

        class Said:
            name = "said"

            def read(self, question, passages):
                return texts[question]

        passage = next(p for p in gazette().passages if p.key == known[0].keys[0])
        found = Summary.of("x", answer_all([*known, *unknown], lambda _: [passage], Said()))  # fmt: skip
        self.assertEqual((found.asked, found.answerable, found.found), (3, 2, 2))
        self.assertEqual((found.right, found.gave_up, found.refused), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
