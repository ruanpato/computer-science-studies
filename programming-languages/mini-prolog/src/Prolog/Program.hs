-- | Programs: clauses in the order of the text, grouped by the predicate that they define.
module Prolog.Program
  ( Clause (..),
    Database,
    Predicate,
    emptyDatabase,
    withLibrary,
    clausesOf,
    addSentence,
    addText,
    forgetText,
    defined,
    definedClauses,
    libraryNames,
    callable,
    controlConstructs,
  )
where

import Control.Applicative ((<|>))
import Control.Monad (foldM, when)
import Data.Foldable (toList)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Maybe (fromMaybe)
import Data.Sequence (Seq, (|>))
import Data.Sequence qualified as Seq
import Data.Text (Text)
import Prolog.Problem
import Prolog.Reader
import Prolog.Term

-- | @head :- body@. A fact has the body @true@. The variables have the keys from 0 to the size less 1, and
-- each use of the clause gives them new ones.
data Clause = Clause
  { clauseHead :: Term,
    clauseBody :: Term,
    clauseSize :: Int,
    clausePosition :: Position,
    -- | 1 for the first clause of its predicate.
    clauseNumber :: Int
  }

data Predicate = Predicate
  { predicateClauses :: Seq Clause,
    -- | The texts that declare it with @:- dynamic@. A declared predicate may have no clauses.
    predicateDeclared :: [Text]
  }

data Database = Database
  { databaseProgram :: Map Indicator Predicate,
    -- | A predicate of the library counts only while the program does not define one with the same name.
    databaseLibrary :: Map Indicator Predicate
  }

emptyDatabase :: Database
emptyDatabase = Database Map.empty Map.empty

-- | Turns everything that the database defines into its library.
withLibrary :: Database -> Database
withLibrary database = Database Map.empty (databaseProgram database)

-- | The clauses of a predicate, or nothing when it is not defined.
clausesOf :: Indicator -> Database -> Maybe [Clause]
clausesOf name (Database program library) =
  toList . predicateClauses <$> (Map.lookup name program <|> Map.lookup name library)

defined, libraryNames :: Database -> [Indicator]
defined = Map.keys . databaseProgram
libraryNames = Map.keys . databaseLibrary

-- | What the program defines, without the library.
definedClauses :: Database -> [(Indicator, [Clause])]
definedClauses database = [(name, toList (predicateClauses predicate)) | (name, predicate) <- Map.toList (databaseProgram database)]

-- | Adds the clauses of a text, with the names of the predicates that the program cannot define. Nothing is added
-- when one of the clauses is wrong.
addText :: (Indicator -> Bool) -> Text -> Text -> Database -> Either Problem (Database, [Sentence])
addText reserved source text database = do
  sentences <- readSentences source text
  after <- foldM (flip (addSentence reserved)) database sentences
  pure (after, sentences)

-- | Takes away the clauses and the declarations that came from a text.
forgetText :: Text -> Database -> Database
forgetText source database = database {databaseProgram = Map.mapMaybe forget (databaseProgram database)}
  where
    forget (Predicate clauses declared)
      | Seq.null kept && null others = Nothing
      | otherwise = Just (Predicate (Seq.mapWithIndex (\index clause -> clause {clauseNumber = index + 1}) kept) others)
      where
        kept = Seq.filter (\clause -> sourceOf (clausePosition clause) /= source) clauses
        others = filter (/= source) declared
    sourceOf (Position name _ _) = name

-- | Adds a clause, or obeys a directive.
addSentence :: (Indicator -> Bool) -> Sentence -> Database -> Either Problem Database
addSentence reserved sentence database = case sentenceTerm sentence of
  Compound ":-" [Compound "dynamic" [names]] -> foldM declare database (commas names)
  Compound ":-" [_] -> wrong "the only directive here is :- dynamic, as in :- dynamic likes/2."
  Compound "?-" [_] -> wrong "a query goes in the session or after -g, and not in a program"
  Compound ":-" [clause, body] -> add clause body
  fact -> add fact (Atom "true")
  where
    position@(Position source _ _) = sentencePosition sentence
    wrong = Left . problemAt position
    commas term = case term of
      Compound "," [one, others] -> one : commas others
      _ -> [term]

    declare current term = case term of
      Compound "/" [Atom name, Number arity] | arity >= 0 -> do
        let key = Indicator name (fromInteger arity)
        allowed key
        pure current {databaseProgram = Map.insertWith (\_ old -> old {predicateDeclared = source : predicateDeclared old}) key (Predicate Seq.empty [source]) (databaseProgram current)}
      _ -> wrong "dynamic takes names with how many arguments they have, as in likes/2"

    allowed key = when (reserved key) (wrong (showIndicator key <> " belongs to the language, and a program cannot define it"))

    add clause body = case indicator clause of
      Nothing -> wrong "a clause defines a predicate, and its head is a name, with or without arguments"
      Just key -> do
        allowed key
        goals <- maybe (wrong "a body has goals, and a number is not one") Right (callable body)
        let append (Predicate clauses declared) =
              Predicate (clauses |> Clause clause goals (sentenceSize sentence) position (Seq.length clauses + 1)) declared
            new = Map.alter (Just . append . fromMaybe (Predicate Seq.empty [])) key (databaseProgram database)
        pure database {databaseProgram = new}

-- | A body that can run: a variable in the place of a goal becomes a @call/1@, so that a cut in its value stays
-- inside it. Gives nothing when there is a number in the place of a goal.
callable :: Term -> Maybe Term
callable term = case term of
  Var _ -> Just (Compound "call" [term])
  Number _ -> Nothing
  Compound name [left, right]
    | name `elem` [",", ";", "->"] -> (\a b -> Compound name [a, b]) <$> callable left <*> callable right
  _ -> Just term

-- | What the machine runs by itself, because it changes what happens next.
controlConstructs :: [Indicator]
controlConstructs =
  [Indicator name 2 | name <- [",", ";", "->"]]
    ++ [Indicator "!" 0, Indicator "\\+" 1, Indicator "findall" 3, Indicator "clause" 2, Indicator "halt" 0, Indicator "nl" 0, Indicator "write" 1, Indicator "writeq" 1]
    ++ [Indicator "call" arity | arity <- [1 .. 8]]
