-- | SLD resolution: a machine that takes the goals from left to right and the clauses from top to bottom, and goes
-- back to the last choice when a goal fails.
--
-- A state of the machine is a 'Point', with the goals that are left and the values of the variables, and a stack of
-- 'Choices' that were not tried yet. Nothing in it changes in place, so going back is taking an older point, and a cut
-- is taking an older stack.
module Prolog.Machine
  ( Search (..),
    Visit (..),
    Via (..),
    Port (..),
    Solution (..),
    Tracing (..),
    search,
    predicateNames,
  )
where

import Data.Map.Strict qualified as Map
import Data.Maybe (fromMaybe)
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Builtins
import Prolog.Printer
import Prolog.Problem
import Prolog.Program
import Prolog.Resolve
import Prolog.Suggest (closest)
import Prolog.Term
import Prolog.Unify

-- | What happens when a query runs, one event after the other. It is computed as it is read, so nobody looks for the
-- second solution before somebody wants it, and a search without an end is an endless list.
data Search
  = -- | The machine is about to take the first of the goals. A count of these is the limit of a query.
    Visited Visit Search
  | -- | Only when tracing.
    Traversed Port Int Term Search
  | -- | Text that the program writes.
    Wrote Text Search
  | Solved Solution Search
  | -- | There are no more solutions.
    Exhausted
  | Halted
  | Broken Problem

-- | A node of the resolution tree: how many steps it is from the query, what led to it, and the goals that are left,
-- with the values known so far. There are no goals left at a solution.
data Visit = Visit
  { visitTurn :: Int,
    visitVia :: Via,
    visitGoals :: [Term]
  }

data Via
  = Start
  | -- | A clause and its number, and the values that the step gave to variables of the goal.
    ByClause Indicator Int [(Variable, Term)]
  | -- | A predicate of the language, with the values that it gave.
    ByBuiltin Indicator [(Variable, Term)]
  | -- | Another kind of step, in words.
    ByControl Text

-- | The places where a goal is entered and left. See 'Traversed'.
data Port = Call | Exit | Redo | Fail
  deriving (Eq, Show)

data Solution = Solution
  { solutionValues :: Substitution,
    -- | Whether there are choices left, which may or may not give another solution.
    solutionMore :: Bool
  }

data Tracing = Quiet | Traced
  deriving (Eq)

-- | The goals that are left, in order.
data Goals
  = Done
  | -- | A goal, the choices that a cut in its place goes back to, how deep the call is, and the clause that it is from.
    Goal Term !Choices !Int (Maybe Position) !Goals
  | -- | Forgets the choices made since a condition started.
    Commit !Choices !Goals
  | -- | The goal that was called with this depth, at this turn, has been solved.
    Leave Term !Int !Int !Goals
  | -- | What was denied has a solution, so there is no way forward from here.
    Refute

data Point = Point
  { pointGoals :: !Goals,
    pointValues :: !Substitution,
    -- | The key of the next new variable.
    pointKey :: !Int,
    -- | How many steps there were from the query to here.
    pointTurn :: !Int,
    pointVia :: Via
  }

-- | What was not tried yet, the newest first.
data Choices
  = NoChoice
  | Choice Alternative !Choices

data Alternative
  = Continue Point
  | -- | The clauses that are left for a goal, and the point where it was called, without the goal.
    Clauses Term Int Point [Clause]
  | -- | Nothing to try: it tells the trace that the goal called at this turn has no solution left.
    Given Term Int Int Substitution

-- | Looks for the solutions of a query whose variables have keys below the given one.
search :: Tracing -> Database -> Int -> Term -> Search
search tracing database size query = case callable query of
  Nothing -> Broken (Problem "a query has goals, and a number is not one" [] Nothing False)
  Just goals -> arrive (Point (Goal goals NoChoice 1 Nothing Done) emptySubstitution size 0 Start) NoChoice
  where
    -- Gets to the next goal that takes a step.
    arrive :: Point -> Choices -> Search
    arrive !point !choices = case pointGoals point of
      Goal (Compound "," [left, right]) cut depth origin rest ->
        arrive point {pointGoals = Goal left cut depth origin (Goal right cut depth origin rest)} choices
      Commit older rest -> arrive point {pointGoals = rest} older
      Leave goal depth turn rest ->
        Traversed Exit depth (apply (pointValues point) goal) (arrive point {pointGoals = rest} (settled turn choices))
      Refute -> visited point (backtrack choices)
      Done -> visited point (Solved (Solution (pointValues point) (anyLeft choices)) (backtrack choices))
      Goal goal cut depth origin rest -> visited point (step goal cut depth origin point {pointGoals = rest} choices)

    visited point = Visited (Visit (pointTurn point) (pointVia point) (map (apply (pointValues point)) (remaining (pointGoals point))))

    -- A goal that was solved without leaving choices cannot have another solution, and the trace does not go back to it.
    settled turn (Choice (Given _ _ called _) older) | called == turn = older
    settled _ choices = choices

    anyLeft = \case
      NoChoice -> False
      Choice (Given {}) older -> anyLeft older
      Choice _ _ -> True

    backtrack :: Choices -> Search
    backtrack = \case
      NoChoice -> Exhausted
      Choice (Continue point) older -> arrive point older
      Choice (Clauses goal depth point clauses) older ->
        traced (Traversed Redo depth (apply (pointValues point) goal)) (try goal depth point clauses older)
      Choice (Given goal depth _ values) older -> Traversed Fail depth (apply values goal) (backtrack older)

    traced event = if tracing == Traced then event else id

    -- Takes a goal away. The point has the goals after it.
    step :: Term -> Choices -> Int -> Maybe Position -> Point -> Choices -> Search
    step goal cut depth origin point choices = case goal of
      Atom "!" -> arrive (next "cut") cut
      Compound ";" [Compound "->" [condition, yes], no] ->
        let otherwise' = Choice (Continue (next "else") {pointGoals = same no rest}) choices
         in arrive (next "if") {pointGoals = inside condition otherwise' (Commit choices (same yes rest))} otherwise'
      Compound "->" [condition, yes] ->
        arrive (next "if") {pointGoals = inside condition choices (Commit choices (same yes rest))} choices
      Compound ";" [left, right] ->
        arrive (next "either") {pointGoals = same left rest} (Choice (Continue (next "or") {pointGoals = same right rest}) choices)
      Compound "\\+" [denied] ->
        let solved = Choice (Continue (next "it has no solution") {pointGoals = pointGoals (marked goal)}) (watched choices)
         in called denied $ \goals ->
              traced (Traversed Call depth (apply values goal)) $
                arrive (next "not") {pointGoals = Goal goals solved (depth + 1) origin (Commit (watched choices) Refute)} solved
      Compound "call" (function : extra) -> case withArguments (walk values function) extra of
        Nothing -> complain (NotA "a goal" (apply values function))
        Just (Var v) -> complain (Unbound v "a goal")
        Just new -> called new $ \goals -> arrive (next "call") {pointGoals = inside goals choices rest} choices
      Compound "findall" [template, question, result] ->
        called question $ \goals ->
          traced (Traversed Call depth (apply values goal)) $
            collect template result [] (pointKey point) (arrive (next "findall") {pointGoals = Goal goals NoChoice (depth + 1) origin Done} NoChoice)
      Compound "clause" [clause, wanted] -> clauseGoal clause wanted
      Compound "write" [term] -> Wrote (plainTerm keyName (apply values term)) (arrive (next "write") choices)
      Compound "writeq" [term] -> Wrote (quotedTerm keyName (apply values term)) (arrive (next "writeq") choices)
      Atom "nl" -> Wrote "\n" (arrive (next "nl") choices)
      Atom "halt" -> Halted
      Var v -> complain (Unbound v "a goal")
      Number _ -> complain (NotA "a goal" goal)
      _ -> maybe (complain (NotA "a goal" goal)) predicate (indicator goal)
      where
        rest = pointGoals point
        values = pointValues point
        next what = advanced (ByControl what)
        advanced via = point {pointTurn = pointTurn point + 1, pointVia = via}
        -- A goal in the same clause, for which a cut means the same.
        same term = Goal term cut depth origin
        -- A goal whose cuts stay inside it.
        inside term choices' = Goal term choices' depth origin
        called term continue = maybe (complain (NotA "a goal" (apply values term))) continue (callable (body (walk values term)))
        -- The values matter only where goals are joined.
        body term = case term of
          Compound name [left, right] | name `elem` [",", ";", "->"] -> Compound name [body (walk values left), body (walk values right)]
          _ -> term
        complain = Broken . complaint (apply values goal) origin

        predicate name = case Map.lookup name builtins of
          Just builtin -> traced (Traversed Call depth (apply values goal)) $ case builtin (argumentsOf goal) values of
            Left problem -> complain problem
            Right Nothing -> traced (Traversed Fail depth (apply values goal)) (backtrack choices)
            Right (Just after) ->
              traced (Traversed Exit depth (apply after goal)) $
                arrive (advanced (ByBuiltin name (given values after goal))) {pointValues = after} choices
          Nothing -> case clausesOf name database of
            Nothing -> Broken (undefinedPredicate name)
            Just clauses -> traced (Traversed Call depth (apply values goal)) (try goal depth (marked goal) clauses (watched choices))
        marked term
          | tracing == Traced = point {pointGoals = Leave term depth (pointTurn point) rest}
          | otherwise = point
        watched older
          | tracing == Traced = Choice (Given goal depth (pointTurn point) values) older
          | otherwise = older

        undefinedPredicate name =
          let near = closest (showIndicator name) (map showIndicator (predicateNames database))
           in Problem (showIndicator name <> " is not defined" <> maybe "" (\other -> "; did you mean " <> other <> "?") near) [] origin False

        -- The clauses of the program as data: each one whose head and body unify with the arguments.
        clauseGoal clause wanted = case indicator (walk values clause) of
          Nothing | Var v <- walk values clause -> complain (Unbound v "the head of a clause")
          Nothing -> complain (NotA "the head of a clause" (apply values clause))
          Just name
            | name `Map.member` builtins || name `elem` controlConstructs -> complain (Other (showIndicator name <> " belongs to the language and has no clauses"))
            | otherwise ->
                let found = Compound ":-" [walk values clause, wanted]
                    asFacts = [c {clauseHead = Compound ":-" [clauseHead c, clauseBody c], clauseBody = Atom "true"} | c <- concat (clausesOf name database)]
                 in try found depth point asFacts choices

        -- Runs a search inside this one, up to its end, and unifies the result with the list of its solutions.
        collect template result found key inner = case inner of
          Visited visit more -> Visited visit (collect template result found key more)
          Traversed port level term more -> Traversed port level term (collect template result found key more)
          Wrote text more -> Wrote text (collect template result found key more)
          Solved solution more ->
            let (copy, count) = freshCopy key (apply (solutionValues solution) template)
             in count `seq` collect template result (copy : found) (key + count) more
          Exhausted -> case unify result (list (reverse found)) values of
            Nothing -> traced (Traversed Fail depth (apply values goal)) (backtrack choices)
            Just after ->
              traced (Traversed Exit depth (apply after goal)) $
                arrive (next "findall has ended") {pointValues = after, pointKey = key} choices
          Halted -> Halted
          Broken problem -> Broken problem

    -- Tries the clauses for a goal in order. The choices are the ones from before the call, where a cut goes back to.
    try :: Term -> Int -> Point -> [Clause] -> Choices -> Search
    try goal depth point clauses choices = case filter (mayMatch values goal) clauses of
      [] -> backtrack choices
      clause : others -> case resolve (pointKey point) (pointTurn point + 1) goal clause values of
        Nothing -> try goal depth point others choices
        Just (body, after) ->
          arrive
            Point
              { pointGoals = case body of
                  Atom "true" -> pointGoals point
                  _ -> Goal body choices (depth + 1) (Just (clausePosition clause)) (pointGoals point),
                pointValues = after,
                pointKey = pointKey point + clauseSize clause,
                pointTurn = pointTurn point + 1,
                pointVia = ByClause (nameOf goal) (clauseNumber clause) (given values after goal)
              }
            (if null others then choices else Choice (Clauses goal depth point others) choices)
      where
        values = pointValues point
        nameOf (Compound ":-" _) = Indicator "clause" 2
        nameOf term = fromMaybe (Indicator "call" 1) (indicator term)

-- | The goals that are left, as terms.
remaining :: Goals -> [Term]
remaining = \case
  Done -> []
  Goal goal _ _ _ rest -> split goal (remaining rest)
  Commit _ rest -> remaining rest
  Leave _ _ _ rest -> remaining rest
  Refute -> [Atom "fail"]
  where
    split (Compound "," [left, right]) others = split left (split right others)
    split goal others = goal : others

-- | The values that a step gave to the variables that were free in a goal.
given :: Substitution -> Substitution -> Term -> [(Variable, Term)]
given before after goal =
  [(v, value) | v <- variables (apply before goal), let value = apply after (Var v), value /= Var v]

argumentsOf :: Term -> [Term]
argumentsOf (Compound _ arguments) = arguments
argumentsOf _ = []

-- | A goal with more arguments at its end, as @call/N@ makes it.
withArguments :: Term -> [Term] -> Maybe Term
withArguments term [] = Just term
withArguments (Atom name) extra = Just (Compound name extra)
withArguments (Compound name arguments) extra = Just (Compound name (arguments ++ extra))
withArguments (Var v) _ = Just (Var v)
withArguments _ _ = Nothing

-- | The problem of a goal, and the clause that the goal is from.
complaint :: Term -> Maybe Position -> Complaint -> Problem
complaint goal origin why = Problem message ["in the goal " <> shortTerm turnName goal] origin False
  where
    message = case why of
      Unbound v wanted -> turnName v <> " has no value, and " <> wanted <> " is needed there"
      NotA wanted term -> "expected " <> wanted <> ", and got " <> shortTerm turnName term
      Other text -> text

-- | Every predicate that a goal can call by name, without the helpers of the library.
predicateNames :: Database -> [Indicator]
predicateNames database = filter visible (defined database ++ libraryNames database ++ Map.keys builtins ++ controlConstructs)
  where
    visible (Indicator name _) = not ("$" `Text.isPrefixOf` name)
