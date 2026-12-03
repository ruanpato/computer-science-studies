-- | The resolution tree of a query: each node has the goals that are left, and each child is one way to take the
-- first of them away.
module Prolog.Tree
  ( Tree (..),
    Leaf (..),
    resolutionTree,
    drawTree,
    mermaidTree,
  )
where

import Control.Applicative ((<|>))
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Answer (answerText)
import Prolog.Machine
import Prolog.Printer
import Prolog.Problem (Problem (..))
import Prolog.Term

-- | What led to the node, what it shows, how it ends when nothing is under it, and the nodes under it.
data Tree = Tree Via [Term] (Maybe Leaf) [Tree]

data Leaf
  = -- | A solution, with the values of the variables of the query.
    SolvedWith Text
  | -- | No goals are left of a search inside the query.
    SolvedInside
  | -- | No clause matches.
    Failure
  | Error Text
  | -- | The tree goes on, and the drawing does not.
    Unfinished

-- | The first nodes that a search visits, up to a number of them. The part of the tree that a cut takes away is not
-- there, because the search does not see it.
resolutionTree :: Int -> [Variable] -> Search -> Maybe Tree
resolutionTree most queried start = case fst (below (-1) (take (most + 1) nodes)) of
  root : _ -> Just root
  [] -> Nothing
  where
    -- The nodes in the order of the search, with the turn of each. A node comes right after its parent or after
    -- everything below the sibling before it.
    nodes = zip [1 :: Int ..] (follow start)

    follow found = case found of
      Visited visit more -> let (leaf, rest) = ending visit more in (visit, leaf) : follow rest
      Traversed _ _ _ more -> follow more
      Wrote _ more -> follow more
      Solved _ more -> follow more
      _ -> []

    ending visit more = case more of
      Solved solution rest | null (visitGoals visit) -> (Just (SolvedWith (answerText queried (solutionValues solution))), rest)
      Broken problem -> (Just (Error (problemMessage problem)), more)
      Halted -> (Just (Error "the program ends here"), more)
      Wrote _ rest -> ending visit rest
      _ | null (visitGoals visit) -> (Just SolvedInside, more)
      _ -> (Nothing, more)

    below turn pending = case pending of
      (number, (visit, leaf)) : rest
        | visitTurn visit > turn ->
            let (children, others) = below (visitTurn visit) rest
                (siblings, after) = below turn others
                end
                  | number > most = Just Unfinished
                  | null children = leaf <|> Just Failure
                  | otherwise = leaf
             in (Tree (visitVia visit) (visitGoals visit) end children : siblings, after)
      _ -> ([], pending)

goalsText :: [Term] -> Text
goalsText [] = ""
goalsText goals = quotedTerm turnName (conjunction goals)

viaText :: Via -> Text
viaText via = case via of
  Start -> ""
  ByClause _ number values -> Text.intercalate ", " (("clause " <> Text.pack (show number)) : map binding values)
  ByBuiltin name values -> Text.intercalate ", " (showIndicator name : map binding values)
  ByControl text -> text
  where
    binding (v, value) = turnName v <> " = " <> quotedOperand turnName value

leafText :: Leaf -> Text
leafText leaf = case leaf of
  SolvedWith text -> "solution: " <> text
  SolvedInside -> "solution of the search inside"
  Failure -> "fails"
  Error message -> "error: " <> message
  Unfinished -> "..."

-- | The tree as text, with one node per line. The query has no @?-@, which starts an input in a recorded session.
drawTree :: Tree -> [Text]
drawTree (Tree _ goals leaf children) = (goalsText goals <> maybe "" (("  " <>) . leafText) leaf) : branches children
  where
    branches trees = concat (zipWith branch [1 ..] trees)
      where
        branch number tree@(Tree _ _ _ under) =
          let final = number == length trees
           in ((if final then "└── " else "├── ") <> nodeText tree) : map ((if final then "    " else "│   ") <>) (branches under)
    nodeText (Tree via left end _) =
      Text.intercalate "  " (filter (not . Text.null) ["[" <> viaText via <> "]", goalsText left, maybe "" leafText end])

-- | The tree as a Mermaid flowchart.
mermaidTree :: Tree -> [Text]
mermaidTree root = "flowchart TD" : snd (node (0 :: Int) root)
  where
    -- The number for the next node, and the lines of this one and of what is under it.
    node number (Tree _ goals leaf children) =
      let name = label number
          shown = case leaf of
            Just (SolvedWith text) -> "([\"" <> escaped text <> "\"])"
            Just end | null goals -> "([\"" <> escaped (leafText end) <> "\"])"
            Just end -> "[\"" <> escaped (goalsText goals) <> "<br/><i>" <> escaped (leafText end) <> "</i>\"]"
            Nothing -> "[\"" <> escaped ((if number == 0 then "?- " else "") <> goalsText goals) <> "\"]"
          (next, under) = foldl child (number + 1, []) children
          child (free, done) tree@(Tree via _ _ _) =
            let (after, itsLines) = node free tree
                arrow = "    " <> name <> " -->|\"" <> escaped (viaText via) <> "\"| " <> label free
             in (after, done ++ take 1 itsLines ++ [arrow] ++ drop 1 itsLines)
       in (next, ("    " <> name <> shown) : under)
    label number = "n" <> Text.pack (show number)
    escaped = Text.replace "\n" "<br/>" . Text.replace ">" "#gt;" . Text.replace "<" "#lt;" . Text.replace "\"" "#quot;"
