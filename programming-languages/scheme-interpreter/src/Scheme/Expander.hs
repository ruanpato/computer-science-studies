-- | Turns a datum into an expression. Here the list @(if a b c)@ stops being data and becomes a conditional:
-- the expander checks the shape of each form and writes the derived ones, such as @let@ and @cond@, with the
-- few of the core.
module Scheme.Expander
  ( expandTop,
    keywords,
    unexpand,
  )
where

import Data.List (unsnoc, (\\))
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Maybe (maybeToList)
import Data.Set (Set)
import Data.Set qualified as Set
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Datum
import Scheme.Primitives (primitive)
import Scheme.Types

-- | The names of the procedures around an expression. A parameter called @if@ hides the keyword.
type Scope = Set Name

-- | What a keyword does with the position and the operands of its form.
type Form = Scope -> Position -> [Datum] -> IO Expression

keywords :: Map Name Form
keywords =
  Map.fromList
    [ ("quote", quoteForm),
      ("quasiquote", quasiquoteForm),
      ("if", ifForm),
      ("set!", setForm),
      ("lambda", lambdaForm),
      ("begin", beginForm),
      ("let", letForm),
      ("let*", letStarForm),
      ("letrec", letrecForm "letrec"),
      ("letrec*", letrecForm "letrec*"),
      ("cond", condForm),
      ("case", caseForm),
      ("and", andForm),
      ("or", orForm),
      ("when", guardedForm "when" (\test body -> If test body nothing)),
      ("unless", guardedForm "unless" (`If` nothing)),
      ("define", \_ position _ -> failAt position "define belongs at the top level or directly in a body"),
      ("unquote", outsideQuasiquote "unquote"),
      ("unquote-splicing", outsideQuasiquote "unquote-splicing")
    ]
  where
    outsideQuasiquote name _ position _ = failAt position (name <> " only means something inside a quasiquote")

-- | Keywords of the standard that the subset does not have.
absent :: [Name]
absent =
  [ "case-lambda",
    "define-library",
    "define-record-type",
    "define-syntax",
    "define-values",
    "delay",
    "delay-force",
    "do",
    "guard",
    "import",
    "let*-values",
    "let-syntax",
    "let-values",
    "letrec-syntax",
    "parameterize"
  ]

nothing :: Expression
nothing = Literal Unspecified

wrongShape :: Position -> Text -> IO a
wrongShape position shape = failAt position ("this form should look like " <> shape)

-- | Expands a form of a file or of the session, where @define@ makes a global name.
expandTop :: Datum -> IO Expression
expandTop datum = case special Set.empty datum of
  Just ("define", position, operands) -> do
    (name, expression) <- definition Set.empty position operands
    if Map.member name keywords
      then failAt position (name <> " is a keyword, so it cannot be a global name")
      else pure (Define name expression)
  Just ("begin", _, forms) -> Sequence <$> mapM expandTop forms
  _ -> expand Set.empty datum

-- | The keyword that a form starts with, unless the scope hides it.
special :: Scope -> Datum -> Maybe (Name, Position, [Datum])
special scope (List position (Atom _ (Symbol name) : operands) Nothing)
  | Map.member name keywords && not (Set.member name scope) = Just (name, position, operands)
special _ _ = Nothing

expand :: Scope -> Datum -> IO Expression
expand scope datum = case datum of
  Atom position (Symbol name)
    | Set.member name scope -> pure (Variable position name)
    | Map.member name keywords -> failAt position (name <> " is a keyword, not a variable")
    | otherwise -> pure (Variable position name)
  Atom _ atom -> pure (Literal (Constant atom))
  List position [] Nothing -> failAt position "() is not an expression; the empty list is written '()"
  List position _ (Just _) -> failAt position "a call cannot have a dot; to write the list as data, quote it"
  List position (operator : operands) Nothing -> case special scope datum of
    Just (name, _, _) -> maybe (pure nothing) (\form -> form scope position operands) (Map.lookup name keywords)
    Nothing
      | Atom _ (Symbol name) <- operator,
        name `elem` absent && not (Set.member name scope) ->
          failAt position (name <> " is not part of this subset")
      | otherwise -> Call position <$> expand scope operator <*> mapM (expand scope) operands

-- | One or more expressions, run in order.
expandSequence :: Scope -> [Datum] -> IO Expression
expandSequence scope items = single <$> mapM (expand scope) items

single :: [Expression] -> Expression
single [expression] = expression
single expressions = Sequence expressions

-- Definitions and bodies ----------------------------------------------------------------------------------

-- | The name and the value of a definition. @(define (f x) ...)@ is short for a @lambda@.
definition :: Scope -> Position -> [Datum] -> IO (Name, Expression)
definition scope position operands = case operands of
  [Atom _ (Symbol name), value] -> do
    expression <- expand scope value
    pure (name, named name expression)
  List _ (Atom _ (Symbol name) : parameters) rest : body@(_ : _) -> do
    lambda <- procedure scope position (Just name) (List position parameters rest) body
    pure (name, Function lambda)
  _ -> wrongShape position "(define name value) or (define (name parameter ...) body ...)"

-- | A procedure made by a definition takes its name, for the messages and for printing.
named :: Name -> Expression -> Expression
named name (Function lambda) | Nothing <- lambdaName lambda = Function lambda {lambdaName = Just name}
named _ expression = expression

procedure :: Scope -> Position -> Maybe Name -> Datum -> [Datum] -> IO Lambda
procedure scope position name parameters body = do
  (required, rest) <- parameterNames
  let names = required ++ maybeToList rest
  distinct position "parameter" names
  Lambda name required rest <$> expandBody (foldr Set.insert scope names) position body
  where
    parameterNames = case parameters of
      Atom _ (Symbol rest) -> pure ([], Just rest)
      List _ items end -> do
        required <- mapM parameterName items
        rest <- mapM parameterName end
        pure (required, rest)
      Atom at _ -> failAt at "the parameters of a procedure are a list of names"
    parameterName (Atom _ (Symbol text)) = pure text
    parameterName other = failAt (datumPosition other) "the parameter of a procedure is a name"

distinct :: Position -> Text -> [Name] -> IO ()
distinct position what names = case names \\ Set.toList (Set.fromList names) of
  [] -> pure ()
  name : _ -> failAt position ("there are two names " <> name <> " here; each " <> what <> " needs its own")

-- | A body is definitions and expressions. Its names exist from the start, so its procedures can call each
-- other, and they have no value until their definitions run.
expandBody :: Scope -> Position -> [Datum] -> IO Body
expandBody outer position forms = do
  let items = concatMap spliced forms
      names = [name | item <- items, Just name <- [defines item]]
      scope = foldr Set.insert outer names
  distinct position "definition" names
  expressions <- mapM (expandItem scope) items
  case unsnoc items of
    Just (_, final) | Nothing <- defines final -> pure (Body names (single expressions))
    _ -> failAt position "a body must end with an expression, which gives its value"
  where
    spliced item = case special outer item of
      Just ("begin", _, inside) -> concatMap spliced inside
      _ -> [item]
    defines item = case special outer item of
      Just ("define", _, Atom _ (Symbol name) : _) -> Just name
      Just ("define", _, List _ (Atom _ (Symbol name) : _) _ : _) -> Just name
      Just ("define", _, _) -> Just ""
      _ -> Nothing
    expandItem scope item = case special outer item of
      Just ("define", at, operands) -> uncurry Define <$> definition scope at operands
      _ -> expand scope item

-- Core forms ----------------------------------------------------------------------------------------------

quoteForm :: Form
quoteForm _ position operands = case operands of
  [datum] -> Literal <$> fromDatum datum
  _ -> wrongShape position "(quote datum)"

ifForm :: Form
ifForm scope position operands = case operands of
  [test, consequent] -> If <$> expand scope test <*> expand scope consequent <*> pure nothing
  [test, consequent, alternative] ->
    If <$> expand scope test <*> expand scope consequent <*> expand scope alternative
  _ -> wrongShape position "(if test consequent alternative)"

setForm :: Form
setForm scope position operands = case operands of
  [Atom at (Symbol name), value]
    | Map.member name keywords && not (Set.member name scope) ->
        failAt at (name <> " is a keyword, not a variable")
    | otherwise -> Assign position name <$> expand scope value
  _ -> wrongShape position "(set! name value)"

lambdaForm :: Form
lambdaForm scope position operands = case operands of
  parameters : body@(_ : _) -> Function <$> procedure scope position Nothing parameters body
  _ -> wrongShape position "(lambda (parameter ...) body ...)"

beginForm :: Form
beginForm scope position operands
  | null operands = wrongShape position "(begin expression ...)"
  | otherwise = expandSequence scope operands

-- Derived forms -------------------------------------------------------------------------------------------

-- | The names and the values of the bindings of a @let@.
bindings :: Position -> Datum -> IO [(Name, Datum)]
bindings _ (List _ items Nothing) = mapM binding items
  where
    binding (List _ [Atom _ (Symbol name), value] Nothing) = pure (name, value)
    binding other = wrongShape (datumPosition other) "(name value)"
bindings position _ = wrongShape position "(let ((name value) ...) body ...)"

-- | A call of a procedure that is written in place, which is what every binding form is.
bind :: Position -> [Name] -> Body -> [Expression] -> Expression
bind position names body = Call position (Function (Lambda Nothing names Nothing body))

-- | @(let ((x 1)) body)@ is @((lambda (x) body) 1)@. With a name, the procedure can call itself.
letForm :: Form
letForm scope position operands = case operands of
  Atom _ (Symbol name) : list' : body@(_ : _) -> do
    (names, values) <- unzip <$> bindings position list'
    distinct position "variable" names
    expressions <- mapM (expand scope) values
    lambda <- procedure (Set.insert name scope) position (Just name) (list (map symbol names)) body
    let self = Body [name] (Sequence [Define name (Function lambda), Variable position name])
    pure (Call position (bind position [] self []) expressions)
  list' : body@(_ : _) -> do
    (names, values) <- unzip <$> bindings position list'
    distinct position "variable" names
    expressions <- mapM (expand scope) values
    inside <- expandBody (foldr Set.insert scope names) position body
    pure (bind position names inside expressions)
  _ -> wrongShape position "(let ((name value) ...) body ...)"

-- | One @let@ inside the other, so that each value sees the names before it.
letStarForm :: Form
letStarForm scope position operands = case operands of
  list' : body@(_ : _) -> bindings position list' >>= nested scope body
  _ -> wrongShape position "(let* ((name value) ...) body ...)"
  where
    nested inner body [] = do
      inside <- expandBody inner position body
      pure (bind position [] inside [])
    nested inner body [(name, value)] = do
      expression <- expand inner value
      inside <- expandBody (Set.insert name inner) position body
      pure (bind position [name] inside [expression])
    nested inner body ((name, value) : rest) = do
      expression <- expand inner value
      inside <- nested (Set.insert name inner) body rest
      pure (bind position [name] (Body [] inside) [expression])

-- | A body that starts with a definition for each name.
letrecForm :: Name -> Form
letrecForm keyword scope position operands = case operands of
  list' : body@(_ : _) -> do
    (names, values) <- unzip <$> bindings position list'
    distinct position "variable" names
    let inner = foldr Set.insert scope names
    expressions <- mapM (expand inner) values
    inside <- expandBody inner position body
    let definitions = zipWith (\name expression -> Define name (named name expression)) names expressions
        final = case inside of
          Body [] expression -> expression
          _ -> bind position [] inside []
    pure (bind position [] (Body names (Sequence (definitions ++ [final]))) [])
  _ -> wrongShape position ("(" <> keyword <> " ((name value) ...) body ...)")

guardedForm :: Name -> (Expression -> Expression -> Expression) -> Form
guardedForm keyword build scope position operands = case operands of
  test : body@(_ : _) -> build <$> expand scope test <*> expandSequence scope body
  _ -> wrongShape position ("(" <> keyword <> " test expression ...)")

andForm :: Form
andForm scope _ operands = case operands of
  [] -> pure (Literal (boolean True))
  [final] -> expand scope final
  first : rest -> If <$> expand scope first <*> andForm scope noPosition rest <*> pure (Literal (boolean False))

orForm :: Form
orForm scope position operands = case operands of
  [] -> pure (Literal (boolean False))
  [final] -> expand scope final
  first : rest -> do
    let value = fresh "value" rest
    expression <- expand scope first
    others <- orForm (Set.insert value scope) position rest
    pure (bind position [value] (Body [] (If (Variable position value) (Variable position value) others)) [expression])

condForm :: Form
condForm scope position clauses = case clauses of
  [] -> pure nothing
  List _ (Atom _ (Symbol "else") : body@(_ : _)) Nothing : rest
    | not (Set.member "else" scope) ->
        if null rest then expandSequence scope body else failAt position "else must be the last clause"
  List _ [test] Nothing : rest -> do
    let value = fresh "value" rest
    expression <- expand scope test
    others <- condForm (Set.insert value scope) position rest
    pure (bind position [value] (Body [] (If (Variable position value) (Variable position value) others)) [expression])
  List at [test, Atom _ (Symbol "=>"), receiver] Nothing : rest
    | not (Set.member "=>" scope) -> do
        let value = fresh "value" (receiver : rest)
            inner = Set.insert value scope
        expression <- expand scope test
        function <- expand inner receiver
        others <- condForm inner position rest
        let passed = Call at function [Variable at value]
        pure (bind position [value] (Body [] (If (Variable at value) passed others)) [expression])
  List _ (test : body@(_ : _)) Nothing : rest ->
    If <$> expand scope test <*> expandSequence scope body <*> condForm scope position rest
  clause : _ -> wrongShape (datumPosition clause) "(test expression ...) or (else expression ...)"

caseForm :: Form
caseForm scope position operands = case operands of
  key : clauses@(_ : _) -> do
    let value = fresh "key" clauses
    expression <- expand scope key
    choices <- choose value (Set.insert value scope) clauses
    pure (bind position [value] (Body [] choices) [expression])
  _ -> wrongShape position shape
  where
    shape = "(case key ((datum ...) expression ...) ... (else expression ...))"
    choose _ _ [] = pure nothing
    choose value inner (clause : rest) = case clause of
      List _ (Atom _ (Symbol "else") : body@(_ : _)) Nothing
        | not (Set.member "else" scope) ->
            if null rest then expandSequence inner body else failAt position "else must be the last clause"
      List at (data'@(List _ _ Nothing) : body@(_ : _)) Nothing -> do
        choices <- fromDatum data'
        let test = Call at (Literal (primitive "memv")) [Variable at value, Literal choices]
        If test <$> expandSequence inner body <*> choose value inner rest
      _ -> wrongShape (datumPosition clause) shape

-- | A name that none of the data uses, for a variable that the program must not see.
fresh :: Name -> [Datum] -> Name
fresh base forms = case filter (`Set.notMember` used) (base : map numbered [2 :: Int ..]) of
  name : _ -> name
  [] -> base
  where
    numbered n = base <> Text.pack (show n)
    used = foldMap names forms
    names (Atom _ (Symbol name)) = Set.singleton name
    names (Atom _ _) = Set.empty
    names (List _ items end) = foldMap names items <> foldMap names end

-- | A template: @cons@ and @append@ around the parts with a comma. A quasiquote inside it goes one level
-- down, and a comma goes one up.
quasiquoteForm :: Form
quasiquoteForm scope at operands = case operands of
  [template] -> build (1 :: Int) template
  _ -> wrongShape at "(quasiquote template)"
  where
    build level datum = case datum of
      _ | not (hasComma datum) -> Literal <$> fromDatum datum
      List position [Atom _ (Symbol "unquote"), item] Nothing
        | level == 1 -> expand scope item
        | otherwise -> marked position "unquote" <$> build (level - 1) item
      List position [Atom _ (Symbol "quasiquote"), item] Nothing ->
        marked position "quasiquote" <$> build (level + 1) item
      List position items end -> elements level position items end
      Atom _ atom -> pure (Literal (Constant atom))
    elements level position items end = case items of
      [] -> maybe (pure (Literal Empty)) (build level) end
      -- The template (a . ,b) is read as the list (a unquote b).
      [Atom _ (Symbol "unquote"), _] | Nothing <- end -> build level (List position items end)
      List _ [Atom _ (Symbol "unquote-splicing"), item] Nothing : rest
        | level == 1 -> do
            spliced <- expand scope item
            others <- elements level position rest end
            pure (Call (datumPosition item) (Literal (primitive "append")) [spliced, others])
        | otherwise -> do
            inner <- marked position "unquote-splicing" <$> build (level - 1) item
            join' position inner <$> elements level position rest end
      item : rest -> join' position <$> build level item <*> elements level position rest end
    join' position first rest = Call position (Literal (primitive "cons")) [first, rest]
    marked position name item =
      Call position (Literal (primitive "list")) [Literal (Constant (Symbol name)), item]
    hasComma (List _ items end) = any comma items || any hasComma items || maybe False hasComma end
    hasComma (Atom _ _) = False
    comma (Atom _ (Symbol name)) = name `elem` ["unquote", "unquote-splicing"]
    comma _ = False

-- Back to data --------------------------------------------------------------------------------------------

-- | The core form of an expression. Run again, it is the same program, unless a variable of the program has the
-- name of a keyword or of a procedure that the core form needs.
unexpand :: Expression -> Datum
unexpand expression = case expression of
  Literal Unspecified -> list [symbol "if", Atom noPosition (Boolean False), Atom noPosition (Boolean False)]
  Literal value -> case value of
    Constant (Symbol _) -> quoted value
    Constant atom -> Atom noPosition atom
    Primitive name _ _ -> symbol name
    _ -> quoted value
  Variable _ name -> symbol name
  Assign _ name value -> list [symbol "set!", symbol name, unexpand value]
  Define name value -> list [symbol "define", symbol name, unexpand value]
  If test consequent (Literal Unspecified) -> list [symbol "if", unexpand test, unexpand consequent]
  If test consequent alternative -> list (symbol "if" : map unexpand [test, consequent, alternative])
  Function (Lambda _ required rest (Body _ body)) ->
    let parameters = case (required, rest) of
          ([], Just name) -> symbol name
          _ -> List noPosition (map symbol required) (symbol <$> rest)
     in list (symbol "lambda" : parameters : inOrder body)
  Sequence expressions -> list (symbol "begin" : map unexpand expressions)
  Call _ operator operands -> list (map unexpand (operator : operands))
  where
    quoted value = list [symbol "quote", toDatum value]
    inOrder (Sequence expressions) = map unexpand expressions
    inOrder body = [unexpand body]
