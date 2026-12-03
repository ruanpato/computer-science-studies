-- | The sample programs: the whole set of solutions of queries to the family, worked by hand from its tree, and the two
-- programs that come from the expert system, against the rules and the cases over there.
module SampleTests (sampleTests) where

import Check
import Control.Monad (forM)
import Data.List (isSuffixOf, sort)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Maybe (catMaybes, isNothing, mapMaybe)
import Data.Set (Set)
import Data.Set qualified as Set
import Data.Text (Text)
import Data.Text qualified as Text
import Generator
import Prolog.Interpreter
import Prolog.Source (readSource)
import Run
import System.Directory (listDirectory)

sampleTests :: IO [Group]
sampleTests = do
  car <- readRules "pamonha-car"
  gossip <- readRules "gossip"
  carCases <- readCases "pamonha-car"
  gossipCases <- readCases "gossip"
  pure
    [ Group "examples/family.pl" [check (Text.unpack query) (solutionSet query expected) | (query, expected) <- family],
      Group
        "The rules of the expert system"
        [ check ("the silent car concludes what the original concludes, in its " ++ show (Map.size carCases) ++ " cases") (sameCases "examples/silent-car.pl" carQuery car carCases),
          check "the cases have the same answers as the files of the original" (sameAnswers carCases),
          forAll shownCase 400 "the silent car concludes the same from random answers" (randomCase car) (sameRandomCase car),
          check ("the gossip without circles reaches the same people, in its " ++ show (Map.size gossipCases) ++ " cases") (sameCases "examples/gossip.pl" gossipQuery gossip gossipCases),
          check "the gossip in the order of the original never answers, although the answer follows from the rules" $ do
            interpreter <- loaded "examples/gossip.pl"
            outcome <- firstAnswers interpreter 1 "informed(cake, zuleide)"
            let follows = closure gossip (maybe Set.empty fst (Map.lookup "cake" gossipCases))
            pure (expect (outcome == ([], Just "too many steps") && "zuleide is informed" `Set.member` follows) (show (outcome, follows)))
        ]
    ]

expect :: Bool -> String -> Outcome
expect good reason = if good then Passed else Failed [reason]

loaded :: FilePath -> IO Interpreter
loaded path = textOf path >>= program

textOf :: FilePath -> IO Text
textOf path = readSource path >>= either (fail . Text.unpack) pure

-- | The same solutions, each as many times, in any order.
solutionSet :: Text -> [Text] -> IO Outcome
solutionSet query expected = do
  (found, end) <- loaded "examples/family.pl" >>= (`answersOf` query)
  pure (expect (sort found == sort expected && isNothing end) ("got " ++ show (found, end)))

family :: [(Text, [Text])]
family =
  [ ("mother(M, dadinho)", ["M = amora"]),
    ("father(tonico, C)", ["C = amora", "C = bento", "C = caju"]),
    ("grandparent(G, jilo)", ["G = bento", "G = goiaba"]),
    ("grandparent(jaci, C)", ["C = dadinho", "C = eulalia", "C = hortensia"]),
    ("ancestor(A, jilo)", ["A = hortensia", "A = limoeiro", "A = bento", "A = goiaba", "A = jaci", "A = tonico"]),
    ("ancestor(amora, D)", ["D = dadinho", "D = eulalia"]),
    ("ancestor(X, X)", []),
    ("sibling(bento, S)", ["S = amora", "S = caju"]),
    ("sibling(hortensia, S)", []),
    ("uncle(U, dadinho)", ["U = bento", "U = caju"]),
    ("aunt(A, hortensia)", ["A = amora"]),
    ("cousin(hortensia, C)", ["C = dadinho", "C = eulalia"]),
    ("cousin(jilo, C)", []),
    ("childless(X)", ["X = eulalia", "X = melissa", "X = caju", "X = dadinho", "X = jilo"]),
    ("generations(jaci, D, 3)", ["D = jilo", "D = melissa"]),
    ("generations(tonico, melissa, N)", ["N = 3"]),
    ("line(goiaba, jilo, L)", ["L = [goiaba, hortensia, jilo]"]),
    ("descendants(bento, L)", ["L = [hortensia, jilo, melissa]"]),
    ("descendants(caju, L)", ["L = []"]),
    ("greeting(jaci, W)", ["W = 'Your Majesty'"]),
    ("greeting(goiaba, W)", ["W = 'Good morning, with respect'"]),
    ("greeting(farinha, W)", ["W = 'Good morning'"]),
    ("greeting(caju, W)", ["W = 'Hey, you'"]),
    ("greeting(jaci, 'Hey, you')", []),
    ("ancestor(X, melissa), habit(X, H)", ["X = jaci, H = 'naps on the pedal boats'", "X = tonico, H = 'has been waiting for the same bus since spring'"])
  ]

-- The expert system ----------------------------------------------------------------------------------------

-- | A fact as the expert system writes it, such as @dashboard is bright@, in lower case.
type Fact = Text

-- | The conditions and the conclusions of each rule, and the facts that are always known.
data Rules = Rules [([Fact], [Fact])] (Set Fact)

-- | The answers of a case, and what it expects the rules to conclude.
type Case = (Set Fact, [Fact])

original :: FilePath
original = "../../artificial-intelligence/expert-system/"

-- | Reads the rules of the expert system, as far as this test needs them.
readRules :: FilePath -> IO Rules
readRules name = foldl statement (Rules [] Set.empty) . map Text.words . Text.lines . Text.toLower <$> textOf (original ++ "knowledge/" ++ name ++ ".rules")
  where
    statement (Rules rules known) line = case line of
      "rule" : _ -> Rules (([], []) : rules) known
      "fact" : fact -> Rules rules (Set.insert (Text.unwords fact) known)
      "if" : fact -> Rules (onFirst (condition (Text.unwords fact)) rules) known
      "then" : fact -> Rules (onFirst (conclusion (Text.unwords fact)) rules) known
      "and" : fact -> Rules (onFirst (another (Text.unwords fact)) rules) known
      _ -> Rules rules known
    onFirst change rules = case rules of
      first : rest -> change first : rest
      [] -> []
    condition fact (conditions, conclusions) = (fact : conditions, conclusions)
    conclusion fact (conditions, conclusions) = (conditions, fact : conclusions)
    another fact rule = if null (snd rule) then condition fact rule else conclusion fact rule

-- | Everything that follows from some facts: the rules are applied until nothing changes.
closure :: Rules -> Set Fact -> Set Fact
closure (Rules rules always) facts = go (facts <> always)
  where
    go known
      | next == known = known
      | otherwise = go next
      where
        next = known <> Set.fromList (concat [conclusions | (conditions, conclusions) <- rules, all (`Set.member` known) conditions])

-- | The cases of a folder, by the name that they have in the programs.
readCases :: FilePath -> IO (Map Text Case)
readCases folder = do
  files <- filter (".case" `isSuffixOf`) <$> listDirectory (original ++ "cases/" ++ folder)
  Map.fromList <$> forM files (\file -> (Text.replace "-" "_" (Text.dropEnd 5 (Text.pack file)),) . parse <$> textOf (original ++ "cases/" ++ folder ++ "/" ++ file))
  where
    parse text =
      let statements = [Text.unwords (Text.words line) | line <- Text.lines (Text.toLower text), not ("#" `Text.isPrefixOf` line), not (Text.null (Text.strip line))]
       in ( Set.fromList [fact | fact <- statements, not ("expect " `Text.isPrefixOf` fact), not (unknown fact)],
            mapMaybe (Text.stripPrefix "expect ") statements
          )

unknown :: Fact -> Bool
unknown = (" is unknown" `Text.isSuffixOf`)

-- | What to ask about a case. Each answer has an attribute in A and its value in V.
carQuery, gossipQuery :: Text -> Text
carQuery name = "concluded(" <> name <> ", A, V)"
gossipQuery name = "( knows(" <> name <> ", A), V = informed ; party(" <> name <> ", V), A = party )"

factsOf :: Interpreter -> Text -> IO (Either Text (Set Fact))
factsOf interpreter query = do
  (found, end) <- answersOf interpreter query
  pure (maybe (Right (Set.fromList (map asFact found))) Left end)

-- | From @A = amplifier, V = 'without power'@ to @amplifier is without power@.
asFact :: Text -> Fact
asFact answer = Text.toLower (Text.replace "_" " " attribute <> " is " <> Text.filter (/= '\'') (Text.drop (Text.length ", V = ") value))
  where
    (attribute, value) = Text.breakOn ", V = " (Text.drop (Text.length "A = ") answer)

-- | The program concludes exactly what follows from the rules of the original, and that has what the case expects.
sameCases :: FilePath -> (Text -> Text) -> Rules -> Map Text Case -> IO Outcome
sameCases path query rules cases = do
  interpreter <- loaded path
  differences <- forM (Map.toList cases) $ \(name, (facts, expected)) -> do
    found <- factsOf interpreter (query name)
    let derived = closure rules facts Set.\\ facts
        holds fact
          | unknown fact = not (any (Text.isPrefixOf (Text.dropEnd (Text.length "unknown") fact)) (Set.toList derived))
          | otherwise = fact `Set.member` derived
    pure ([Text.unpack name ++ ": got " ++ show found ++ ", and not " ++ show derived | found /= Right derived] ++ [Text.unpack name ++ " expects " ++ Text.unpack fact | fact <- expected, not (holds fact)])
  pure (if all null differences && not (Map.null cases) then Passed else Failed (concat differences))

-- | What was said in each case of the program is what the files of the original say, and there is no other case.
sameAnswers :: Map Text Case -> IO Outcome
sameAnswers cases = do
  interpreter <- loaded "examples/silent-car.pl"
  found <- forM (Map.keys cases) (\name -> factsOf interpreter ("said(" <> name <> ", A, V)"))
  names <- answersOf interpreter "findall(C, said(C, _, _), _All), sort(_All, Cases)"
  let listed = (["Cases = [" <> Text.intercalate ", " (Map.keys cases) <> "]"], Nothing)
  pure (expect (found == map (Right . fst) (Map.elems cases) && names == listed) (show (found, names)))

-- | Answers for some of the questions: the conditions that no rule concludes, at most one for each attribute.
randomCase :: Rules -> Gen [Fact]
randomCase (Rules rules _) = catMaybes <$> mapM (\facts -> frequency [(2, Just <$> elementOf facts), (1, pure Nothing)]) (Map.elems questions)
  where
    concluded = Set.fromList (concatMap snd rules)
    asked = Set.fromList (concatMap fst rules) Set.\\ concluded
    questions = Map.fromListWith (++) [(fst (Text.breakOn " is " fact), [fact]) | fact <- Set.toList asked]

shownCase :: [Fact] -> String
shownCase = Text.unpack . Text.intercalate ", "

sameRandomCase :: Rules -> [Fact] -> IO Outcome
sameRandomCase rules facts = do
  interpreter <- loaded "examples/silent-car.pl"
  added <- addClauses interpreter "the case" (Text.unlines (map said facts))
  found <- either (fail . show) (const (factsOf interpreter (carQuery "this"))) added
  let derived = closure rules (Set.fromList facts) Set.\\ Set.fromList facts
  pure (expect (found == Right derived) ("got " ++ show found ++ ", and not " ++ show derived))
  where
    said fact =
      let (attribute, value) = Text.breakOn " is " fact
       in "said(this, " <> Text.replace " " "_" attribute <> ", '" <> Text.drop (Text.length " is ") value <> "')."
